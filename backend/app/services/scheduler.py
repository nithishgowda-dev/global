import logging
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from app.core.crypto import crypto_service
from app.db.models import Notification, Reminder
from app.db.session import SessionLocal

logger = logging.getLogger("scheduler")
_scheduler: BackgroundScheduler | None = None


def process_due_reminders(db: Session | None = None, now: datetime | None = None) -> int:
    """
    Evaluate due active reminders and deliver encrypted in-app Notification rows.
    Never logs patient PHI; optional SMS/WhatsApp adapters stay disabled unless configured.
    """
    own = db is None
    session = db or SessionLocal()
    current = now or datetime.now(timezone.utc)
    delivered = 0

    try:
        due_rows = (
            session.query(Reminder)
            .filter(Reminder.status == "active")
            .all()
        )
        for rem in due_rows:
            sched = rem.scheduled_at
            if sched.tzinfo is None:
                sched = sched.replace(tzinfo=timezone.utc)
            if sched > current:
                continue

            notif = Notification(
                user_id=rem.user_id,
                category=rem.reminder_type,
                channel="in_app",
                title=rem.title,
                body_enc=crypto_service.encrypt_str(
                    f"Reminder scheduled for {sched.strftime('%Y-%m-%d %H:%M UTC')}: {rem.title}"
                ),
                delivery_status="sent",
                is_read=False,
                action_url="/appointments" if rem.reminder_type == "appointment" else "/records",
            )
            session.add(notif)
            rem.last_triggered_at = current
            if not rem.recurrence_cron:
                rem.status = "completed"
            delivered += 1

        if delivered > 0:
            session.commit()
            logger.info("Processed due reminders", extra={"count": delivered})
        return delivered
    finally:
        if own:
            session.close()


def start_reminder_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        return _scheduler
    sched = BackgroundScheduler(timezone="UTC")
    sched.add_job(process_due_reminders, "interval", seconds=60, id="gramhealth_reminders", replace_existing=True)
    sched.start()
    _scheduler = sched
    return sched


def stop_reminder_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        if _scheduler.running:
            _scheduler.shutdown(wait=False)
        _scheduler = None
