from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles, verify_patient_access
from app.db.models import HealthMeasurement, User
from app.db.session import get_db
from app.schemas.measurements import (
    MeasurementCreateIn,
    MeasurementOut,
    MeasurementSyncIn,
    MeasurementSyncOut,
    MeasurementTrendOut,
)
from app.services.clinical_rules import evaluate_clinical_rules, evaluate_ml_secondary_signal

router = APIRouter(prefix="/patients", tags=["health-tracking"])


def _to_out(m: HealthMeasurement) -> MeasurementOut:
    return MeasurementOut(
        id=m.id,
        patient_id=m.patient_id,
        client_idempotency_key=m.client_idempotency_key,
        measurement_type=m.measurement_type,
        systolic_mmhg=m.systolic_mmhg,
        diastolic_mmhg=m.diastolic_mmhg,
        pulse_bpm=m.pulse_bpm,
        glucose_mg_dl=m.glucose_mg_dl,
        glucose_context=m.glucose_context,
        temperature_c=m.temperature_c,
        weight_kg=m.weight_kg,
        spo2_pct=m.spo2_pct,
        measured_at=m.measured_at,
        rule_flag=m.rule_flag,
        flag_explanation=m.flag_explanation,
        flag_source_citation=m.flag_source_citation,
        ml_anomaly_score=m.ml_anomaly_score,
        ml_is_secondary_anomaly=m.ml_is_secondary_anomaly,
        notes=crypto_service.decrypt_str(m.notes_enc) if m.notes_enc else None,
    )


def _create_or_dedup_measurement(
    db: Session,
    *,
    patient_id: str,
    actor: User,
    item: MeasurementCreateIn,
) -> tuple[HealthMeasurement, bool]:
    if item.client_idempotency_key:
        existing = (
            db.query(HealthMeasurement)
            .filter(HealthMeasurement.client_idempotency_key == item.client_idempotency_key)
            .first()
        )
        if existing:
            if existing.patient_id != patient_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Idempotency key belongs to a different patient record",
                )
            return existing, True

    rule_flag, explanation, citation = evaluate_clinical_rules(
        measurement_type=item.measurement_type,
        systolic_mmhg=item.systolic_mmhg,
        diastolic_mmhg=item.diastolic_mmhg,
        glucose_mg_dl=item.glucose_mg_dl,
        glucose_context=item.glucose_context,
        temperature_c=item.temperature_c,
        weight_kg=item.weight_kg,
        spo2_pct=item.spo2_pct,
    )

    candidate = HealthMeasurement(
        patient_id=patient_id,
        recorded_by_user_id=actor.id,
        client_idempotency_key=item.client_idempotency_key,
        measurement_type=item.measurement_type,
        systolic_mmhg=item.systolic_mmhg,
        diastolic_mmhg=item.diastolic_mmhg,
        pulse_bpm=item.pulse_bpm,
        glucose_mg_dl=item.glucose_mg_dl,
        glucose_context=item.glucose_context,
        temperature_c=item.temperature_c,
        weight_kg=item.weight_kg,
        spo2_pct=item.spo2_pct,
        measured_at=item.measured_at or datetime.now(timezone.utc),
        rule_flag=rule_flag,
        flag_explanation=explanation,
        flag_source_citation=citation,
        notes_enc=crypto_service.encrypt_str(item.notes) if item.notes else None,
    )

    ml_score, ml_anomaly = evaluate_ml_secondary_signal(
        db, patient_id=patient_id, candidate=candidate
    )
    candidate.ml_anomaly_score = ml_score
    candidate.ml_is_secondary_anomaly = ml_anomaly

    db.add(candidate)
    db.flush()
    return candidate, False


def _avg(values: list[float | int | None]) -> float | None:
    clean = [float(v) for v in values if v is not None]
    if not clean:
        return None
    return round(sum(clean) / len(clean), 1)


@router.get("/{patient_id}/measurements", response_model=MeasurementTrendOut)
def list_measurements(
    patient_id: str,
    request: Request,
    days: int = Query(default=30, ge=1, le=365),
    measurement_type: str | None = Query(default=None),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, "read_measurements", request=request)
    since = datetime.now(timezone.utc) - timedelta(days=days)

    q = db.query(HealthMeasurement).filter(
        HealthMeasurement.patient_id == patient_id,
        HealthMeasurement.is_deleted.is_(False),
        HealthMeasurement.measured_at >= since,
    )
    if measurement_type:
        q = q.filter(HealthMeasurement.measurement_type == measurement_type)

    rows = q.order_by(HealthMeasurement.measured_at.desc()).all()

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="read_measurements",
        resource_type="health_measurement",
        patient_id=patient_id,
        reason=f"Listed {days}-day measurements",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )

    return MeasurementTrendOut(
        patient_id=patient_id,
        window_days=days,
        total_count=len(rows),
        urgent_count=sum(1 for r in rows if r.rule_flag == "urgent_review"),
        caution_count=sum(1 for r in rows if r.rule_flag == "caution"),
        normal_count=sum(1 for r in rows if r.rule_flag == "normal"),
        avg_systolic=_avg([r.systolic_mmhg for r in rows]),
        avg_diastolic=_avg([r.diastolic_mmhg for r in rows]),
        avg_glucose_mg_dl=_avg([r.glucose_mg_dl for r in rows]),
        avg_temperature_c=_avg([r.temperature_c for r in rows]),
        avg_weight_kg=_avg([r.weight_kg for r in rows]),
        avg_spo2_pct=_avg([r.spo2_pct for r in rows]),
        items=[_to_out(r) for r in rows],
    )


@router.post("/{patient_id}/measurements", response_model=MeasurementOut, status_code=201)
def create_measurement(
    patient_id: str,
    payload: MeasurementCreateIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, "write_measurements", request=request)
    row, deduped = _create_or_dedup_measurement(db, patient_id=patient_id, actor=actor, item=payload)
    db.commit()
    db.refresh(row)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="write_measurement_dedup" if deduped else "write_measurement",
        resource_type="health_measurement",
        resource_id=row.id,
        patient_id=patient_id,
        reason=f"Logged {row.measurement_type} ({row.rule_flag})",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_out(row)


@router.post("/{patient_id}/measurements/sync", response_model=MeasurementSyncOut)
def sync_offline_measurements(
    patient_id: str,
    payload: MeasurementSyncIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, "sync_measurements", request=request)
    out_rows: list[HealthMeasurement] = []
    synced = 0
    deduped = 0

    for item in payload.items:
        row, was_dup = _create_or_dedup_measurement(
            db, patient_id=patient_id, actor=actor, item=item
        )
        out_rows.append(row)
        if was_dup:
            deduped += 1
        else:
            synced += 1

    db.commit()
    for r in out_rows:
        db.refresh(r)

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="sync_measurements",
        resource_type="health_measurement",
        patient_id=patient_id,
        reason=f"Synced {synced} measurements ({deduped} idempotent duplicates skipped)",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return MeasurementSyncOut(
        synced_count=synced,
        deduplicated_count=deduped,
        items=[_to_out(r) for r in out_rows],
    )


@router.delete("/{patient_id}/measurements/{measurement_id}")
def delete_measurement(
    patient_id: str,
    measurement_id: str,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, "delete_measurement", request=request)
    row = (
        db.query(HealthMeasurement)
        .filter(
            HealthMeasurement.id == measurement_id,
            HealthMeasurement.patient_id == patient_id,
            HealthMeasurement.is_deleted.is_(False),
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Measurement not found")

    row.is_deleted = True
    row.deleted_at = datetime.now(timezone.utc)
    db.commit()

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="delete_measurement",
        resource_type="health_measurement",
        resource_id=row.id,
        patient_id=patient_id,
        reason="Soft-deleted measurement",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return {"status": "deleted", "id": measurement_id}
