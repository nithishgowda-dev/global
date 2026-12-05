import json
from functools import lru_cache
from pathlib import Path
import pandas as pd
from sklearn.ensemble import IsolationForest
from sqlalchemy.orm import Session
from app.db.models import HealthMeasurement

RULES_PATH = Path(__file__).resolve().parent.parent / "config" / "clinical_rules.json"


@lru_cache(maxsize=1)
def load_clinical_rules() -> dict:
    with RULES_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def evaluate_clinical_rules(
    *,
    measurement_type: str,
    systolic_mmhg: int | None = None,
    diastolic_mmhg: int | None = None,
    glucose_mg_dl: float | None = None,
    glucose_context: str | None = None,
    temperature_c: float | None = None,
    weight_kg: float | None = None,
    spo2_pct: int | None = None,
) -> tuple[str, str, str]:
    """
    Evaluate validated primary clinical rules from config/clinical_rules.json.
    Returns (rule_flag, flag_explanation, flag_source_citation).
    Never emits diagnoses; always instructs to discuss with a doctor.
    """
    cfg = load_clinical_rules()
    sources = cfg["guidelines"]

    if measurement_type == "blood_pressure":
        bp = cfg["blood_pressure"]
        source = sources["bp"]
        if systolic_mmhg is None or diastolic_mmhg is None:
            return ("caution", "Incomplete BP reading — discuss with a doctor or health worker.", source)

        if systolic_mmhg >= bp["urgent_high_systolic"]:
            return (
                "urgent_review",
                f"Systolic {systolic_mmhg} is above the {bp['urgent_high_systolic']} urgent-review threshold per {source} — discuss with a doctor immediately.",
                source,
            )
        if diastolic_mmhg >= bp["urgent_high_diastolic"]:
            return (
                "urgent_review",
                f"Diastolic {diastolic_mmhg} is above the {bp['urgent_high_diastolic']} urgent-review threshold per {source} — discuss with a doctor immediately.",
                source,
            )
        if systolic_mmhg >= bp["caution_high_systolic"] or diastolic_mmhg >= bp["caution_high_diastolic"]:
            return (
                "caution",
                f"Reading {systolic_mmhg}/{diastolic_mmhg} mmHg is above the {bp['caution_high_systolic']}/{bp['caution_high_diastolic']} threshold per {source} — discuss with a doctor.",
                source,
            )
        if systolic_mmhg < bp["caution_low_systolic"] or diastolic_mmhg < bp["caution_low_diastolic"]:
            return (
                "caution",
                f"Reading {systolic_mmhg}/{diastolic_mmhg} mmHg is below {bp['caution_low_systolic']}/{bp['caution_low_diastolic']} mmHg per {source} — discuss with a doctor.",
                source,
            )
        return (
            "normal",
            f"Reading {systolic_mmhg}/{diastolic_mmhg} mmHg is within routine reference targets per {source}. Continue regular check-ups and discuss with a doctor at your next visit.",
            source,
        )

    if measurement_type == "blood_sugar":
        sugar = cfg["blood_sugar"]
        source = sources["sugar"]
        ctx = glucose_context or "random"
        if glucose_mg_dl is None:
            return ("caution", "Missing glucose measurement — discuss with a doctor.", source)
        if glucose_mg_dl < sugar["urgent_low_mg_dl"]:
            return (
                "urgent_review",
                f"Blood sugar {glucose_mg_dl:.0f} mg/dL ({ctx}) is below the {sugar['urgent_low_mg_dl']:.0f} mg/dL urgent low threshold per {source} — discuss with a doctor immediately.",
                source,
            )
        if glucose_mg_dl >= sugar["urgent_high_mg_dl"]:
            return (
                "urgent_review",
                f"Blood sugar {glucose_mg_dl:.0f} mg/dL ({ctx}) is above the {sugar['urgent_high_mg_dl']:.0f} mg/dL urgent high threshold per {source} — discuss with a doctor immediately.",
                source,
            )
        if glucose_mg_dl < sugar["caution_low_mg_dl"]:
            return (
                "caution",
                f"Blood sugar {glucose_mg_dl:.0f} mg/dL ({ctx}) is below {sugar['caution_low_mg_dl']:.0f} mg/dL per {source} — discuss with a doctor.",
                source,
            )
        high_key = f"{ctx}_caution_high_mg_dl"
        threshold = sugar.get(high_key, sugar["random_caution_high_mg_dl"])
        if glucose_mg_dl >= threshold:
            return (
                "caution",
                f"{ctx.replace('_', ' ').title()} sugar {glucose_mg_dl:.0f} mg/dL is at or above the {threshold:.0f} mg/dL threshold per {source} — discuss with a doctor.",
                source,
            )
        return (
            "normal",
            f"{ctx.replace('_', ' ').title()} sugar {glucose_mg_dl:.0f} mg/dL is within routine limits per {source} — discuss with a doctor during routine follow-up.",
            source,
        )

    if measurement_type == "temperature":
        temp = cfg["temperature"]
        source = sources["temperature"]
        if temperature_c is None:
            return ("caution", "Missing temperature value — discuss with a doctor.", source)
        if temperature_c >= temp["urgent_high_c"] or temperature_c < temp["urgent_low_c"]:
            return (
                "urgent_review",
                f"Temperature {temperature_c:.1f}°C is outside safe urgent bounds ({temp['urgent_low_c']}–{temp['urgent_high_c']}°C) per {source} — discuss with a doctor immediately.",
                source,
            )
        if temperature_c >= temp["caution_high_c"]:
            return (
                "caution",
                f"Temperature {temperature_c:.1f}°C is above {temp['caution_high_c']}°C fever threshold per {source} — discuss with a doctor.",
                source,
            )
        return (
            "normal",
            f"Temperature {temperature_c:.1f}°C is within typical range per {source} — discuss with a doctor if symptoms persist.",
            source,
        )

    if measurement_type == "spo2":
        spo2 = cfg["spo2"]
        source = sources["spo2"]
        if spo2_pct is None:
            return ("caution", "Missing SpO2 value — discuss with a doctor.", source)
        if spo2_pct <= spo2["urgent_low_pct"]:
            return (
                "urgent_review",
                f"SpO2 {spo2_pct}% is at or below the {spo2['urgent_low_pct']}% urgent oxygen threshold per {source} — discuss with a doctor immediately.",
                source,
            )
        if spo2_pct <= spo2["caution_low_pct"]:
            return (
                "caution",
                f"SpO2 {spo2_pct}% is at or below {spo2['caution_low_pct']}% caution threshold per {source} — discuss with a doctor.",
                source,
            )
        return (
            "normal",
            f"SpO2 {spo2_pct}% is within expected range per {source} — discuss with a doctor if breathing feels difficult.",
            source,
        )

    if measurement_type == "weight":
        source = sources["weight"]
        return (
            "normal",
            f"Weight {weight_kg:.1f} kg recorded per {source} — discuss trend changes with a doctor."
            if weight_kg is not None
            else "Weight logged — discuss with a doctor.",
            source,
        )

    return ("normal", "Measurement recorded — discuss with a doctor.", sources["bp"])


def _feature_vector(m: HealthMeasurement) -> list[float] | None:
    if m.measurement_type == "blood_pressure" and m.systolic_mmhg is not None and m.diastolic_mmhg is not None:
        return [float(m.systolic_mmhg), float(m.diastolic_mmhg), float(m.pulse_bpm or 75)]
    if m.measurement_type == "blood_sugar" and m.glucose_mg_dl is not None:
        return [float(m.glucose_mg_dl)]
    if m.measurement_type == "temperature" and m.temperature_c is not None:
        return [float(m.temperature_c)]
    if m.measurement_type == "weight" and m.weight_kg is not None:
        return [float(m.weight_kg)]
    if m.measurement_type == "spo2" and m.spo2_pct is not None:
        return [float(m.spo2_pct)]
    return None


def evaluate_ml_secondary_signal(
    db: Session,
    *,
    patient_id: str,
    candidate: HealthMeasurement,
) -> tuple[float | None, bool]:
    """
    Secondary statistical outlier signal using pandas + scikit-learn IsolationForest.
    Requires >= 5 historical rows of the same type; NEVER overrides clinical rules.
    """
    vec = _feature_vector(candidate)
    if vec is None:
        return (None, False)

    history = (
        db.query(HealthMeasurement)
        .filter(
            HealthMeasurement.patient_id == patient_id,
            HealthMeasurement.measurement_type == candidate.measurement_type,
            HealthMeasurement.is_deleted.is_(False),
        )
        .order_by(HealthMeasurement.measured_at.desc())
        .limit(90)
        .all()
    )
    rows = [fv for h in history if (fv := _feature_vector(h)) is not None]
    if len(rows) < 5:
        return (None, False)

    df = pd.DataFrame(rows)
    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(df)

    cand_df = pd.DataFrame([vec])
    score = float(model.decision_function(cand_df)[0])
    is_anomaly = int(model.predict(cand_df)[0]) == -1
    return (round(score, 4), is_anomaly)
