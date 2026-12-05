from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import CaregiverLink, ConsentRecord, PatientProfile, User
from app.db.session import get_db
from app.schemas.records import (
    CaregiverInviteIn,
    CaregiverLinkOut,
    ConsentGrantIn,
    ConsentOut,
    ConsentRevokeIn,
)
from app.services import consent_service

router = APIRouter(tags=["consents"])


def _get_own_patient(db: Session, user: User) -> PatientProfile:
    pat = (
        db.query(PatientProfile)
        .filter(PatientProfile.user_id == user.id, PatientProfile.is_deleted.is_(False))
        .first()
    )
    if not pat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient profile not found")
    return pat


def _to_consent_out(db: Session, c: ConsentRecord) -> ConsentOut:
    rec_name = None
    if c.recipient_user_id:
        u = db.query(User).filter(User.id == c.recipient_user_id).first()
        rec_name = u.full_name if u else None
    return ConsentOut(
        id=c.id,
        patient_id=c.patient_id,
        recipient_user_id=c.recipient_user_id,
        recipient_name=rec_name,
        purpose=c.purpose,
        scope=c.scope,
        notice_version=c.notice_version,
        notice_language=c.notice_language,
        status=c.status,
        granted_at=c.granted_at,
        expires_at=c.expires_at,
        revoked_at=c.revoked_at,
    )


@router.get("/consents/notice")
def read_dpdp_notice(lang: str = "en-IN"):
    return consent_service.get_notice(lang)


@router.get("/consents", response_model=list[ConsentOut])
def list_my_consents(
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = _get_own_patient(db, actor)
    rows = (
        db.query(ConsentRecord)
        .filter(ConsentRecord.patient_id == pat.id)
        .order_by(ConsentRecord.granted_at.desc())
        .all()
    )
    return [_to_consent_out(db, r) for r in rows]


@router.post("/consents", response_model=ConsentOut, status_code=201)
def grant_my_consent(
    payload: ConsentGrantIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = _get_own_patient(db, actor)
    c = consent_service.grant_consent(
        db,
        actor=actor,
        patient=pat,
        payload=payload,
        client_ip=request.client.host if request.client else None,
    )
    return _to_consent_out(db, c)


@router.post("/consents/{consent_id}/revoke", response_model=ConsentOut)
def revoke_my_consent(
    consent_id: str,
    payload: ConsentRevokeIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    c = consent_service.revoke_consent(
        db,
        actor=actor,
        consent_id=consent_id,
        reason=payload.reason,
        client_ip=request.client.host if request.client else None,
    )
    return _to_consent_out(db, c)


@router.get("/caregivers", response_model=list[CaregiverLinkOut])
def list_caregivers(
    actor: User = Depends(require_roles("patient", "caregiver")),
    db: Session = Depends(get_db),
):
    if actor.role == "patient":
        pat = _get_own_patient(db, actor)
        links = db.query(CaregiverLink).filter(CaregiverLink.patient_id == pat.id).all()
    else:
        links = db.query(CaregiverLink).filter(CaregiverLink.caregiver_user_id == actor.id).all()
    out: list[CaregiverLinkOut] = []
    for lk in links:
        cg = db.query(User).filter(User.id == lk.caregiver_user_id).first()
        out.append(
            CaregiverLinkOut(
                id=lk.id,
                patient_id=lk.patient_id,
                caregiver_user_id=lk.caregiver_user_id,
                caregiver_name=cg.full_name if cg else "Unknown",
                relationship=lk.relationship,
                consent_id=lk.consent_id,
                status=lk.status,
                expires_at=lk.expires_at,
            )
        )
    return out


@router.post("/caregivers/invite", response_model=CaregiverLinkOut, status_code=201)
def invite_caregiver(
    payload: CaregiverInviteIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = _get_own_patient(db, actor)
    ph = crypto_service.hash_identifier(payload.caregiver_phone)
    cg = db.query(User).filter(User.phone_hash == ph, User.role == "caregiver", User.is_deleted.is_(False)).first()
    if not cg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Caregiver account not found for phone")

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=payload.expires_in_days)
    consent = ConsentRecord(
        patient_id=pat.id,
        granted_by_user_id=actor.id,
        recipient_user_id=cg.id,
        purpose="caregiver_access",
        scope=["read_records", "add_measurements", "request_appointments"],
        notice_version="2026.1",
        notice_language=payload.notice_language,
        status="granted",
        granted_at=now,
        expires_at=expires_at,
    )
    db.add(consent)
    db.flush()

    link = CaregiverLink(
        patient_id=pat.id,
        caregiver_user_id=cg.id,
        relationship=payload.relationship,
        consent_id=consent.id,
        status="active",
        expires_at=expires_at,
    )
    db.add(link)
    db.commit()

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="link_caregiver",
        resource_type="caregiver_link",
        resource_id=link.id,
        patient_id=pat.id,
        reason=f"Linked caregiver ({payload.relationship})",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return CaregiverLinkOut(
        id=link.id,
        patient_id=link.patient_id,
        caregiver_user_id=cg.id,
        caregiver_name=cg.full_name,
        relationship=link.relationship,
        consent_id=consent.id,
        status=link.status,
        expires_at=link.expires_at,
    )
