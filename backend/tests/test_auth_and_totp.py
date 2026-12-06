import re
import pyotp


def test_phone_otp_login_cookies_refresh_and_logout(test_ctx, capsys):
    client = test_ctx["client"]

    r = client.post("/api/v1/auth/otp/request", json={"phone": "+919000000001", "purpose": "login"})
    assert r.status_code == 200
    assert r.json()["demo_mode"] is True

    captured = capsys.readouterr().out
    match = re.search(r"\[DEMO OTP\].*code=(\d{6})", captured)
    assert match is not None
    otp_code = match.group(1)

    # Wrong OTP fails
    bad = client.post("/api/v1/auth/otp/verify", json={"phone": "+919000000001", "otp": "000000", "purpose": "login"})
    assert bad.status_code == 401

    # Valid OTP sets httpOnly cookies & csrf_token
    ok = client.post("/api/v1/auth/otp/verify", json={"phone": "+919000000001", "otp": otp_code, "purpose": "login"})
    assert ok.status_code == 200
    assert ok.json()["user"]["role"] == "patient"
    assert "access_token" in client.cookies
    assert "refresh_token" in client.cookies
    assert "csrf_token" in client.cookies

    old_refresh = client.cookies.get("refresh_token")

    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["full_name"] == "Lakshmi Devi"

    # Refresh rotates token
    ref = client.post("/api/v1/auth/refresh")
    assert ref.status_code == 200
    new_refresh = client.cookies.get("refresh_token")
    assert new_refresh != old_refresh

    # Reusing old refresh token triggers reuse detection (401) and revokes family
    client.cookies.set("refresh_token", old_refresh)
    reused = client.post("/api/v1/auth/refresh")
    assert reused.status_code == 401

    # Logout clears cookies
    out = client.post("/api/v1/auth/logout")
    assert out.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401


def test_staff_login_totp_and_csrf_protection(test_ctx):
    client = test_ctx["client"]

    r = client.post("/api/v1/auth/login", json={"email": "doctor@gramhealth.demo", "password": "DoctorPass123!"})
    assert r.status_code == 200
    csrf = r.json()["csrf_token"]

    # State-changing request with cookie auth MUST fail without X-CSRF-Token
    no_csrf = client.post("/api/v1/auth/totp/setup")
    assert no_csrf.status_code == 403

    # With valid X-CSRF-Token it succeeds
    setup = client.post("/api/v1/auth/totp/setup", headers={"X-CSRF-Token": csrf})
    assert setup.status_code == 200
    secret = setup.json()["secret"]

    code = pyotp.TOTP(secret).now()
    ver = client.post("/api/v1/auth/totp/verify", json={"code": code}, headers={"X-CSRF-Token": csrf})
    assert ver.status_code == 200
    assert ver.json()["totp_enabled"] is True

    # Subsequent login without TOTP fails
    client.post("/api/v1/auth/logout")
    missing_totp = client.post("/api/v1/auth/login", json={"email": "doctor@gramhealth.demo", "password": "DoctorPass123!"})
    assert missing_totp.status_code == 401

    # Login with valid TOTP succeeds
    ok_totp = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor@gramhealth.demo", "password": "DoctorPass123!", "totp_code": pyotp.TOTP(secret).now()},
    )
    assert ok_totp.status_code == 200


def test_direct_phone_pin_registration_and_login_without_otp(test_ctx):
    client = test_ctx["client"]

    reg = client.post(
        "/api/v1/auth/register/patient",
        json={
            "full_name": "Jaffer",
            "phone": "8217859673",
            "password": "1234",
            "role": "patient",
            "district": "Mandya",
            "state": "Karnataka",
            "preferred_language": "en-IN",
            "is_minor": False,
            "dpdp_consent_accepted": True,
        },
    )
    assert reg.status_code == 201
    assert reg.json()["user"]["full_name"] == "Jaffer"
    assert "access_token" in client.cookies

    client.post("/api/v1/auth/logout")
    bad_pin = client.post("/api/v1/auth/login/phone", json={"phone": "8217859673", "password": "wrong"})
    assert bad_pin.status_code == 401

    ok_pin = client.post("/api/v1/auth/login/phone", json={"phone": "8217859673", "password": "1234"})
    assert ok_pin.status_code == 200
    assert ok_pin.json()["user"]["full_name"] == "Jaffer"

    # Cross-format Indian mobile normalization (+91, spaces, 0-prefix) works seamlessly
    ok_prefixed = client.post("/api/v1/auth/login/phone", json={"phone": "+91 82178 59673", "password": "1234"})
    assert ok_prefixed.status_code == 200
    assert ok_prefixed.json()["user"]["full_name"] == "Jaffer"

    missing = client.post("/api/v1/auth/login/phone", json={"phone": "+917000000099", "password": "1234"})
    assert missing.status_code == 401
    assert "register" in missing.json()["detail"].lower()
