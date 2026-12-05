from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import AuditLog, DoctorProfile, HealthWorkerProfile, User
from app.db.session import get_db
from app.schemas.auth import AdminUserOut, AuditLogOut

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[AdminUserOut])
def list_users(
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).filter(User.is_deleted.is_(False)).order_by(User.created_at.desc()).all()
    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_list_users",
        resource_type="user",
        reason="Admin reviewed user accounts (non-PHI metadata)",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return [
        AdminUserOut(
            id=u.id,
            role=u.role,
            full_name=u.full_name,
            is_verified=u.is_verified,
            is_active=u.is_active,
            created_at=u.created_at,
        )
        for u in users
    ]


@router.patch("/users/{user_id}/verify", response_model=AdminUserOut)
def verify_staff_user(
    user_id: str,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == user_id, User.is_deleted.is_(False)).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    target.is_verified = True
    if target.role == "doctor":
        doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == target.id).first()
        if doc:
            doc.is_verified_doctor = True
            doc.verified_at = datetime.now(timezone.utc)
    elif target.role == "health_worker":
        hw = db.query(HealthWorkerProfile).filter(HealthWorkerProfile.user_id == target.id).first()
        if hw:
            hw.is_verified = True

    db.commit()
    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_verify_user",
        resource_type="user",
        resource_id=target.id,
        reason=f"Verified {target.role} account",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return AdminUserOut(
        id=target.id,
        role=target.role,
        full_name=target.full_name,
        is_verified=target.is_verified,
        is_active=target.is_active,
        created_at=target.created_at,
    )


@router.get("/audit-logs", response_model=list[AuditLogOut])
def get_audit_logs(
    request: Request,
    limit: int = 100,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    rows = db.query(AuditLog).order_by(AuditLog.occurred_at.desc()).limit(min(limit, 500)).all()
    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_view_audit_logs",
        resource_type="audit_log",
        reason="Admin reviewed immutable audit metadata",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return [
        AuditLogOut(
            id=r.id,
            actor_user_id=r.actor_user_id,
            actor_role=r.actor_role,
            action=r.action,
            resource_type=r.resource_type,
            resource_id=r.resource_id,
            patient_id=r.patient_id,
            reason=r.reason,
            outcome=r.outcome,
            occurred_at=r.occurred_at,
        )
        for r in rows
    ]
