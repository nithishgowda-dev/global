from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles, verify_patient_access
from app.db.models import (
    Appointment,
    CaregiverLink,
    ConsentRecord,
    DoctorProfile,
    HealthWorkerProfile,
    Notification,
    PatientProfile,
    Reminder,
    User,
)
from app.db.session import get_db
from app.schemas.phase9 import (
    AppointmentCreateIn,
    AppointmentOut,
    AppointmentRespondIn,
    AppointmentSyncIn,
    DoctorDirectoryOut,
)

router = APIRouter(prefix="/appointments", tags=["appointments"])


def _to_apt_out(db: Session, a: Appointment) -> AppointmentOut:
    pat = db.query(PatientProfile).filter(PatientProfile.id == a.patient_id).first()
    pat_user = db.query(User).filter(User.id == pat.user_id).first() if pat else None
    doc_prof = db.query(DoctorProfile).filter(DoctorProfile.id == a.doctor_id).first() if a.doctor_id else None
    doc_user = db.query(User).filter(User.id == doc_prof.user_id).first() if doc_prof else None

    return AppointmentOut(
        id=a.id,
        patient_id=a.patient_id,
        patient_name=pat_user.full_name if pat_user else "Patient",
        doctor_id=a.doctor_id,
        doctor_name=doc_user.full_name if doc_user else None,
        facility_id=a.facility_id,
        preferred_slot_start=a.preferred_slot_start,
        confirmed_slot_start=a.confirmed_slot_start,
        mode=a.mode,
        reason=crypto_service.decrypt_str(a.reason_enc),
        status=a.status,
        doctor_note=crypto_service.decrypt_str(a.doctor_response_note_enc)
        if a.doctor_response_note_enc
        else None,
        client_idempotency_key=a.client_idempotency_key,
    )


def _resolve_target_patient_id(db: Session, actor: User, requested_patient_id: str | None, request: Request) -> str:
    if requested_patient_id:
        pat = verify_patient_access(db, actor, requested_patient_id, "create_appointment", request=request)
        return pat.id
    if actor.role == "patient":
        pat = (
            db.query(PatientProfile)
            .filter(PatientProfile.user_id == actor.id, PatientProfile.is_deleted.is_(False))
            .first()
        )
        if pat:
            return pat.id
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="patient_id is required")


@router.get("/doctors", response_model=list[DoctorDirectoryOut])
def list_verified_doctors(db: Session = Depends(get_db)):
    rows = db.query(DoctorProfile).filter(DoctorProfile.is_verified_doctor.is_(True)).all()
    out = []
    for d in rows:
        u = db.query(User).filter(User.id == d.user_id, User.is_deleted.is_(False), User.is_active.is_(True)).first()
        if not u:
            continue
        out.append(
            DoctorDirectoryOut(
                doctor_profile_id=d.id,
                user_id=u.id,
                full_name=u.full_name,
                specialization=d.specialization,
                languages_spoken=d.languages_spoken or ["en-IN"],
                facility_id=d.facility_id,
            )
        )
    return out


@router.get("", response_model=list[AppointmentOut])
def list_appointments(
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    rows: list[Appointment] = []

    if actor.role == "patient":
        pat = db.query(PatientProfile).filter(PatientProfile.user_id == actor.id).first()
        if pat:
            rows = db.query(Appointment).filter(Appointment.patient_id == pat.id).order_by(Appointment.preferred_slot_start.desc()).all()
    elif actor.role == "caregiver":
        links = (
            db.query(CaregiverLink)
            .filter(
                CaregiverLink.caregiver_user_id == actor.id,
                CaregiverLink.status == "active",
                CaregiverLink.expires_at > now,
            )
            .all()
        )
        pat_ids = [l.patient_id for l in links]
        if pat_ids:
            rows = db.query(Appointment).filter(Appointment.patient_id.in_(pat_ids)).order_by(Appointment.preferred_slot_start.desc()).all()
    elif actor.role == "health_worker":
        hw = db.query(HealthWorkerProfile).filter(HealthWorkerProfile.user_id == actor.id).first()
        if hw:
            pat_ids = [
                p.id
                for p in db.query(PatientProfile)
                .filter(PatientProfile.assigned_health_worker_id == hw.id, PatientProfile.is_deleted.is_(False))
                .all()
            ]
            if pat_ids:
                rows = db.query(Appointment).filter(Appointment.patient_id.in_(pat_ids)).order_by(Appointment.preferred_slot_start.desc()).all()
    elif actor.role == "doctor":
        doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == actor.id).first()
        if doc and doc.is_verified_doctor:
            # Strict RBAC: doctors see only appointments explicitly assigned to them OR consented patients
            consents = (
                db.query(ConsentRecord)
                .filter(ConsentRecord.recipient_user_id == actor.id, ConsentRecord.status == "granted")
                .all()
            )
            consented_pat_ids = [
                c.patient_id
                for c in consents
                if c.expires_at is None or c.expires_at.replace(tzinfo=timezone.utc) > now
            ]
            all_docs_apts = db.query(Appointment).order_by(Appointment.preferred_slot_start.desc()).all()
            rows = [
                a for a in all_docs_apts
                if a.doctor_id == doc.id or a.patient_id in consented_pat_ids
            ]

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="list_appointments",
        resource_type="appointment",
        reason=f"Listed {len(rows)} scoped appointments",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return [_to_apt_out(db, r) for r in rows]


def _create_or_dedup_apt(
    db: Session,
    *,
    patient_id: str,
    actor: User,
    payload: AppointmentCreateIn,
) -> tuple[Appointment, bool]:
    if payload.client_idempotency_key:
        existing = (
            db.query(Appointment)
            .filter(Appointment.client_idempotency_key == payload.client_idempotency_key)
            .first()
        )
        if existing:
            return existing, True

    if payload.doctor_id:
        doc = db.query(DoctorProfile).filter(DoctorProfile.id == payload.doctor_id, DoctorProfile.is_verified_doctor.is_(True)).first()
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verified doctor not found")

    apt = Appointment(
        patient_id=patient_id,
        doctor_id=payload.doctor_id,
        facility_id=payload.facility_id,
        requested_by_user_id=actor.id,
        client_idempotency_key=payload.client_idempotency_key,
        preferred_slot_start=payload.preferred_slot_start,
        mode=payload.mode,
        reason_enc=crypto_service.encrypt_str(payload.reason),
        status="requested",
    )
    db.add(apt)
    db.flush()
    return apt, False


@router.post("", response_model=AppointmentOut, status_code=201)
def create_appointment(
    payload: AppointmentCreateIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker")),
    db: Session = Depends(get_db),
):
    pat_id = _resolve_target_patient_id(db, actor, payload.patient_id, request)
    apt, dedup = _create_or_dedup_apt(db, patient_id=pat_id, actor=actor, payload=payload)
    db.commit()
    db.refresh(apt)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="request_appointment_dedup" if dedup else "request_appointment",
        resource_type="appointment",
        resource_id=apt.id,
        patient_id=pat_id,
        reason="Requested appointment",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_apt_out(db, apt)


@router.post("/sync")
def sync_offline_appointments(
    payload: AppointmentSyncIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker")),
    db: Session = Depends(get_db),
):
    synced = 0
    deduped = 0
    items: list[AppointmentOut] = []
    for item in payload.items:
        pat_id = _resolve_target_patient_id(db, actor, item.patient_id, request)
        apt, was_dup = _create_or_dedup_apt(db, patient_id=pat_id, actor=actor, payload=item)
        if was_dup:
            deduped += 1
        else:
            synced += 1
        db.flush()
        items.append(_to_apt_out(db, apt))
    db.commit()
    return {"synced_count": synced, "deduplicated_count": deduped, "items": items}


@router.patch("/{appointment_id}/respond", response_model=AppointmentOut)
def respond_to_appointment(
    appointment_id: str,
    payload: AppointmentRespondIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("doctor")),
    db: Session = Depends(get_db),
):
    doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == actor.id).first()
    if not doc or not doc.is_verified_doctor:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Verified doctor profile required")

    apt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not apt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")

    # Verify patient access via consent or explicit appointment assignment to this doctor
    if apt.doctor_id != doc.id:
        verify_patient_access(db, actor, apt.patient_id, "respond_appointment", request=request)

    if apt.doctor_id is None:
        apt.doctor_id = doc.id

    if payload.action == "accept":
        apt.status = "accepted"
        apt.confirmed_slot_start = payload.confirmed_slot_start or apt.preferred_slot_start
    elif payload.action == "reschedule":
        if not payload.confirmed_slot_start:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="confirmed_slot_start is required when rescheduling",
            )
        apt.status = "rescheduled"
        apt.confirmed_slot_start = payload.confirmed_slot_start
    elif payload.action == "decline":
        apt.status = "declined"

    if payload.doctor_note:
        apt.doctor_response_note_enc = crypto_service.encrypt_str(payload.doctor_note)

    pat = db.query(PatientProfile).filter(PatientProfile.id == apt.patient_id).first()
    if pat:
        notif = Notification(
            user_id=pat.user_id,
            category="appointment",
            channel="in_app",
            title=f"Appointment {apt.status.title()}",
            body_enc=crypto_service.encrypt_str(
                f"Dr. {actor.full_name} {apt.status} your appointment"
                + (
                    f" for {apt.confirmed_slot_start.strftime('%Y-%m-%d %H:%M UTC')}"
                    if apt.confirmed_slot_start
                    else ""
                )
            ),
            delivery_status="sent",
            action_url="/appointments",
        )
        db.add(notif)

        if apt.status in ("accepted", "rescheduled") and apt.confirmed_slot_start:
            rem = Reminder(
                patient_id=pat.id,
                user_id=pat.user_id,
                reminder_type="appointment",
                appointment_id=apt.id,
                title=f"Upcoming appointment ({apt.mode}) with {actor.full_name}",
                scheduled_at=apt.confirmed_slot_start,
                status="active",
            )
            db.add(rem)

    db.commit()
    db.refresh(apt)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action=f"appointment_{payload.action}",
        resource_type="appointment",
        resource_id=apt.id,
        patient_id=apt.patient_id,
        reason=f"Doctor responded: {apt.status}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_apt_out(db, apt)
