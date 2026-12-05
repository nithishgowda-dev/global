from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy import event
from sqlalchemy.orm import Session
from app.core.crypto import crypto_service
from app.db.models import AuditLog


def register_audit_immutability() -> None:
    @event.listens_for(AuditLog, "before_update")
    def _prevent_update(*_args, **_kwargs) -> None:
        raise RuntimeError("AuditLog entries are immutable and cannot be updated")

    @event.listens_for(AuditLog, "before_delete")
    def _prevent_delete(*_args, **_kwargs) -> None:
        raise RuntimeError("AuditLog entries are immutable and cannot be deleted")


def record_audit(
    db: Session,
    *,
    actor_user_id: str | UUID | None,
    actor_role: str,
    action: str,
    resource_type: str,
    resource_id: str | UUID | None = None,
    patient_id: str | UUID | None = None,
    reason: str,
    outcome: str = "allowed",
    client_ip: str | None = None,
    user_agent: str | None = None,
) -> AuditLog:
    entry = AuditLog(
        actor_user_id=str(actor_user_id) if actor_user_id else None,
        actor_role=actor_role,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else None,
        patient_id=str(patient_id) if patient_id else None,
        reason=reason[:255],
        ip_hash=crypto_service.sha256_hex(client_ip) if client_ip else None,
        user_agent_short=user_agent[:160] if user_agent else None,
        outcome=outcome,
        occurred_at=datetime.now(timezone.utc),
    )
    db.add(entry)
    db.commit()
    return entry
