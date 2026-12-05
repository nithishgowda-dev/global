import re
import pytest
from app.db.models import AuditLog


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


def test_rbac_denial_matrix_and_admin_no_phi(test_ctx, capsys):
    client = test_ctx["client"]
    pat1_id = test_ctx["patient1"].id
    pat2_id = test_ctx["patient2"].id

    # Unauthenticated denied
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/patients").status_code == 401
    assert client.get("/api/v1/admin/users").status_code == 401

    # Patient1: self allowed, patient2 denied, admin denied
    _login_phone(client, "+919000000001", capsys)
    assert len(client.get("/api/v1/patients").json()) == 1
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 200
    assert client.get(f"/api/v1/patients/{pat2_id}/profile").status_code == 403
    assert client.get("/api/v1/admin/users").status_code == 403
    assert client.get("/api/v1/admin/audit-logs").status_code == 403

    # Caregiver: consented patient1 allowed, unconsented patient2 denied
    _login_phone(client, "+919000000004", capsys)
    assert len(client.get("/api/v1/patients").json()) == 1
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 200
    assert client.get(f"/api/v1/patients/{pat2_id}/profile").status_code == 403
    assert client.get("/api/v1/admin/users").status_code == 403

    # Revoke caregiver consent -> immediately denied on patient1
    test_ctx["cg_consent"].status = "revoked"
    test_ctx["db"].commit()
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 403

    # ASHA: assigned patient1 allowed, unassigned patient2 denied
    _login_phone(client, "+919000000003", capsys)
    assert len(client.get("/api/v1/patients").json()) == 1
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 200
    assert client.get(f"/api/v1/patients/{pat2_id}/profile").status_code == 403
    assert client.get("/api/v1/admin/users").status_code == 403

    # Verified Doctor: consented patient1 allowed, unconsented patient2 denied
    _login_staff(client, "doctor@gramhealth.demo", "DoctorPass123!")
    assert len(client.get("/api/v1/patients").json()) == 1
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 200
    assert client.get(f"/api/v1/patients/{pat2_id}/profile").status_code == 403
    assert client.get("/api/v1/admin/users").status_code == 403

    # Unverified Doctor: denied even if queried
    _login_staff(client, "newdoc@gramhealth.demo", "DoctorPass123!")
    assert client.get("/api/v1/patients").json() == []
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 403

    # Admin: allowed on /admin/*, DENIED on all patient-level PHI endpoints
    csrf = _login_staff(client, "admin@gramhealth.demo", "AdminPass123!")
    assert client.get("/api/v1/patients").status_code == 403
    assert client.get(f"/api/v1/patients/{pat1_id}/profile").status_code == 403
    assert client.get("/api/v1/admin/users").status_code == 200
    ver = client.patch(
        f"/api/v1/admin/users/{test_ctx['unverified_doctor'].id}/verify",
        headers={"X-CSRF-Token": csrf},
    )
    assert ver.status_code == 200
    assert ver.json()["is_verified"] is True

    logs = client.get("/api/v1/admin/audit-logs")
    assert logs.status_code == 200
    outcomes = {row["outcome"] for row in logs.json()}
    assert "allowed" in outcomes and "denied" in outcomes


def test_audit_log_is_immutable(test_ctx, capsys):
    client = test_ctx["client"]
    _login_phone(client, "+919000000001", capsys)

    db = test_ctx["db"]
    entry = db.query(AuditLog).first()
    assert entry is not None

    entry.reason = "tampered"
    with pytest.raises(RuntimeError, match="immutable"):
        db.commit()
    db.rollback()

    db.delete(entry)
    with pytest.raises(RuntimeError, match="immutable"):
        db.commit()
    db.rollback()
