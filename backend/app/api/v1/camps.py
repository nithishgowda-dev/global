from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import CampRegistration, HealthCamp, User
from app.db.session import get_db
from app.schemas.community import (
    CampAttendancePatchIn,
    CampRegisterIn,
    CampRegistrationOut,
    HealthCampCreateIn,
    HealthCampOut,
)

router = APIRouter(prefix="/camps", tags=["health-camps"])


def _to_camp_out(db: Session, camp: HealthCamp) -> HealthCampOut:
    cnt = (
        db.query(func.count(CampRegistration.id))
        .filter(CampRegistration.camp_id == camp.id)
        .scalar()
        or 0
    )
    return HealthCampOut(
        id=camp.id,
        title=camp.title,
        description=camp.description,
        district=camp.district,
        state=camp.state,
        location_name=camp.location_name,
        latitude=camp.latitude,
        longitude=camp.longitude,
        starts_at=camp.starts_at,
        ends_at=camp.ends_at,
        services_offered=camp.services_offered or [],
        max_capacity=camp.max_capacity,
        status=camp.status,
        registered_count=int(cnt),
    )


@router.get("", response_model=list[HealthCampOut])
def list_camps(
    district: str | None = Query(default=None),
    include_drafts: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    q = db.query(HealthCamp)
    if not include_drafts:
        q = q.filter(HealthCamp.status == "published")
    if district and district.lower() != "all":
        q = q.filter(HealthCamp.district.ilike(f"%{district.strip()}%"))
    rows = q.order_by(HealthCamp.starts_at.asc()).all()
    return [_to_camp_out(db, c) for c in rows]


@router.post("", response_model=HealthCampOut, status_code=201)
def create_camp(
    payload: HealthCampCreateIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("health_worker", "admin")),
    db: Session = Depends(get_db),
):
    camp = HealthCamp(
        title=payload.title,
        description=payload.description,
        organizer_user_id=actor.id,
        facility_id=payload.facility_id,
        district=payload.district,
        state=payload.state,
        location_name=payload.location_name,
        latitude=payload.latitude,
        longitude=payload.longitude,
        starts_at=payload.starts_at,
        ends_at=payload.ends_at,
        services_offered=payload.services_offered,
        max_capacity=payload.max_capacity,
        status="draft",
    )
    db.add(camp)
    db.commit()
    db.refresh(camp)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="create_health_camp",
        resource_type="health_camp",
        resource_id=camp.id,
        reason=f"Created draft camp {camp.title}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_camp_out(db, camp)


@router.patch("/{camp_id}/publish", response_model=HealthCampOut)
def publish_camp(
    camp_id: str,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("health_worker", "admin")),
    db: Session = Depends(get_db),
):
    camp = db.query(HealthCamp).filter(HealthCamp.id == camp_id).first()
    if not camp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Health camp not found")

    camp.status = "published"
    db.commit()
    db.refresh(camp)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="publish_health_camp",
        resource_type="health_camp",
        resource_id=camp.id,
        reason="Published health camp",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_camp_out(db, camp)


@router.post("/{camp_id}/register", response_model=CampRegistrationOut, status_code=201)
def register_for_camp(
    camp_id: str,
    payload: CampRegisterIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker")),
    db: Session = Depends(get_db),
):
    camp = db.query(HealthCamp).filter(HealthCamp.id == camp_id).first()
    if not camp or camp.status != "published":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Published camp not found")

    if payload.client_idempotency_key:
        existing = (
            db.query(CampRegistration)
            .filter(CampRegistration.client_idempotency_key == payload.client_idempotency_key)
            .first()
        )
        if existing:
            return CampRegistrationOut(
                id=existing.id,
                camp_id=existing.camp_id,
                patient_id=existing.patient_id,
                attendee_name=crypto_service.decrypt_str(existing.attendee_name_enc),
                attendance_status=existing.attendance_status,
                checked_in_at=existing.checked_in_at,
            )

    current_cnt = (
        db.query(func.count(CampRegistration.id))
        .filter(CampRegistration.camp_id == camp_id)
        .scalar()
        or 0
    )
    if camp.max_capacity is not None and current_cnt >= camp.max_capacity:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Camp capacity reached")

    reg = CampRegistration(
        camp_id=camp_id,
        patient_id=payload.patient_id,
        registered_by_user_id=actor.id,
        client_idempotency_key=payload.client_idempotency_key,
        attendee_name_enc=crypto_service.encrypt_str(payload.attendee_name),
        attendee_phone_enc=crypto_service.encrypt_str(payload.attendee_phone) if payload.attendee_phone else None,
        attendance_status="registered",
    )
    db.add(reg)
    db.commit()
    db.refresh(reg)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="register_health_camp",
        resource_type="camp_registration",
        resource_id=reg.id,
        patient_id=payload.patient_id,
        reason=f"Registered attendee for camp {camp.title}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return CampRegistrationOut(
        id=reg.id,
        camp_id=reg.camp_id,
        patient_id=reg.patient_id,
        attendee_name=payload.attendee_name,
        attendance_status=reg.attendance_status,
        checked_in_at=reg.checked_in_at,
    )


@router.get("/{camp_id}/registrations", response_model=list[CampRegistrationOut])
def list_camp_registrations(
    camp_id: str,
    request: Request,
    # Strict privacy: Admin does not read individual attendee names; only assigned health_worker roster access
    actor: User = Depends(require_roles("health_worker")),
    db: Session = Depends(get_db),
):
    rows = db.query(CampRegistration).filter(CampRegistration.camp_id == camp_id).all()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="view_camp_roster",
        resource_type="camp_registration",
        resource_id=camp_id,
        reason="Health worker reviewed camp attendance roster",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return [
        CampRegistrationOut(
            id=r.id,
            camp_id=r.camp_id,
            patient_id=r.patient_id,
            attendee_name=crypto_service.decrypt_str(r.attendee_name_enc),
            attendance_status=r.attendance_status,
            checked_in_at=r.checked_in_at,
        )
        for r in rows
    ]


@router.patch("/{camp_id}/attendance", response_model=CampRegistrationOut)
def update_camp_attendance(
    camp_id: str,
    payload: CampAttendancePatchIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("health_worker")),
    db: Session = Depends(get_db),
):
    reg = (
        db.query(CampRegistration)
        .filter(CampRegistration.id == payload.registration_id, CampRegistration.camp_id == camp_id)
        .first()
    )
    if not reg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Registration not found")

    reg.attendance_status = payload.attendance_status
    reg.checked_in_at = datetime.now(timezone.utc) if payload.attendance_status == "attended" else None
    db.commit()
    db.refresh(reg)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="mark_camp_attendance",
        resource_type="camp_registration",
        resource_id=reg.id,
        patient_id=reg.patient_id,
        reason=f"Marked attendance={payload.attendance_status}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return CampRegistrationOut(
        id=reg.id,
        camp_id=reg.camp_id,
        patient_id=reg.patient_id,
        attendee_name=crypto_service.decrypt_str(reg.attendee_name_enc),
        attendance_status=reg.attendance_status,
        checked_in_at=reg.checked_in_at,
    )
