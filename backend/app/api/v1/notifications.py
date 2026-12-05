from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.config import get_settings
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles, verify_patient_access
from app.db.models import DoctorProfile, Notification, PatientProfile, Prescription, Reminder, User
from app.db.session import get_db
from app.schemas.phase9 import NotificationOut, ReminderCreateFromRxIn, ReminderOut
from app.services.scheduler import process_due_reminders

router = APIRouter(tags=["notifications-and-reminders"])


@router.get("/notifications/channels")
def notification_channels():
    settings = get_settings()
    return {
        "in_app_enabled": True,
        "sms_enabled": settings.SMS_PROVIDER != "demo",
        "whatsapp_enabled": False,
        "web_push_enabled": False,
        "note": "SMS/WhatsApp/Web-Push stay disabled without external provider keys.",
    }


@router.get("/notifications", response_model=list[NotificationOut])
def list_my_notifications(
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor", "admin")),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == actor.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        NotificationOut(
            id=n.id,
            category=n.category,
            channel=n.channel,
            title=n.title,
            body=crypto_service.decrypt_str(n.body_enc),
            delivery_status=n.delivery_status,
            is_read=n.is_read,
            read_at=n.read_at,
            action_url=n.action_url,
            created_at=n.created_at,
        )
        for n in rows
    ]


@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: str,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor", "admin")),
    db: Session = Depends(get_db),
):
    notif = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == actor.id)
        .first()
    )
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notif.is_read = True
    notif.read_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "read", "id": notification_id}


@router.get("/reminders", response_model=list[ReminderOut])
def list_reminders(
    request: Request,
    patient_id: str | None = None,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    target_patient_id = patient_id
    if target_patient_id:
        verify_patient_access(db, actor, target_patient_id, "read_reminders", request=request)
        rows = (
            db.query(Reminder)
            .filter(Reminder.patient_id == target_patient_id)
            .order_by(Reminder.scheduled_at.asc())
            .all()
        )
    elif actor.role == "patient":
        pat = db.query(PatientProfile).filter(PatientProfile.user_id == actor.id).first()
        rows = (
            db.query(Reminder)
            .filter(Reminder.patient_id == pat.id)
            .order_by(Reminder.scheduled_at.asc())
            .all()
            if pat
            else []
        )
    else:
        rows = (
            db.query(Reminder)
            .filter(Reminder.user_id == actor.id)
            .order_by(Reminder.scheduled_at.asc())
            .all()
        )

    return [
        ReminderOut(
            id=r.id,
            patient_id=r.patient_id,
            reminder_type=r.reminder_type,
            prescription_id=r.prescription_id,
            appointment_id=r.appointment_id,
            title=r.title,
            scheduled_at=r.scheduled_at,
            status=r.status,
            last_triggered_at=r.last_triggered_at,
        )
        for r in rows
    ]


@router.post("/reminders/from-prescription/{prescription_id}", response_model=ReminderOut, status_code=201)
def create_medication_reminder_from_prescription(
    prescription_id: str,
    payload: ReminderCreateFromRxIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "doctor")),
    db: Session = Depends(get_db),
):
    """
    Safety invariant: medication reminders may ONLY be created from an active,
    doctor-entered Prescription verified in the database (never free-text or AI-originated).
    """
    rx = (
        db.query(Prescription)
        .filter(
            Prescription.id == prescription_id,
            Prescription.is_deleted.is_(False),
            Prescription.status == "active",
        )
        .first()
    )
    if not rx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active doctor-entered prescription not found; medication reminders require a verified prescription.",
        )

    doc = (
        db.query(DoctorProfile)
        .filter(DoctorProfile.id == rx.doctor_id, DoctorProfile.is_verified_doctor.is_(True))
        .first()
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Prescription author is not a verified doctor",
        )

    pat = verify_patient_access(db, actor, rx.patient_id, "create_med_reminder", request=request)
    med_name = crypto_service.decrypt_str(rx.medication_name_enc)
    dosage = crypto_service.decrypt_str(rx.dosage_enc)

    rem = Reminder(
        patient_id=pat.id,
        user_id=pat.user_id,
        reminder_type="medication",
        prescription_id=rx.id,
        title=f"Take {med_name} ({dosage}) per Dr. order",
        scheduled_at=payload.scheduled_at,
        recurrence_cron=payload.recurrence_cron,
        status="active",
    )
    db.add(rem)
    db.commit()
    db.refresh(rem)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="create_medication_reminder",
        resource_type="reminder",
        resource_id=rem.id,
        patient_id=pat.id,
        reason=f"Created medication reminder from doctor prescription {rx.id}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return ReminderOut(
        id=rem.id,
        patient_id=rem.patient_id,
        reminder_type=rem.reminder_type,
        prescription_id=rem.prescription_id,
        appointment_id=rem.appointment_id,
        title=rem.title,
        scheduled_at=rem.scheduled_at,
        status=rem.status,
        last_triggered_at=rem.last_triggered_at,
    )


@router.post("/reminders/process-due")
def trigger_due_reminders_now(
    _: None = Depends(require_csrf_if_cookie),
    _actor: User = Depends(require_roles("admin", "doctor")),
    db: Session = Depends(get_db),
):
    count = process_due_reminders(db)
    return {"delivered_count": count}
