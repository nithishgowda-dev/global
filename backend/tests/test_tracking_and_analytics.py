from datetime import datetime, timedelta, timezone
import re
import uuid
from app.core.crypto import crypto_service
from app.db.models import HealthcareFacility, HealthMeasurement, PatientProfile, User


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


def test_measurements_clinical_rules_ml_secondary_and_sync_idempotency(test_ctx, capsys):
    client = test_ctx["client"]
    pat1 = test_ctx["patient1"]
    pat2 = test_ctx["patient2"]

    csrf = _login_phone(client, "+919000000001", capsys)

    # 1. Seed 10 baseline normal readings so ML IsolationForest has stable quantile offset
    for i in range(10):
        res = client.post(
            f"/api/v1/patients/{pat1.id}/measurements",
            headers={"X-CSRF-Token": csrf},
            json={
                "measurement_type": "blood_pressure",
                "systolic_mmhg": 120 + (i % 3),
                "diastolic_mmhg": 80 + (i % 2),
                "pulse_bpm": 72,
            },
        )
        assert res.status_code == 201
        assert res.json()["rule_flag"] == "normal"
        assert "discuss with a doctor" in res.json()["flag_explanation"].lower()

    # 2. Urgent threshold (>= 180) triggers primary clinical rule + ML secondary signal computation
    urgent = client.post(
        f"/api/v1/patients/{pat1.id}/measurements",
        headers={"X-CSRF-Token": csrf},
        json={
            "measurement_type": "blood_pressure",
            "systolic_mmhg": 182,
            "diastolic_mmhg": 94,
            "pulse_bpm": 98,
        },
    )
    assert urgent.status_code == 201
    body = urgent.json()
    assert body["rule_flag"] == "urgent_review"
    assert "above the 180 urgent-review threshold" in body["flag_explanation"]
    assert "WHO HEARTS" in body["flag_source_citation"]
    assert "discuss with a doctor" in body["flag_explanation"].lower()
    assert "you have" not in body["flag_explanation"].lower()
    assert body["ml_anomaly_score"] is not None
    assert body["ml_is_secondary_anomaly"] is True

    # 3. Fasting blood sugar caution + low SpO2 urgent_review
    sugar = client.post(
        f"/api/v1/patients/{pat1.id}/measurements",
        headers={"X-CSRF-Token": csrf},
        json={
            "measurement_type": "blood_sugar",
            "glucose_mg_dl": 134,
            "glucose_context": "fasting",
        },
    )
    assert sugar.status_code == 201
    assert sugar.json()["rule_flag"] == "caution"
    assert "ICMR" in sugar.json()["flag_source_citation"]

    spo2 = client.post(
        f"/api/v1/patients/{pat1.id}/measurements",
        headers={"X-CSRF-Token": csrf},
        json={"measurement_type": "spo2", "spo2_pct": 89},
    )
    assert spo2.status_code == 201
    assert spo2.json()["rule_flag"] == "urgent_review"

    # 4. Offline batch /sync with client_idempotency_key deduplication
    key1 = str(uuid.uuid4())
    key2 = str(uuid.uuid4())
    sync1 = client.post(
        f"/api/v1/patients/{pat1.id}/measurements/sync",
        headers={"X-CSRF-Token": csrf},
        json={
            "items": [
                {"measurement_type": "temperature", "temperature_c": 38.4, "client_idempotency_key": key1},
                {"measurement_type": "weight", "weight_kg": 61.5, "client_idempotency_key": key2},
            ]
        },
    )
    assert sync1.status_code == 200
    assert sync1.json()["synced_count"] == 2
    assert sync1.json()["deduplicated_count"] == 0

    sync_dup = client.post(
        f"/api/v1/patients/{pat1.id}/measurements/sync",
        headers={"X-CSRF-Token": csrf},
        json={
            "items": [
                {"measurement_type": "temperature", "temperature_c": 38.4, "client_idempotency_key": key1},
                {"measurement_type": "weight", "weight_kg": 61.5, "client_idempotency_key": key2},
            ]
        },
    )
    assert sync_dup.status_code == 200
    assert sync_dup.json()["synced_count"] == 0
    assert sync_dup.json()["deduplicated_count"] == 2

    # 5. Trend endpoint + cross-patient RBAC enforcement
    trend = client.get(f"/api/v1/patients/{pat1.id}/measurements?days=7")
    assert trend.status_code == 200
    assert trend.json()["total_count"] == 15
    assert trend.json()["urgent_count"] == 2

    assert client.get(f"/api/v1/patients/{pat2.id}/measurements").status_code == 403


def test_k_anonymity_analytics_suppression_and_csv_export(test_ctx, capsys):
    client = test_ctx["client"]
    db = test_ctx["db"]
    now = datetime.now(timezone.utc)

    # Set pat1 & pat2 to SmallDistrict (only 2 patients -> < 10 -> MUST be suppressed)
    pat1 = test_ctx["patient1"]
    pat2 = test_ctx["patient2"]
    pat1.district = "SmallHamlet"
    pat2.district = "SmallHamlet"
    db.flush()

    # Create 11 patients in "LargeDistrict" (>= 10 -> shown)
    for i in range(11):
        phone = f"+91911111{2000 + i}"
        u = User(
            role="patient",
            phone_hash=crypto_service.hash_identifier(phone),
            phone_enc=crypto_service.encrypt_str(phone),
            full_name=f"Large District Pat {i}",
            is_verified=True,
            is_active=True,
        )
        db.add(u)
        db.flush()
        p = PatientProfile(
            user_id=u.id,
            district="LargeDistrict",
            state="Karnataka",
            age_years=40 + i,
            sex="female",
        )
        db.add(p)
        db.flush()
        db.add(
            HealthMeasurement(
                patient_id=p.id,
                recorded_by_user_id=u.id,
                measurement_type="blood_pressure",
                systolic_mmhg=150 if i < 3 else 120,
                diastolic_mmhg=95 if i < 3 else 78,
                measured_at=now - timedelta(days=1),
                rule_flag="caution" if i < 3 else "normal",
            )
        )

    db.add(
        HealthcareFacility(
            name="Rural PHC Demo",
            facility_type="phc",
            address="Main Road",
            district="LargeDistrict",
            state="Karnataka",
            latitude=12.5,
            longitude=76.9,
            verified=True,
            source="NHM Seed",
        )
    )
    db.commit()

    # Patient denied on analytics
    _login_phone(client, "+919000000001", capsys)
    assert client.get("/api/v1/analytics/overview").status_code == 403

    # Admin allowed
    _login_staff(client, "admin@gramhealth.demo", "AdminPass123!")
    overview = client.get("/api/v1/analytics/overview")
    assert overview.status_code == 200
    data = overview.json()
    assert data["k_anonymity_threshold"] == 10

    groups = {g["group"]: g for g in data["groups"]}
    assert groups["SmallHamlet"]["suppressed"] is True
    assert groups["SmallHamlet"]["patient_count"] is None
    assert groups["SmallHamlet"]["elevated_bp_pct"] is None

    assert groups["LargeDistrict"]["suppressed"] is False
    assert groups["LargeDistrict"]["patient_count"] == 11
    assert groups["LargeDistrict"]["elevated_bp_pct"] > 0

    csv_res = client.get("/api/v1/analytics/export.csv")
    assert csv_res.status_code == 200
    csv_text = csv_res.text
    assert "LargeDistrict" in csv_text
    assert "SmallHamlet" not in csv_text
    assert "Large District Pat" not in csv_text
