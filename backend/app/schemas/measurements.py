from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class MeasurementCreateIn(BaseModel):
    measurement_type: Literal["blood_pressure", "blood_sugar", "temperature", "weight", "spo2"]
    client_idempotency_key: str | None = Field(default=None, min_length=8, max_length=36)
    systolic_mmhg: int | None = Field(default=None, ge=40, le=300)
    diastolic_mmhg: int | None = Field(default=None, ge=20, le=200)
    pulse_bpm: int | None = Field(default=None, ge=25, le=250)
    glucose_mg_dl: float | None = Field(default=None, ge=15.0, le=1000.0)
    glucose_context: Literal["fasting", "post_meal", "random"] | None = None
    temperature_c: float | None = Field(default=None, ge=30.0, le=45.0)
    weight_kg: float | None = Field(default=None, ge=1.0, le=350.0)
    spo2_pct: int | None = Field(default=None, ge=50, le=100)
    measured_at: datetime | None = None
    notes: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_required_fields_for_type(self) -> "MeasurementCreateIn":
        if self.measurement_type == "blood_pressure":
            if self.systolic_mmhg is None or self.diastolic_mmhg is None:
                raise ValueError("systolic_mmhg and diastolic_mmhg are required for blood_pressure")
            if self.diastolic_mmhg >= self.systolic_mmhg:
                raise ValueError("diastolic_mmhg must be less than systolic_mmhg")
        elif self.measurement_type == "blood_sugar":
            if self.glucose_mg_dl is None:
                raise ValueError("glucose_mg_dl is required for blood_sugar")
        elif self.measurement_type == "temperature":
            if self.temperature_c is None:
                raise ValueError("temperature_c is required for temperature")
        elif self.measurement_type == "weight":
            if self.weight_kg is None:
                raise ValueError("weight_kg is required for weight")
        elif self.measurement_type == "spo2":
            if self.spo2_pct is None:
                raise ValueError("spo2_pct is required for spo2")
        return self


class MeasurementSyncIn(BaseModel):
    items: list[MeasurementCreateIn] = Field(min_length=1, max_length=50)


class MeasurementOut(BaseModel):
    id: str
    patient_id: str
    client_idempotency_key: str | None
    measurement_type: str
    systolic_mmhg: int | None
    diastolic_mmhg: int | None
    pulse_bpm: int | None
    glucose_mg_dl: float | None
    glucose_context: str | None
    temperature_c: float | None
    weight_kg: float | None
    spo2_pct: int | None
    measured_at: datetime
    rule_flag: str
    flag_explanation: str | None
    flag_source_citation: str | None
    ml_anomaly_score: float | None
    ml_is_secondary_anomaly: bool
    ml_note: str = "Secondary statistical signal only; primary guidance comes from cited clinical rules."
    notes: str | None = None


class MeasurementSyncOut(BaseModel):
    synced_count: int
    deduplicated_count: int
    items: list[MeasurementOut]


class MeasurementTrendOut(BaseModel):
    patient_id: str
    window_days: int
    total_count: int
    urgent_count: int
    caution_count: int
    normal_count: int
    avg_systolic: float | None
    avg_diastolic: float | None
    avg_glucose_mg_dl: float | None
    avg_temperature_c: float | None
    avg_weight_kg: float | None
    avg_spo2_pct: float | None
    items: list[MeasurementOut]


class AnalyticsGroupOut(BaseModel):
    group: str
    patient_count: int | None
    suppressed: bool
    suppression_reason: str | None = None
    elevated_bp_pct: float | None = None
    elevated_sugar_pct: float | None = None
    total_measurements: int | None = None


class FacilityDistributionOut(BaseModel):
    facility_type: str
    count: int
    verified_count: int


class FeatureUsageOut(BaseModel):
    action: str
    count: int


class AnalyticsOverviewOut(BaseModel):
    k_anonymity_threshold: int = 10
    total_patients: int
    groups: list[AnalyticsGroupOut]
    facility_distribution: list[FacilityDistributionOut]
    feature_usage: list[FeatureUsageOut]
