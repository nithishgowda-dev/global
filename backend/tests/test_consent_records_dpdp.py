import re
from scripts.seed_data import seed_all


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


def test_consent_revocation_and_encrypted_records_lifecycle(test_ctx, capsys):
    client = test_ctx["client"]
    pat1_id = test_ctx["patient1"].id

    # Patient1 adds a health record, allergy, emergency contact
    pat_csrf = _login_phone(client, "+919000000001", capsys)
    rec = client.post(
        f"/api/v1/patients/{pat1_id}/records",
        headers={"X-CSRF-Token": pat_csrf},
        json={
            "record_type": "medical_history",
            "title": "Fever Clinic Visit",
            "summary": "Mild viral fever resolved with hydration.",
            "recorded_date": "2026-12-01",
        },
    )
    assert rec.status_code == 201
    assert rec.json()["summary"] == "Mild viral fever resolved with hydration."

    alg = client.post(
        f"/api/v1/patients/{pat1_id}/allergies",
        headers={"X-CSRF-Token": pat_csrf},
        json={"allergen": "Penicillin", "reaction": "Hives", "severity": "severe"},
    )
    assert alg.status_code == 201

    # Patient cannot write prescriptions (Doctor ONLY)
    rx_denied = client.post(
        f"/api/v1/patients/{pat1_id}/prescriptions",
        headers={"X-CSRF-Token": pat_csrf},
        json={
            "medication_name": "Metformin",
            "dosage": "500mg",
            "frequency_code": "OD",
            "duration_days": 30,
            "start_date": "2026-12-05",
            "end_date": "2027-01-04",
        },
    )
    assert rx_denied.status_code == 403

    # Consented Doctor reads records and creates prescription + consultation
    doc_csrf = _login_staff(client, "doctor@gramhealth.demo", "DoctorPass123!")
    assert len(client.get(f"/api/v1/patients/{pat1_id}/records").json()) == 1

    rx_ok = client.post(
        f"/api/v1/patients/{pat1_id}/prescriptions",
        headers={"X-CSRF-Token": doc_csrf},
        json={
            "medication_name": "Amlodipine",
            "dosage": "5mg",
            "frequency_code": "OD",
            "duration_days": 30,
            "start_date": "2026-12-05",
            "end_date": "2027-01-04",
        },
    )
    assert rx_ok.status_code == 201

    cons = client.post(
        f"/api/v1/patients/{pat1_id}/consultations",
        headers={"X-CSRF-Token": doc_csrf},
        json={"chief_complaint": "Headache", "clinical_notes": "BP 138/88, continue lifestyle plan."},
    )
    assert cons.status_code == 201

    # Patient revokes caregiver consent -> Caregiver immediately blocked
    pat_csrf = _login_phone(client, "+919000000001", capsys)
    cg_consent_id = test_ctx["cg_consent"].id
    rev = client.post(
        f"/api/v1/consents/{cg_consent_id}/revoke",
        headers={"X-CSRF-Token": pat_csrf},
        json={"reason": "No longer needed"},
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "revoked"

    _login_phone(client, "+919000000004", capsys)
    assert client.get(f"/api/v1/patients/{pat1_id}/records").status_code == 403


def test_asha_assisted_registration_and_dpdp_rights(test_ctx, capsys):
    client = test_ctx["client"]

    # ASHA registers a new patient with consent
    asha_csrf = _login_phone(client, "+919000000003", capsys)
    created = client.post(
        "/api/v1/patients/register-assisted",
        headers={"X-CSRF-Token": asha_csrf},
        json={
            "full_name": "Kamala Bai",
            "phone": "+919888877777",
            "district": "Mandya",
            "state": "Karnataka",
            "age_years": 58,
            "sex": "female",
            "dpdp_consent_accepted": True,
        },
    )
    assert created.status_code == 201
    new_pat_id = created.json()["id"]
    assert client.get(f"/api/v1/patients/{new_pat_id}/profile").status_code == 200

    # DPDP notice in all 6 languages
    for lang in ("en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"):
        notice = client.get(f"/api/v1/consents/notice?lang={lang}")
        assert notice.status_code == 200
        assert notice.json()["title"]

    # Patient1 tests DPDP correct, nominee, JSON & PDF export, and erase
    pat_csrf = _login_phone(client, "+919000000001", capsys)
    assert client.patch(
        "/api/v1/dpdp/correct",
        headers={"X-CSRF-Token": pat_csrf},
        json={"blood_group": "O+"},
    ).status_code == 200

    assert client.put(
        "/api/v1/dpdp/nominee",
        headers={"X-CSRF-Token": pat_csrf},
        json={"nominee_name": "Anitha", "nominee_contact": "+919777766666"},
    ).status_code == 200

    exp_json = client.get("/api/v1/dpdp/export?format=json")
    assert exp_json.status_code == 200
    assert exp_json.json()["profile"]["blood_group"] == "O+"
    assert exp_json.json()["profile"]["nominee_name"] == "Anitha"

    exp_pdf = client.get("/api/v1/dpdp/export?format=pdf")
    assert exp_pdf.status_code == 200
    assert exp_pdf.content.startswith(b"%PDF")

    erased = client.post("/api/v1/dpdp/erase", headers={"X-CSRF-Token": pat_csrf})
    assert erased.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401


def test_seed_creates_over_50_synthetic_patients(tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.db.base import Base

    eng = create_engine(f"sqlite:///{tmp_path / 'seed_check.db'}", future=True)
    Base.metadata.create_all(bind=eng)
    db = sessionmaker(bind=eng, expire_on_commit=False)()
    res = seed_all(db)
    assert res["status"] == "seeded"
    assert res["patients"] >= 50
    db.close()
