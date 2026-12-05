import io
import re
from datetime import date
from fpdf import FPDF
from PIL import Image
from app.db.models import ReferenceRange
from app.services.report_parser import evaluate_against_range, parse_lab_lines
from app.services.storage_service import EncryptedBlobStore


def _login_phone(client, phone: str, capsys) -> str:
    r = client.post("/api/v1/auth/otp/request", json={"phone": phone, "purpose": "login"})
    assert r.status_code == 200
    out = capsys.readouterr().out
    code = re.search(r"\[DEMO OTP\].*code=(\d{6})", out).group(1)
    v = client.post("/api/v1/auth/otp/verify", json={"phone": phone, "otp": code, "purpose": "login"})
    assert v.status_code == 200
    return v.json()["csrf_token"]


def _make_sample_lab_pdf(pages: int = 1) -> bytes:
    pdf = FPDF()
    for idx in range(pages):
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)
        if idx == 0:
            pdf.cell(0, 10, "Hemoglobin: 10.4 g/dL", new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 10, "Fasting Blood Glucose: 6.5 mmol/L", new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 10, "Serum Creatinine: 0.9 mg/dL", new_x="LMARGIN", new_y="NEXT")
            pdf.cell(0, 10, "XYZ-Lab-Code-99: 42 U/L", new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.cell(0, 10, f"Continuation page {idx + 1}", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def _seed_ranges(db):
    if db.query(ReferenceRange).count() > 0:
        return
    db.add_all(
        [
            ReferenceRange(
                test_code="HB",
                test_name="Hemoglobin",
                aliases=["hemoglobin", "hb"],
                version=1,
                sex_applicable="female",
                age_min_years=15,
                age_max_years=125,
                canonical_unit="g/dL",
                unit_conversions={"g/l": 0.1},
                low_normal=12.0,
                high_normal=15.5,
                critical_low=7.0,
                critical_high=19.0,
                source_title="WHO Anaemia Guideline",
                source_publisher="WHO",
                source_url="https://www.who.int/",
                last_reviewed_at=date(2026, 11, 1),
            ),
            ReferenceRange(
                test_code="GLU_FAST",
                test_name="Fasting Blood Glucose",
                aliases=["fasting blood glucose", "fbs"],
                version=1,
                sex_applicable="all",
                age_min_years=0,
                age_max_years=125,
                canonical_unit="mg/dL",
                unit_conversions={"mmol/l": 18.0182},
                low_normal=70.0,
                high_normal=99.0,
                critical_low=54.0,
                critical_high=250.0,
                source_title="ICMR Diabetes Guideline",
                source_publisher="ICMR",
                source_url="https://main.icmr.nic.in/",
                last_reviewed_at=date(2026, 11, 1),
            ),
            ReferenceRange(
                test_code="CREAT",
                test_name="Serum Creatinine",
                aliases=["serum creatinine", "creatinine"],
                version=1,
                sex_applicable="all",
                age_min_years=15,
                age_max_years=125,
                canonical_unit="mg/dL",
                unit_conversions={},
                low_normal=0.6,
                high_normal=1.2,
                source_title="NHP India Lab Ranges",
                source_publisher="NHP India",
                source_url="https://www.nhp.gov.in/",
                last_reviewed_at=date(2026, 11, 1),
            ),
        ]
    )
    db.commit()


def test_file_upload_rejection_rules(test_ctx, capsys):
    client = test_ctx["client"]
    csrf = _login_phone(client, "+919000000001", capsys)

    # 1. Spoofed executable disguised as .pdf
    bad_magic = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("malware.pdf", b"MZ\x90\x00<script>alert(1)</script>", "application/pdf")},
    )
    assert bad_magic.status_code == 400

    # 2. Disallowed extension
    bad_ext = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("script.html", b"<html></html>", "text/html")},
    )
    assert bad_ext.status_code == 400

    # 3. Extension vs magic mismatch (PNG bytes named .jpg)
    buf = io.BytesIO()
    Image.new("RGB", (20, 20), color="white").save(buf, format="PNG")
    mismatch = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("fake.jpg", buf.getvalue(), "image/jpeg")},
    )
    assert mismatch.status_code == 400

    # 4. Oversized > 10 MB
    too_big = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("huge.pdf", b"%PDF-1.4\n" + b"0" * (10 * 1024 * 1024 + 50), "application/pdf")},
    )
    assert too_big.status_code == 400

    # 5. PDF with /JavaScript token
    js_pdf = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("js.pdf", b"%PDF-1.4\n/JavaScript (alert(1))\n%%EOF", "application/pdf")},
    )
    assert js_pdf.status_code == 400

    # 6. PDF with > 20 pages
    long_pdf = _make_sample_lab_pdf(pages=21)
    too_many_pages = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("long.pdf", long_pdf, "application/pdf")},
    )
    assert too_many_pages.status_code == 400


def test_pdf_ocr_parse_confirmation_and_encrypted_storage(test_ctx, capsys, tmp_path, monkeypatch):
    store = EncryptedBlobStore(base_dir=str(tmp_path / "vault"))
    monkeypatch.setattr("app.api.v1.reports.blob_store", store)
    monkeypatch.setattr("app.services.ocr_service.blob_store", store)

    client = test_ctx["client"]
    _seed_ranges(test_ctx["db"])
    csrf = _login_phone(client, "+919000000001", capsys)

    pdf_bytes = _make_sample_lab_pdf(pages=1)
    up = client.post(
        "/api/v1/reports/upload",
        headers={"X-CSRF-Token": csrf},
        files={"file": ("lab_report.pdf", pdf_bytes, "application/pdf")},
    )
    assert up.status_code == 202
    rep_id = up.json()["id"]

    # Verify stored file on disk is encrypted (no plaintext PDF header)
    enc_files = list((tmp_path / "vault").glob("*.enc"))
    assert len(enc_files) == 1
    assert not enc_files[0].read_bytes().startswith(b"%PDF-")

    st = client.get(f"/api/v1/reports/{rep_id}/status")
    assert st.status_code == 200
    assert st.json()["ocr_status"] == "awaiting_confirmation"
    assert st.json()["ocr_progress_pct"] == 100

    detail = client.get(f"/api/v1/reports/{rep_id}").json()
    assert len(detail["results"]) == 4

    # Confirm extracted values (testing unit conversion 6.5 mmol/L -> 117.12 mg/dL + unrecognized test)
    confirm = client.post(
        f"/api/v1/reports/{rep_id}/confirm",
        headers={"X-CSRF-Token": csrf},
        json={
            "items": [
                {"id": r["id"], "raw_test_name": r["raw_test_name"], "value": r["extracted_value_raw"], "unit": r["unit"]}
                for r in detail["results"]
            ]
        },
    )
    assert confirm.status_code == 200
    cbody = confirm.json()
    assert cbody["ocr_status"] == "confirmed"
    assert len(cbody["suggested_questions"]) == 5

    by_name = {r["raw_test_name"]: r for r in cbody["results"]}
    assert by_name["Hemoglobin"]["interpretation_status"] == "low"
    assert by_name["Fasting Blood Glucose"]["interpretation_status"] == "high"
    assert by_name["Fasting Blood Glucose"]["normalized_unit"] == "mg/dL"
    assert by_name["Serum Creatinine"]["interpretation_status"] == "normal"
    assert by_name["XYZ-Lab-Code-99"]["interpretation_status"] == "not_interpreted"

    # Delete scrubs encrypted blob
    deleted = client.delete(f"/api/v1/reports/{rep_id}", headers={"X-CSRF-Token": csrf})
    assert deleted.status_code == 204
    assert list((tmp_path / "vault").glob("*.enc")) == []


def test_parser_and_reference_range_unit_conversion(test_ctx):
    db = test_ctx["db"]
    _seed_ranges(db)
    parsed = parse_lab_lines("Hemoglobin: 11.2 g/dL\nUnknown Test: 77 IU")
    assert len(parsed) == 2
    assert parsed[0]["numeric_value"] == 11.2

    pat = test_ctx["patient1"]  # 64yo female
    ev = evaluate_against_range(db, raw_test_name="Fasting Blood Glucose", numeric_value=5.0, unit="mmol/L", patient=pat)
    assert ev["normalized_unit"] == "mg/dL"
    assert 89.0 < ev["normalized_value"] < 91.0
    assert ev["interpretation_status"] == "normal"
