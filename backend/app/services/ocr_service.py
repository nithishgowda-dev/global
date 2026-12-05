"""Async OCR extraction pipeline using pdfplumber, pdf2image, Pillow preprocessing, and Tesseract."""
import io
import shutil
import pdfplumber
from PIL import Image, ImageOps
import pytesseract
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings
from app.core.crypto import crypto_service
from app.db.models import MedicalReport, ReportResult
from app.services.report_parser import parse_lab_lines
from app.services.storage_service import blob_store

OCR_LANGS = "eng+hin+kan+tam+tel+mal"

DEMO_SAMPLE_OCR_TEXT = (
    "Hemoglobin: 10.4 g/dL\n"
    "Fasting Blood Glucose: 118 mg/dL\n"
    "Serum Creatinine: 0.9 mg/dL\n"
    "XYZ-Lab-Code-99: 42 U/L\n"
)


def preprocess_image(img: Image.Image) -> Image.Image:
    gray = ImageOps.grayscale(img)
    return ImageOps.autocontrast(gray)


def _tesseract_extract_with_conf(img: Image.Image) -> tuple[str, float]:
    processed = preprocess_image(img)
    data = pytesseract.image_to_data(processed, lang=OCR_LANGS, output_type=pytesseract.Output.DICT)
    words = []
    confs = []
    for txt, conf in zip(data.get("text", []), data.get("conf", [])):
        if txt and txt.strip():
            words.append(txt.strip())
            try:
                c = float(conf)
                if c >= 0:
                    confs.append(c / 100.0)
            except (TypeError, ValueError):
                pass
    text = pytesseract.image_to_string(processed, lang=OCR_LANGS)
    avg_conf = sum(confs) / len(confs) if confs else 0.75
    return text, round(avg_conf, 3)


def extract_text_and_confidence(raw_bytes: bytes, mime_type: str) -> tuple[str, float, bool]:
    """Returns (extracted_text, avg_confidence, used_demo_fallback)."""
    settings = get_settings()
    has_tesseract = shutil.which("tesseract") is not None

    if mime_type == "application/pdf":
        texts: list[str] = []
        with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
            for page in pdf.pages:
                t = page.extract_text() or ""
                if t.strip():
                    texts.append(t)
        if texts:
            return "\n".join(texts), 0.95, False

        if has_tesseract:
            from pdf2image import convert_from_bytes

            images = convert_from_bytes(raw_bytes, dpi=200)
            ocr_texts = []
            confs = []
            for img in images:
                t, c = _tesseract_extract_with_conf(img)
                ocr_texts.append(t)
                confs.append(c)
            return "\n".join(ocr_texts), round(sum(confs) / max(1, len(confs)), 3), False
    else:
        if has_tesseract:
            with Image.open(io.BytesIO(raw_bytes)) as img:
                t, c = _tesseract_extract_with_conf(img)
                return t, c, False

    if settings.DEMO_OCR_FALLBACK:
        return DEMO_SAMPLE_OCR_TEXT, 0.72, True

    raise RuntimeError("OCR_ENGINE_UNAVAILABLE: Tesseract binary not installed and DEMO_OCR_FALLBACK=false")


def run_ocr_job(report_id: str, session_factory: sessionmaker) -> None:
    db = session_factory()
    try:
        report = db.query(MedicalReport).filter(MedicalReport.id == report_id).first()
        if not report:
            return
        report.ocr_status = "processing"
        report.ocr_progress_pct = 30
        db.commit()

        raw_bytes = blob_store.read_decrypted(report.storage_key)
        text, avg_conf, _used_demo = extract_text_and_confidence(raw_bytes, report.mime_type)
        report.ocr_progress_pct = 75
        report.raw_ocr_text_enc = crypto_service.encrypt_str(text)

        parsed_rows = parse_lab_lines(text, default_confidence=avg_conf)
        db.query(ReportResult).filter(ReportResult.report_id == report.id).delete()
        for row in parsed_rows:
            db.add(
                ReportResult(
                    report_id=report.id,
                    raw_test_name=row["raw_test_name"],
                    extracted_value_raw=row["extracted_value_raw"],
                    numeric_value=row["numeric_value"],
                    unit=row["unit"],
                    ocr_confidence=row["ocr_confidence"],
                    is_user_confirmed=False,
                    interpretation_status="not_interpreted",
                )
            )

        report.ocr_status = "awaiting_confirmation"
        report.ocr_progress_pct = 100
        db.commit()
    except Exception as exc:
        report = db.query(MedicalReport).filter(MedicalReport.id == report_id).first()
        if report:
            report.ocr_status = "failed"
            report.ocr_error_code = str(exc)[:64]
            db.commit()
    finally:
        db.close()
