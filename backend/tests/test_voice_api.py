import re


def _login_phone(client, phone: str, capsys) -> str:
    r = client.post("/api/v1/auth/otp/request", json={"phone": phone, "purpose": "login"})
    assert r.status_code == 200
    out = capsys.readouterr().out
    code = re.search(r"\[DEMO OTP\].*code=(\d{6})", out).group(1)
    v = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "otp": code, "purpose": "login"})
    assert v.status_code == 200
    return v.json()["csrf_token"]


def test_voice_capabilities_commands_and_disabled_server_adapter(test_ctx, capsys):
    client = test_ctx["client"]

    cap = client.get("/api/v1/voice/capabilities")
    assert cap.status_code == 200
    assert cap.json()["server_voice_enabled"] is False
    assert cap.json()["supported_languages"] == ["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"]

    for lang in ("en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"):
        cmd = client.get(f"/api/v1/voice/commands?lang={lang}")
        assert cmd.status_code == 200
        assert len(cmd.json()["commands"]) >= 3

    # Unauthenticated denied
    assert client.post("/api/v1/voice/transcribe").status_code == 401

    csrf = _login_phone(client, "+919000000001", capsys)
    # Disabled by default -> returns 501 clearly
    stt = client.post("/api/v1/voice/transcribe", headers={"X-CSRF-Token": csrf})
    assert stt.status_code == 501

    tts = client.post(
        "/api/v1/voice/synthesize",
        headers={"X-CSRF-Token": csrf},
        json={"text": "Hello", "language": "en-IN"},
    )
    assert tts.status_code == 501
