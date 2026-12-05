"""Lab report parser, unit converter, versioned reference-range comparator, and non-diagnostic explainer."""
import re
from sqlalchemy.orm import Session
from app.db.models import PatientProfile, ReferenceRange
from app.services.llm_adapter import sanitize_untrusted_text

_LINE_RE = re.compile(
    r"^\s*(?P<name>[A-Za-z][A-Za-z0-9\s()/\-_]{1,60}?)\s*[:\-–]?\s+(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>[A-Za-z/%µu]+(?:/[A-Za-z]+)?)?\s*$"
)


def parse_lab_lines(ocr_text: str, default_confidence: float = 0.85) -> list[dict]:
    safe_text = sanitize_untrusted_text(ocr_text)
    parsed: list[dict] = []
    for raw_line in safe_text.splitlines():
        line = raw_line.strip()
        if not line or len(line) < 4:
            continue
        m = _LINE_RE.match(line)
        if not m:
            continue
        name = " ".join(m.group("name").split())
        val_str = m.group("val")
        unit = m.group("unit") or ""
        try:
            num = float(val_str)
        except ValueError:
            num = None
        parsed.append(
            {
                "raw_test_name": name,
                "extracted_value_raw": val_str,
                "numeric_value": num,
                "unit": unit,
                "ocr_confidence": round(max(0.0, min(1.0, default_confidence)), 3),
            }
        )
    return parsed


def find_matching_range(
    db: Session,
    *,
    raw_test_name: str,
    patient: PatientProfile | None,
) -> ReferenceRange | None:
    needle = raw_test_name.strip().lower()
    active_ranges = (
        db.query(ReferenceRange)
        .filter(ReferenceRange.is_active.is_(True))
        .order_by(ReferenceRange.version.desc())
        .all()
    )
    age = patient.age_years if patient and patient.age_years is not None else 35
    sex = patient.sex if patient and patient.sex in ("male", "female") else "all"

    matches: list[tuple[int, ReferenceRange]] = []
    for rr in active_ranges:
        aliases = [a.lower() for a in (rr.aliases or [])]
        if needle == rr.test_name.lower() or needle == rr.test_code.lower() or any(a in needle or needle in a for a in aliases):
            if rr.age_min_years <= age <= rr.age_max_years:
                if rr.sex_applicable == sex:
                    matches.append((2, rr))
                elif rr.sex_applicable == "all":
                    matches.append((1, rr))

    if not matches:
        return None
    matches.sort(key=lambda item: (item[0], item[1].version), reverse=True)
    return matches[0][1]


def convert_unit(value: float, from_unit: str | None, rr: ReferenceRange) -> tuple[float, str]:
    if not from_unit or from_unit.strip().lower() == rr.canonical_unit.lower():
        return value, rr.canonical_unit
    factor = (rr.unit_conversions or {}).get(from_unit.strip().lower())
    if factor is not None:
        return round(value * float(factor), 4), rr.canonical_unit
    return value, from_unit


def evaluate_against_range(
    db: Session,
    *,
    raw_test_name: str,
    numeric_value: float | None,
    unit: str | None,
    patient: PatientProfile | None,
) -> dict:
    rr = find_matching_range(db, raw_test_name=raw_test_name, patient=patient)
    if not rr or numeric_value is None:
        return {
            "reference_range_id": None,
            "canonical_test_code": None,
            "normalized_value": numeric_value,
            "normalized_unit": unit,
            "interpretation_status": "not_interpreted",
            "plain_language_note": f"{raw_test_name}: not interpreted (no matching reference range). Ask your lab or doctor.",
            "source_citation": None,
        }

    norm_val, norm_unit = convert_unit(numeric_value, unit, rr)
    if norm_unit.lower() != rr.canonical_unit.lower():
        return {
            "reference_range_id": rr.id,
            "canonical_test_code": rr.test_code,
            "normalized_value": norm_val,
            "normalized_unit": norm_unit,
            "interpretation_status": "not_interpreted",
            "plain_language_note": f"{rr.test_name}: unit '{norm_unit}' could not be converted to {rr.canonical_unit}; not interpreted.",
            "source_citation": f"{rr.source_publisher}: {rr.source_title} ({rr.source_url})",
        }

    status = "normal"
    if rr.critical_low is not None and norm_val <= rr.critical_low:
        status = "critical_low"
    elif rr.critical_high is not None and norm_val >= rr.critical_high:
        status = "critical_high"
    elif rr.low_normal is not None and norm_val < rr.low_normal:
        status = "low"
    elif rr.high_normal is not None and norm_val > rr.high_normal:
        status = "high"

    range_str = f"{rr.low_normal} - {rr.high_normal} {rr.canonical_unit}"
    if status == "normal":
        note = f"{rr.test_name} ({norm_val} {norm_unit}) is within the reference range ({range_str}). Source: {rr.source_publisher}."
    elif status in ("critical_low", "critical_high"):
        note = (
            f"{rr.test_name} ({norm_val} {norm_unit}) is outside urgent review bounds compared to {range_str}. "
            f"Please discuss promptly with a doctor (this is not a diagnosis). Source: {rr.source_publisher}."
        )
    else:
        direction = "below" if status == "low" else "above"
        note = (
            f"{rr.test_name} ({norm_val} {norm_unit}) is {direction} the reference range ({range_str}). "
            f"Please discuss with your doctor (this is not a diagnosis). Source: {rr.source_publisher}."
        )

    return {
        "reference_range_id": rr.id,
        "canonical_test_code": rr.test_code,
        "normalized_value": norm_val,
        "normalized_unit": norm_unit,
        "interpretation_status": status,
        "plain_language_note": note,
        "source_citation": f"{rr.source_publisher}: {rr.source_title} ({rr.source_url})",
    }


def build_doctor_questions(evaluated_items: list[dict]) -> list[str]:
    abnormal = [i for i in evaluated_items if i["interpretation_status"] not in ("normal", "not_interpreted")]
    unrecognized = [i for i in evaluated_items if i["interpretation_status"] == "not_interpreted"]

    questions = [
        f"My {abnormal[0]['raw_test_name']} result is {abnormal[0]['interpretation_status']} — what could cause this in my case?"
        if abnormal
        else "Are all of my measured lab values appropriate for my age and health history?",
        "Do I need a repeat or confirmatory test before any treatment decision?",
        "Could any medicines, food, or hydration timing have affected these results?",
        "What food, lifestyle, or follow-up steps should I follow before my next visit?",
        f"What does '{unrecognized[0]['raw_test_name']}' measure, since it was marked not interpreted?"
        if unrecognized
        else "When should I repeat these laboratory tests?",
    ]
    return questions[:5]
