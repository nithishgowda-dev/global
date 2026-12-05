from datetime import date, datetime, timedelta, timezone
import re
import uuid
import pytest
from sqlalchemy.exc import IntegrityError
from app.core.crypto import crypto_service
from app.db.models import EmergencyContact, HealthcareFacility, Reminder
from app.services.scheduler import process_due_reminders


def _login_phone(client, phone: str, capsys) -> str:
    r = client.post("/api/v1/auth/otp/request", json={"phone": phone, "purpose": "login"})
    assert r.status_code == 200
    out = capsys.readouterr().out
    code = re.search(r"\[DEMO OTP\].*code=(\d{6})", out).group(1)
    v = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "otp": code, "purpose": "login"})
    assert v.status_code == 200
    return v.json()["csrf_token"]


def _login_staff(client, email: str, password: str) -> str:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return r.json()["csrf_token"]


def test_emergency_info_and_contacts_privacy(test_ctx, capsys):
    client = test_ctx["client"]
    db = test_ctx["db"]
    pat1 = test_ctx["patient1"]

    db.add(
        EmergencyContact(
            patient_id=pat1.id,
            contact_name_enc=crypto_service.encrypt_str("Suresh Kumar"),
            relationship="Son",
            phone_enc=crypto_service.encrypt_str("+919000000004"),
            priority_order=1,
        )
    )
    db.add(
        HealthcareFacility(
            name="Mandya District Hospital",
            facility_type="govt_hospital",
            address="MC Road",
            district="Mandya",
            state="Karnataka",
            latitude=12.5218,
            longitude=76.8951,
            emergency_capable=True,
            open_24x7=True,
            verified=True,
            source="State Health Portal",
        )
    )
    db.commit()

    # Unauthenticated returns helplines + no dispatch + emergency facilities, zero PII contacts
    pub = client.get("/api/v1/emergency/info")
    assert pub.status_code == 200
    assert pub.json()["dispatch_supported"] is False
    assert "cannot dispatch help" in pub.json()["warning_banner"].lower()
    assert [h["number"] for h in pub.json()["helplines"]] == ["112", "108", "102"]
    assert pub.json()["emergency_contacts"] == []
    assert len(pub.json()["nearest_facilities"]) == 1

    # Authenticated patient receives decrypted emergency contact
    _login_phone(client, "+919000000001", capsys)
    auth_info = client.get("/api/v1/emergency/info")
    assert auth_info.status_code == 200
    assert len(auth_info.json()["emergency_contacts"]) == 1
    assert auth_info.json()["emergency_contacts"][0]["contact_name"] == "Suresh Kumar"


def test_medication_reminders_prescription_only_and_appointments_workflow(test_ctx, capsys):
    client = test_ctx["client"]
    db = test_ctx["db"]
    pat1 = test_ctx["patient1"]
    pat2 = test_ctx["patient2"]
    now = datetime.now(timezone.utc)

    # DB CHECK constraint forbids medication reminder without prescription_id
    bad_rem = Reminder(
        patient_id=pat1.id,
        user_id=test_ctx["patient1_user"].id,
        reminder_type="medication",
        prescription_id=None,
        title="Illegal AI med reminder",
        scheduled_at=now,
    )
    db.add(bad_rem)
    with pytest.raises(IntegrityError):
        db.flush()
    db.rollback()

    # Channel status clearly reports SMS/WhatsApp/WebPush disabled without keys
    ch = client.get("/api/v1/notifications/channels")
    assert ch.status_code == 200
    assert ch.json()["in_app_enabled"] is True
    assert ch.json()["sms_enabled"] is False
    assert ch.json()["whatsapp_enabled"] is False

    # Doctor lists verified directory + adds prescription for consented pat1
    docs = client.get("/api/v1/appointments/doctors")
    assert docs.status_code == 200
    assert len(docs.json()) == 1
    doc_profile_id = docs.json()[0]["doctor_profile_id"]

    doc_csrf = _login_staff(client, "doctor@gramhealth.demo", "DoctorPass123!")
    rx = client.post(
        f"/api/v1/patients/{pat1.id}/prescriptions",
        headers={"X-CSRF-Token": doc_csrf},
        json={
            "medication_name": "Metformin",
            "dosage": "500 mg",
            "frequency_code": "OD",
            "schedule_times": ["08:00"],
            "duration_days": 30,
            "instructions": "After breakfast",
            "start_date": date(2026, 12, 1).isoformat(),
            "end_date": date(2026, 12, 31).isoformat(),
        },
    )
    assert rx.status_code == 201
    rx_id = rx.json()["id"]

    # Patient cannot create medication reminder from fake prescription ID
    pat_csrf = _login_phone(client, "+919000000001", capsys)
    bad_api = client.post(
        "/api/v1/reminders/from-prescription/nonexistent-rx",
        headers={"X-CSRF-Token": pat_csrf},
        json={"scheduled_at": (now - timedelta(minutes=5)).isoformat()},
    )
    assert bad_api.status_code == 404

    # Valid medication reminder from doctor prescription due 5 mins ago
    good_rem = client.post(
        f"/api/v1/reminders/from-prescription/{rx_id}",
        headers={"X-CSRF-Token": pat_csrf},
        json={"scheduled_at": (now - timedelta(minutes=5)).isoformat()},
    )
    assert good_rem.status_code == 201
    assert good_rem.json()["prescription_id"] == rx_id

    # Process due reminders via APScheduler worker function -> produces encrypted Notification
    delivered = process_due_reminders(db, now=now)
    assert delivered == 1

    # Patient requests appointment & offline sync idempotency
    idem = str(uuid.uuid4())
    apt_sync = client.post(
        "/api/v1/appointments/sync",
        headers={"X-CSRF-Token": pat_csrf},
        json={
            "items": [
                {
                    "patient_id": pat1.id,
                    "doctor_id": doc_profile_id,
                    "client_idempotency_key": idem,
                    "preferred_slot_start": (now + timedelta(days=2)).isoformat(),
                    "mode": "teleconsult",
                    "reason": "Review Metformin & sugar chart",
                },
                {
                    "patient_id": pat1.id,
                    "doctor_id": doc_profile_id,
                    "client_idempotency_key": idem,
                    "preferred_slot_start": (now + timedelta(days=2)).isoformat(),
                    "mode": "teleconsult",
                    "reason": "Review Metformin & sugar chart",
                },
            ]
        },
    )
    assert apt_sync.status_code == 200
    assert apt_sync.json()["synced_count"] == 1
    assert apt_sync.json()["deduplicated_count"] == 1
    apt_id = apt_sync.json()["items"][0]["id"]

    # Patient2 requests unassigned appointment (no consent to Doctor)
    pat2_csrf = _login_phone(client, "+919000000002", capsys)
    pat2_apt = client.post(
        "/api/v1/appointments",
        headers={"X-CSRF-Token": pat2_csrf},
        json={
            "patient_id": pat2.id,
            "preferred_slot_start": (now + timedelta(days=3)).isoformat(),
            "mode": "in_person",
            "reason": "General checkup",
        },
    )
    assert pat2_apt.status_code == 201
    pat2_apt_id = pat2_apt.json()["id"]

    # Doctor accepts pat1 appointment (gets auto-notification + appointment reminder),
    # and is denied (403) on unconsented pat2 appointment!
    doc_csrf = _login_staff(client, "doctor@gramhealth.demo", "DoctorPass123!")
    assert (
        client.patch(
            f"/api/v1/appointments/{pat2_apt_id}/respond",
            headers={"X-CSRF-Token": doc_csrf},
            json={"action": "accept"},
        ).status_code
        == 403
    )

    acc = client.patch(
        f"/api/v1/appointments/{apt_id}/respond",
        headers={"X-CSRF-Token": doc_csrf},
        json={"action": "accept", "doctor_note": "See you online at 10 AM"},
    )
    assert acc.status_code == 200
    assert acc.json()["status"] == "accepted"

    # Patient checks notifications (2 notifications: medication reminder + appointment accepted) and marks 1 read
    pat_csrf = _login_phone(client, "+919000000001", capsys)
    notifs = client.get("/api/v1/notifications")
    assert notifs.status_code == 200
    assert len(notifs.json()) == 2
    nid = notifs.json()[0]["id"]
    mark = client.patch(f"/api/v1/notifications/{nid}/read", headers={"X-CSRF-Token": pat_csrf})
    assert mark.status_code == 200
    assert mark.json()["status"] == "read"
