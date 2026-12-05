import csv
import io
import pandas as pd
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.rbac import require_roles
from app.db.models import AuditLog, HealthcareFacility, HealthMeasurement, PatientProfile, User
from app.db.session import get_db
from app.schemas.measurements import (
    AnalyticsGroupOut,
    AnalyticsOverviewOut,
    FacilityDistributionOut,
    FeatureUsageOut,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])

K_ANONYMITY_MIN = 10


def _build_k_anonymized_groups(db: Session) -> tuple[int, list[AnalyticsGroupOut]]:
    patients = (
        db.query(PatientProfile.id, PatientProfile.district)
        .filter(PatientProfile.is_deleted.is_(False))
        .all()
    )
    if not patients:
        return 0, []

    pat_df = pd.DataFrame(
        [{"patient_id": p.id, "group": (p.district or "Unspecified").strip() or "Unspecified"} for p in patients]
    )
    measurements = (
        db.query(
            HealthMeasurement.patient_id,
            HealthMeasurement.measurement_type,
            HealthMeasurement.rule_flag,
        )
        .filter(HealthMeasurement.is_deleted.is_(False))
        .all()
    )

    if measurements:
        meas_df = pd.DataFrame(
            [
                {
                    "patient_id": m.patient_id,
                    "measurement_type": m.measurement_type,
                    "rule_flag": m.rule_flag,
                }
                for m in measurements
            ]
        )
    else:
        meas_df = pd.DataFrame(columns=["patient_id", "measurement_type", "rule_flag"])

    groups_out: list[AnalyticsGroupOut] = []
    for group_name, grp_pats in pat_df.groupby("group", sort=True):
        n_patients = int(grp_pats["patient_id"].nunique())
        if n_patients < K_ANONYMITY_MIN:
            # Strict k-anonymity suppression: hide exact small counts & metrics
            groups_out.append(
                AnalyticsGroupOut(
                    group=str(group_name),
                    patient_count=None,
                    suppressed=True,
                    suppression_reason=f"Suppressed under k-anonymity policy (group size < {K_ANONYMITY_MIN})",
                    elevated_bp_pct=None,
                    elevated_sugar_pct=None,
                    total_measurements=None,
                )
            )
            continue

        pat_ids = set(grp_pats["patient_id"].tolist())
        grp_meas = meas_df[meas_df["patient_id"].isin(pat_ids)]

        bp_elevated_patients = grp_meas[
            (grp_meas["measurement_type"] == "blood_pressure")
            & (grp_meas["rule_flag"].isin(["caution", "urgent_review"]))
        ]["patient_id"].nunique()

        sugar_elevated_patients = grp_meas[
            (grp_meas["measurement_type"] == "blood_sugar")
            & (grp_meas["rule_flag"].isin(["caution", "urgent_review"]))
        ]["patient_id"].nunique()

        groups_out.append(
            AnalyticsGroupOut(
                group=str(group_name),
                patient_count=n_patients,
                suppressed=False,
                suppression_reason=None,
                elevated_bp_pct=round((bp_elevated_patients / n_patients) * 100.0, 1),
                elevated_sugar_pct=round((sugar_elevated_patients / n_patients) * 100.0, 1),
                total_measurements=int(len(grp_meas)),
            )
        )

    return int(len(pat_df)), groups_out


@router.get("/overview", response_model=AnalyticsOverviewOut)
def analytics_overview(
    request: Request,
    actor: User = Depends(require_roles("admin", "doctor")),
    db: Session = Depends(get_db),
):
    total_patients, groups = _build_k_anonymized_groups(db)

    fac_rows = db.query(HealthcareFacility.facility_type, HealthcareFacility.verified).all()
    fac_map: dict[str, dict[str, int]] = {}
    for ftype, verified in fac_rows:
        bucket = fac_map.setdefault(ftype, {"count": 0, "verified_count": 0})
        bucket["count"] += 1
        if verified:
            bucket["verified_count"] += 1
    facility_distribution = [
        FacilityDistributionOut(
            facility_type=k,
            count=v["count"],
            verified_count=v["verified_count"],
        )
        for k, v in sorted(fac_map.items())
    ]

    usage_rows = (
        db.query(AuditLog.action, func.count(AuditLog.id).label("cnt"))
        .group_by(AuditLog.action)
        .order_by(func.count(AuditLog.id).desc())
        .limit(10)
        .all()
    )
    feature_usage = [FeatureUsageOut(action=a, count=int(c)) for a, c in usage_rows]

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="view_k_anonymized_analytics",
        resource_type="analytics",
        reason=f"Viewed k-anonymized overview (k>={K_ANONYMITY_MIN}, no PHI)",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )

    return AnalyticsOverviewOut(
        k_anonymity_threshold=K_ANONYMITY_MIN,
        total_patients=total_patients,
        groups=groups,
        facility_distribution=facility_distribution,
        feature_usage=feature_usage,
    )


@router.get("/export.csv")
def export_k_anonymized_csv(
    request: Request,
    actor: User = Depends(require_roles("admin", "doctor")),
    db: Session = Depends(get_db),
):
    _, groups = _build_k_anonymized_groups(db)

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["group", "patient_count", "elevated_bp_pct", "elevated_sugar_pct", "total_measurements"])
    for g in groups:
        if g.suppressed:
            continue
        writer.writerow(
            [
                g.group,
                g.patient_count,
                g.elevated_bp_pct,
                g.elevated_sugar_pct,
                g.total_measurements,
            ]
        )

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="export_k_anonymized_csv",
        resource_type="analytics",
        reason="Exported anonymized aggregate CSV (no PHI)",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="gramhealth-k-anonymized-analytics.csv"'},
    )
