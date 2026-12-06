from datetime import date, datetime, timedelta, timezone
import re
import uuid
from app.services import osm_service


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


def test_facilities_haversine_nominatim_cache_and_overpass_unverified(test_ctx, monkeypatch, capsys):
    client = test_ctx["client"]
    osm_service.clear_nominatim_cache()

    # Patient cannot create facilities
    _login_phone(client, "+919000000001", capsys)
    deny = client.post(
        "/api/v1/facilities",
        json={
            "name": "Unauthorized Clinic",
            "facility_type": "clinic",
            "address": "Road",
            "district": "Mandya",
            "state": "Karnataka",
            "latitude": 12.5,
            "longitude": 76.9,
        },
    )
    assert deny.status_code == 403

    # Admin creates near & far verified facilities
    admin_csrf = _login_staff(client, "admin@gramhealth.demo", "AdminPass123!")
    r1 = client.post(
        "/api/v1/facilities",
        headers={"X-CSRF-Token": admin_csrf},
        json={
            "name": "Mandya Central PHC",
            "facility_type": "phc",
            "address": "MC Road",
            "district": "Mandya",
            "state": "Karnataka",
            "latitude": 12.5218,
            "longitude": 76.8951,
            "emergency_capable": True,
            "verified": True,
        },
    )
    assert r1.status_code == 201
    assert r1.json()["verified"] is True

    r2 = client.post(
        "/api/v1/facilities",
        headers={"X-CSRF-Token": admin_csrf},
        json={
            "name": "Hassan Regional Hospital",
            "facility_type": "govt_hospital",
            "address": "BM Road",
            "district": "Hassan",
            "state": "Karnataka",
            "latitude": 13.0072,
            "longitude": 76.0962,
            "emergency_capable": True,
            "verified": True,
        },
    )
    assert r2.status_code == 201

    # Mock Overpass API returning unverified OSM pharmacy
    monkeypatch.setattr(
        "app.api.v1.facilities.fetch_overpass_facilities",
        lambda lat, lng, radius_m: [
            {
                "external_osm_id": "node/987654",
                "name": "Village Corner Pharmacy",
                "facility_type": "pharmacy",
                "address": "Imported from OpenStreetMap",
                "latitude": 12.53,
                "longitude": 76.90,
                "phone": None,
                "emergency_capable": False,
                "open_24x7": False,
                "services": ["pharmacy"],
            }
        ],
    )
    imp = client.post(
        "/api/v1/facilities/import-overpass",
        headers={"X-CSRF-Token": admin_csrf},
        json={"district": "Mandya", "state": "Karnataka", "latitude": 12.5218, "longitude": 76.8951},
    )
    assert imp.status_code == 200
    assert imp.json()["imported_count"] == 1
    assert imp.json()["verified_default"] is False

    # Query sorted from Mandya coordinates: nearest first, includes verified & unverified flags
    listed = client.get("/api/v1/facilities?lat=12.5218&lng=76.8951")
    assert listed.status_code == 200
    rows = listed.json()
    assert len(rows) == 3
    assert rows[0]["name"] == "Mandya Central PHC"
    assert rows[0]["distance_km"] == 0.0
    osm_row = [r for r in rows if r["name"] == "Village Corner Pharmacy"][0]
    assert osm_row["verified"] is False
    assert "openstreetmap.org" in osm_row["osm_directions_url"]

    # Admin verifies imported facility
    ver = client.patch(
        f"/api/v1/facilities/{osm_row['id']}/verify?verified=true",
        headers={"X-CSRF-Token": admin_csrf},
    )
    assert ver.status_code == 200
    assert ver.json()["verified"] is True

    # Geocode fallback + cache reuse check
    g1 = client.get("/api/v1/facilities/geocode?q=Mandya")
    assert g1.status_code == 200
    assert g1.json()["cached"] is False
    g2 = client.get("/api/v1/facilities/geocode?q=Mandya")
    assert g2.status_code == 200
    assert g2.json()["cached"] is True


def test_health_camps_and_schemes_workflow(test_ctx, capsys):
    client = test_ctx["client"]
    now = datetime.now(timezone.utc)

    # ASHA creates & publishes camp
    asha_csrf = _login_phone(client, "+919000000003", capsys)
    camp_res = client.post(
        "/api/v1/camps",
        headers={"X-CSRF-Token": asha_csrf},
        json={
            "title": "Kirugavalu Maternal Health Camp",
            "description": "Free BP, anemia, and ANC checkup camp.",
            "district": "Mandya",
            "state": "Karnataka",
            "location_name": "PHC Courtyard",
            "starts_at": (now + timedelta(days=3)).isoformat(),
            "ends_at": (now + timedelta(days=3, hours=4)).isoformat(),
            "services_offered": ["BP", "HB Test"],
            "max_capacity": 50,
        },
    )
    assert camp_res.status_code == 201
    camp_id = camp_res.json()["id"]
    assert camp_res.json()["status"] == "draft"

    # Draft camp hidden from public list
    assert len(client.get("/api/v1/camps").json()) == 0

    pub = client.patch(f"/api/v1/camps/{camp_id}/publish", headers={"X-CSRF-Token": asha_csrf})
    assert pub.status_code == 200
    assert pub.json()["status"] == "published"
    assert len(client.get("/api/v1/camps").json()) == 1

    # Patient registers with idempotency key
    pat_csrf = _login_phone(client, "+919000000001", capsys)
    idem = str(uuid.uuid4())
    reg1 = client.post(
        f"/api/v1/camps/{camp_id}/register",
        headers={"X-CSRF-Token": pat_csrf},
        json={
            "patient_id": test_ctx["patient1"].id,
            "attendee_name": "Lakshmi Devi",
            "client_idempotency_key": idem,
        },
    )
    assert reg1.status_code == 201
    reg2 = client.post(
        f"/api/v1/camps/{camp_id}/register",
        headers={"X-CSRF-Token": pat_csrf},
        json={
            "patient_id": test_ctx["patient1"].id,
            "attendee_name": "Lakshmi Devi",
            "client_idempotency_key": idem,
        },
    )
    assert reg2.status_code == 201
    assert reg2.json()["id"] == reg1.json()["id"]
    assert client.get("/api/v1/camps").json()[0]["registered_count"] == 1

    # Admin strictly denied attendee roster PII
    admin_csrf = _login_staff(client, "admin@gramhealth.demo", "AdminPass123!")
    assert client.get(f"/api/v1/camps/{camp_id}/registrations").status_code == 403

    # ASHA views roster and marks attendance
    asha_csrf = _login_phone(client, "+919000000003", capsys)
    roster = client.get(f"/api/v1/camps/{camp_id}/registrations")
    assert roster.status_code == 200
    assert roster.json()[0]["attendee_name"] == "Lakshmi Devi"

    att = client.patch(
        f"/api/v1/camps/{camp_id}/attendance",
        headers={"X-CSRF-Token": asha_csrf},
        json={"registration_id": reg1.json()["id"], "attendance_status": "attended"},
    )
    assert att.status_code == 200
    assert att.json()["attendance_status"] == "attended"
    assert att.json()["checked_in_at"] is not None

    # Admin creates localized scheme
    admin_csrf = _login_staff(client, "admin@gramhealth.demo", "AdminPass123!")
    sch = client.post(
        "/api/v1/schemes",
        headers={"X-CSRF-Token": admin_csrf},
        json={
            "slug": "pmjay-test",
            "title_i18n": {"en-IN": "PM-JAY", "hi-IN": "आयुष्मान भारत - पीएमजेएवाई"},
            "summary_i18n": {"en-IN": "Health insurance cover", "hi-IN": "स्वास्थ्य बीमा कवर"},
            "eligibility_i18n": {"en-IN": "SECC families", "hi-IN": "पात्र ग्रामीण परिवार"},
            "benefits_i18n": {"en-IN": "Cashless treatment", "hi-IN": "निःशुल्क उपचार"},
            "level": "central",
            "official_url": "https://pmjay.gov.in/",
            "publisher": "NHA",
            "last_checked_at": date(2026, 12, 1).isoformat(),
        },
    )
    assert sch.status_code == 201
    hi_list = client.get("/api/v1/schemes?lang=hi-IN")
    assert hi_list.status_code == 200
    assert "आयुष्मान भारत" in hi_list.json()[0]["title"]


def test_all_31_karnataka_districts_supported_and_seeded(test_ctx):
    from scripts.seed_data import ensure_karnataka_district_facilities

    client = test_ctx["client"]
    ensure_karnataka_district_facilities(test_ctx["db"])

    dists = client.get("/api/v1/facilities/districts")
    assert dists.status_code == 200
    names = [d["name"] for d in dists.json()]
    assert len(names) == 31
    for expected in ("Bagalkote", "Belagavi", "Bengaluru Urban", "Dakshina Kannada", "Kalaburagi", "Mandya", "Mysuru", "Tumakuru", "Udupi", "Vijayanagara"):
        assert expected in names

    # Alias lookup ('Tumkur' -> 'Tumakuru') and geocoding work
    tumkur_res = client.get("/api/v1/facilities?district=Tumkur")
    assert tumkur_res.status_code == 200
    assert any(f["district"] == "Tumakuru" for f in tumkur_res.json())

    geo_belagavi = client.get("/api/v1/facilities/geocode?q=Belagavi")
    assert geo_belagavi.status_code == 200
    assert "Belagavi" in geo_belagavi.json()["display_name"]


def test_schemes_return_all_6_languages_when_seeded(test_ctx):
    from scripts.seed_data import seed_all

    client = test_ctx["client"]
    seed_all(test_ctx["db"])

    for lang_code, marker in [
        ("en-IN", "Ayushman Bharat"),
        ("hi-IN", "आयुष्मान भारत"),
        ("kn-IN", "ಆಯುಷ್ಮಾನ್ ಭಾರತ್"),
        ("ta-IN", "ஆயுஷ்மான் பாரத்"),
        ("te-IN", "ఆయుష్మాన్ భారత్"),
        ("ml-IN", "ആയുഷ്മാൻ ഭാരത്"),
    ]:
        res = client.get(f"/api/v1/schemes?lang={lang_code}")
        assert res.status_code == 200
        rows = res.json()
        assert len(rows) >= 5
        pmjay = next(x for x in rows if x["slug"] == "pm-jay")
        assert marker in pmjay["title"]
        assert set(pmjay["translations"].keys()) == {"en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"}
