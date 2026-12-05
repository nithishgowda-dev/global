from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.core.security import clear_auth_cookies
from app.db.models import PatientProfile, User
from app.db.session import get_db
from app.schemas.records import DpdpCorrectIn, DpdpNomineeIn
from app.services import export_service

router = APIRouter(prefix="/dpdp", tags=["dpdp"])


def _get_patient(db: Session, actor: User) -> PatientProfile:
    pat = (
        db.query(PatientProfile)
        .filter(PatientProfile.user_id == actor.id, PatientProfile.is_deleted.is_(False))
        .first()
    )
    if not pat:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    return pat


@router.get("/export")
def export_my_data(
    request: Request,
    format: str = "json",
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = _get_patient(db, actor)
    data = export_service.build_patient_export_dict(db, actor, pat)
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action=f"dpdp_export_{format}",
        resource_type="patient_profile",
        resource_id=pat.id,
        patient_id=pat.id,
        reason="Data principal requested personal data export",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    if format == "pdf":
        pdf_bytes = export_service.render_export_pdf(data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=gramhealth-data-export.pdf"},
        )
    return data


@router.patch("/correct")
def correct_my_data(
    payload: DpdpCorrectIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = _get_patient(db, actor)
    if payload.full_name is not None:
        actor.full_name = payload.full_name
    for field in ("district", "state", "age_years", "sex", "blood_group"):
        val = getattr(payload, field)
        if val is not None:
            setattr(pat, field, val)
    db.commit()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="dpdp_correct_data",
        resource_type="patient_profile",
        resource_id=pat.id,
        patient_id=pat.id,
        reason="Data principal corrected personal details",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return {"updated": True}


@router.put("/nominee")
def set_nominee(
    payload: DpdpNomineeIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = _get_patient(db, actor)
    pat.nominee_name_enc = crypto_service.encrypt_str(payload.nominee_name)
    pat.nominee_contact_enc = crypto_service.encrypt_str(payload.nominee_contact)
    db.commit()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="dpdp_set_nominee",
        resource_type="patient_profile",
        resource_id=pat.id,
        patient_id=pat.id,
        reason="Data principal updated nominee",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return {"nominee_updated": True}


@router.post("/erase")
def erase_my_account(
    request: Request,
    response: Response,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    pat = (
        db.query(PatientProfile)
        .filter(PatientProfile.user_id == actor.id, PatientProfile.is_deleted.is_(False))
        .first()
    )
    export_service.erase_patient_account(
        db,
        user=actor,
        patient=pat,
        client_ip=request.client.host if request.client else None,
    )
    clear_auth_cookies(response)
    return {"erased": True}
