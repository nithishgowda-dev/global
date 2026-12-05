from datetime import datetime, timezone
from typing import Callable
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.security import decode_token, verify_csrf
from app.db.models import (
    CaregiverLink,
    ConsentRecord,
    DoctorProfile,
    HealthWorkerProfile,
    PatientProfile,
    User,
)
from app.db.session import get_db


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("access_token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")

    payload = decode_token(token)
    if payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    user = db.query(User).filter(User.id == payload["sub"], User.is_deleted.is_(False)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or unknown user")
    return user


def require_csrf_if_cookie(request: Request) -> None:
    # Enforce CSRF whenever cookie auth is used for state-changing endpoints
    if request.cookies.get("access_token"):
        verify_csrf(request)


def require_roles(*allowed_roles: str) -> Callable[..., User]:
    def _guard(
        request: Request,
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        if user.role not in allowed_roles:
            record_audit(
                db,
                actor_user_id=user.id,
                actor_role=user.role,
                action="rbac_denied",
                resource_type="endpoint",
                reason=f"Role {user.role} denied on {request.url.path}",
                outcome="denied",
                client_ip=request.client.host if request.client else None,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role permissions",
            )
        return user

    return _guard


def verify_patient_access(
    db: Session,
    actor: User,
    patient_id: str,
    action: str,
    request: Request | None = None,
) -> PatientProfile:
    patient = (
        db.query(PatientProfile)
        .filter(PatientProfile.id == patient_id, PatientProfile.is_deleted.is_(False))
        .first()
    )
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")

    now = datetime.now(timezone.utc)
    allowed = False
    reason = "Unauthorized"

    # Admin strictly cannot view patient-level PHI
    if actor.role == "admin":
        allowed = False
        reason = "Admins cannot access patient-level PHI"
    elif actor.role == "patient":
        allowed = patient.user_id == actor.id
        reason = "Patient self-access" if allowed else "Cannot access another patient"
    elif actor.role == "caregiver":
        link = (
            db.query(CaregiverLink)
            .filter(
                CaregiverLink.patient_id == patient.id,
                CaregiverLink.caregiver_user_id == actor.id,
                CaregiverLink.status == "active",
                CaregiverLink.expires_at > now,
            )
            .first()
        )
        if link:
            consent = (
                db.query(ConsentRecord)
                .filter(
                    ConsentRecord.id == link.consent_id,
                    ConsentRecord.status == "granted",
                )
                .first()
            )
            if consent and (consent.expires_at is None or consent.expires_at.replace(tzinfo=timezone.utc) > now):
                allowed = True
                reason = "Active caregiver consent"
        if not allowed:
            reason = "Caregiver lacks active, unexpired consent"
    elif actor.role == "health_worker":
        hw = db.query(HealthWorkerProfile).filter(HealthWorkerProfile.user_id == actor.id).first()
        if hw and patient.assigned_health_worker_id == hw.id:
            allowed = True
            reason = "Assigned ASHA/ANM worker"
        else:
            reason = "Health worker not assigned to this patient"
    elif actor.role == "doctor":
        doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == actor.id).first()
        if doc and doc.is_verified_doctor:
            consent = (
                db.query(ConsentRecord)
                .filter(
                    ConsentRecord.patient_id == patient.id,
                    ConsentRecord.recipient_user_id == actor.id,
                    ConsentRecord.status == "granted",
                )
                .first()
            )
            if consent and (consent.expires_at is None or consent.expires_at.replace(tzinfo=timezone.utc) > now):
                allowed = True
                reason = "Active doctor consent"
        if not allowed:
            reason = "Doctor lacks active consent or verification"

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action=action,
        resource_type="patient_profile",
        resource_id=patient.id,
        patient_id=patient.id,
        reason=reason,
        outcome="allowed" if allowed else "denied",
        client_ip=request.client.host if request and request.client else None,
    )

    if not allowed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=reason)
    return patient
