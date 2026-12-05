from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.rbac import require_roles, verify_patient_access
from app.db.models import (
    CaregiverLink,
    ConsentRecord,
    DoctorProfile,
    HealthWorkerProfile,
    PatientProfile,
    User,
)
from app.db.session import get_db
from app.schemas.auth import PatientSummaryOut

router = APIRouter(prefix="/patients", tags=["patients"])


def _to_summary(db: Session, pat: PatientProfile) -> PatientSummaryOut:
    u = db.query(User).filter(User.id == pat.user_id).first()
    return PatientSummaryOut(
        id=pat.id,
        user_id=pat.user_id,
        full_name=u.full_name if u else "Unknown",
        district=pat.district,
        state=pat.state,
        age_years=pat.age_years,
        sex=pat.sex,
        blood_group=pat.blood_group,
    )


@router.get("", response_model=list[PatientSummaryOut])
def list_scoped_patients(
    request: Request,
    # Admin intentionally excluded: Admins cannot access patient-level records
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    patients: list[PatientProfile] = []

    if actor.role == "patient":
        patients = (
            db.query(PatientProfile)
            .filter(PatientProfile.user_id == actor.id, PatientProfile.is_deleted.is_(False))
            .all()
        )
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
            patients = (
                db.query(PatientProfile)
                .filter(PatientProfile.id.in_(pat_ids), PatientProfile.is_deleted.is_(False))
                .all()
            )
    elif actor.role == "health_worker":
        hw = db.query(HealthWorkerProfile).filter(HealthWorkerProfile.user_id == actor.id).first()
        if hw:
            patients = (
                db.query(PatientProfile)
                .filter(
                    PatientProfile.assigned_health_worker_id == hw.id,
                    PatientProfile.is_deleted.is_(False),
                )
                .all()
            )
    elif actor.role == "doctor":
        doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == actor.id).first()
        if doc and doc.is_verified_doctor:
            consents = (
                db.query(ConsentRecord)
                .filter(
                    ConsentRecord.recipient_user_id == actor.id,
                    ConsentRecord.status == "granted",
                )
                .all()
            )
            pat_ids = [
                c.patient_id
                for c in consents
                if c.expires_at is None or c.expires_at.replace(tzinfo=timezone.utc) > now
            ]
            if pat_ids:
                patients = (
                    db.query(PatientProfile)
                    .filter(PatientProfile.id.in_(pat_ids), PatientProfile.is_deleted.is_(False))
                    .all()
                )

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="list_patients",
        resource_type="patient_profile",
        reason=f"Role-scoped patient list ({len(patients)} returned)",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return [_to_summary(db, p) for p in patients]


@router.get("/{patient_id}/profile", response_model=PatientSummaryOut)
def get_patient_profile(
    patient_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor", "admin")),
    db: Session = Depends(get_db),
):
    # verify_patient_access explicitly denies admin and checks consent/assignment for every other role
    pat = verify_patient_access(db, actor, patient_id, action="read_patient_profile", request=request)
    return _to_summary(db, pat)
