from datetime import date, datetime
from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator
from app.db.base import Base, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class EmbeddingVector(TypeDecorator):
    """Uses pgvector VECTOR(dim) on PostgreSQL and JSON array fallback on SQLite."""

    impl = JSON
    cache_ok = True

    def __init__(self, dim: int = 384) -> None:
        super().__init__()
        self.dim = dim

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(Vector(self.dim))
        return dialect.type_descriptor(JSON())


class HealthcareFacility(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "healthcare_facilities"
    __table_args__ = (
        CheckConstraint("latitude >= -90 AND latitude <= 90", name="ck_facility_lat"),
        CheckConstraint("longitude >= -180 AND longitude <= 180", name="ck_facility_lng"),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    facility_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    pincode: Mapped[str | None] = mapped_column(String(10), nullable=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    emergency_capable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    open_24x7: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    services: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source: Mapped[str] = mapped_column(String(120), nullable=False)
    external_osm_id: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)


class User(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    role: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    phone_hash: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True, index=True)
    phone_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True, index=True)
    password_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    totp_secret_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    totp_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(10), default="en-IN", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    shared_device_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class HealthWorkerProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "health_worker_profiles"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), unique=True, nullable=False, index=True)
    worker_type: Mapped[str] = mapped_column(String(16), default="ASHA", nullable=False)
    employee_code: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    assigned_district: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    assigned_block: Mapped[str | None] = mapped_column(String(100), nullable=True)
    facility_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("healthcare_facilities.id"), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class DoctorProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "doctor_profiles"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), unique=True, nullable=False, index=True)
    registration_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    medical_council: Mapped[str] = mapped_column(String(120), nullable=False)
    specialization: Mapped[str] = mapped_column(String(120), nullable=False)
    languages_spoken: Mapped[list] = mapped_column(JSON, default=lambda: ["en-IN"], nullable=False)
    facility_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("healthcare_facilities.id"), nullable=True, index=True
    )
    is_verified_doctor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    teleconsult_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class PatientProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "patient_profiles"
    __table_args__ = (
        CheckConstraint("age_years IS NULL OR (age_years >= 0 AND age_years <= 125)", name="ck_patient_age"),
        CheckConstraint("retention_days >= 30", name="ck_patient_retention"),
    )

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), unique=True, nullable=False, index=True)
    assigned_health_worker_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("health_worker_profiles.id"), nullable=True, index=True
    )
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    age_years: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    sex: Mapped[str] = mapped_column(String(24), default="prefer_not_to_say", nullable=False)
    blood_group: Mapped[str | None] = mapped_column(String(10), nullable=True)
    district: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    village_or_town: Mapped[str | None] = mapped_column(String(120), nullable=True)
    pincode: Mapped[str | None] = mapped_column(String(10), nullable=True)
    is_minor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    guardian_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    nominee_name_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    nominee_contact_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    chronic_conditions_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    low_data_mode_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, default=1825, nullable=False)


class ConsentRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "consent_records"

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    granted_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    recipient_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    purpose: Mapped[str] = mapped_column(String(64), nullable=False)
    scope: Mapped[list] = mapped_column(JSON, default=lambda: ["read_records"], nullable=False)
    notice_version: Mapped[str] = mapped_column(String(32), default="2026.1", nullable=False)
    notice_language: Mapped[str] = mapped_column(String(10), default="en-IN", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="granted", nullable=False, index=True)
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revocation_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)


class CaregiverLink(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "caregiver_links"

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    caregiver_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    relationship: Mapped[str] = mapped_column(String(60), nullable=False)
    consent_id: Mapped[str] = mapped_column(String(36), ForeignKey("consent_records.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class HealthRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "health_records"

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    created_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    record_type: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    summary_enc: Mapped[str] = mapped_column(Text, nullable=False)
    clinical_notes_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    source_facility: Mapped[str | None] = mapped_column(String(200), nullable=True)


class Allergy(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "allergies"

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    recorded_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    allergen_enc: Mapped[str] = mapped_column(Text, nullable=False)
    reaction_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    severity: Mapped[str] = mapped_column(String(24), default="moderate", nullable=False)
    verified_by_doctor: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Appointment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "appointments"

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    doctor_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("doctor_profiles.id"), nullable=True, index=True)
    facility_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("healthcare_facilities.id"), nullable=True)
    requested_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    client_idempotency_key: Mapped[str | None] = mapped_column(String(36), unique=True, nullable=True, index=True)
    preferred_slot_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    confirmed_slot_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    mode: Mapped[str] = mapped_column(String(24), default="teleconsult", nullable=False)
    reason_enc: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="requested", nullable=False, index=True)
    doctor_response_note_enc: Mapped[str | None] = mapped_column(Text, nullable=True)


class Consultation(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "consultations"

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    doctor_id: Mapped[str] = mapped_column(String(36), ForeignKey("doctor_profiles.id"), nullable=False, index=True)
    appointment_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("appointments.id"), nullable=True)
    consultation_mode: Mapped[str] = mapped_column(String(24), default="teleconsult", nullable=False)
    chief_complaint_enc: Mapped[str] = mapped_column(Text, nullable=False)
    clinical_notes_enc: Mapped[str] = mapped_column(Text, nullable=False)
    assessment_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    follow_up_instructions_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    consulted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Prescription(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "prescriptions"
    __table_args__ = (
        CheckConstraint("duration_days >= 1 AND duration_days <= 365", name="ck_rx_duration"),
        CheckConstraint("end_date >= start_date", name="ck_rx_dates"),
    )

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    doctor_id: Mapped[str] = mapped_column(String(36), ForeignKey("doctor_profiles.id"), nullable=False, index=True)
    consultation_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("consultations.id"), nullable=True)
    medication_name_enc: Mapped[str] = mapped_column(Text, nullable=False)
    dosage_enc: Mapped[str] = mapped_column(Text, nullable=False)
    frequency_code: Mapped[str] = mapped_column(String(40), nullable=False)
    schedule_times: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    duration_days: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    instructions_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class ReferenceRange(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "reference_ranges"
    __table_args__ = (
        UniqueConstraint("test_code", "version", "sex_applicable", "age_min_years", "age_max_years", name="uq_ref_range_ver"),
        CheckConstraint("version >= 1", name="ck_ref_version"),
        CheckConstraint("age_min_years >= 0", name="ck_ref_age_min"),
        CheckConstraint("age_max_years <= 125", name="ck_ref_age_max"),
    )

    test_code: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    test_name: Mapped[str] = mapped_column(String(160), nullable=False)
    aliases: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sex_applicable: Mapped[str] = mapped_column(String(16), default="all", nullable=False)
    age_min_years: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    age_max_years: Mapped[int] = mapped_column(SmallInteger, default=125, nullable=False)
    canonical_unit: Mapped[str] = mapped_column(String(40), nullable=False)
    unit_conversions: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    low_normal: Mapped[float | None] = mapped_column(Float, nullable=True)
    high_normal: Mapped[float | None] = mapped_column(Float, nullable=True)
    critical_low: Mapped[float | None] = mapped_column(Float, nullable=True)
    critical_high: Mapped[float | None] = mapped_column(Float, nullable=True)
    source_title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_publisher: Mapped[str] = mapped_column(String(160), nullable=False)
    source_url: Mapped[str] = mapped_column(String(512), nullable=False)
    last_reviewed_at: Mapped[date] = mapped_column(Date, nullable=False)


class MedicalReport(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "medical_reports"
    __table_args__ = (
        CheckConstraint("file_size_bytes > 0 AND file_size_bytes <= 10485760", name="ck_report_size"),
        CheckConstraint("page_count >= 1 AND page_count <= 20", name="ck_report_pages"),
        CheckConstraint("ocr_progress_pct >= 0 AND ocr_progress_pct <= 100", name="ck_report_progress"),
    )

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    uploaded_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    original_filename_sanitized: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(64), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    page_count: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    file_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    ocr_status: Mapped[str] = mapped_column(String(32), default="queued", nullable=False, index=True)
    ocr_progress_pct: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    ocr_error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    raw_ocr_text_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    explanation_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    suggested_questions_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    report_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    lab_name: Mapped[str | None] = mapped_column(String(200), nullable=True)


class ReportResult(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "report_results"
    __table_args__ = (
        CheckConstraint("ocr_confidence >= 0.0 AND ocr_confidence <= 1.0", name="ck_result_conf"),
    )

    report_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("medical_reports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reference_range_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("reference_ranges.id"), nullable=True
    )
    raw_test_name: Mapped[str] = mapped_column(String(160), nullable=False)
    canonical_test_code: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    extracted_value_raw: Mapped[str] = mapped_column(String(64), nullable=False)
    numeric_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit: Mapped[str | None] = mapped_column(String(40), nullable=True)
    normalized_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    normalized_unit: Mapped[str | None] = mapped_column(String(40), nullable=True)
    ocr_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_user_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    interpretation_status: Mapped[str] = mapped_column(String(32), default="not_interpreted", nullable=False)
    plain_language_note_enc: Mapped[str | None] = mapped_column(Text, nullable=True)


class HealthMeasurement(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "health_measurements"
    __table_args__ = (
        CheckConstraint("systolic_mmhg IS NULL OR (systolic_mmhg BETWEEN 40 AND 300)", name="ck_sys_range"),
        CheckConstraint("diastolic_mmhg IS NULL OR (diastolic_mmhg BETWEEN 20 AND 200)", name="ck_dia_range"),
        CheckConstraint("pulse_bpm IS NULL OR (pulse_bpm BETWEEN 25 AND 250)", name="ck_pulse_range"),
        CheckConstraint("glucose_mg_dl IS NULL OR (glucose_mg_dl BETWEEN 15 AND 1000)", name="ck_glucose_range"),
        CheckConstraint("temperature_c IS NULL OR (temperature_c BETWEEN 30.0 AND 45.0)", name="ck_temp_range"),
        CheckConstraint("weight_kg IS NULL OR (weight_kg BETWEEN 1.0 AND 350.0)", name="ck_weight_range"),
        CheckConstraint("spo2_pct IS NULL OR (spo2_pct BETWEEN 50 AND 100)", name="ck_spo2_range"),
    )

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    recorded_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    client_idempotency_key: Mapped[str | None] = mapped_column(String(36), unique=True, nullable=True, index=True)
    measurement_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    systolic_mmhg: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    diastolic_mmhg: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    pulse_bpm: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    glucose_mg_dl: Mapped[float | None] = mapped_column(Float, nullable=True)
    glucose_context: Mapped[str | None] = mapped_column(String(24), nullable=True)
    temperature_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    spo2_pct: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    rule_flag: Mapped[str] = mapped_column(String(24), default="normal", nullable=False)
    flag_explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    flag_source_citation: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ml_anomaly_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ml_is_secondary_anomaly: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes_enc: Mapped[str | None] = mapped_column(Text, nullable=True)


class HealthCamp(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "health_camps"
    __table_args__ = (
        CheckConstraint("ends_at > starts_at", name="ck_camp_dates"),
        CheckConstraint("max_capacity IS NULL OR max_capacity > 0", name="ck_camp_capacity"),
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    organizer_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    facility_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("healthcare_facilities.id"), nullable=True)
    district: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    services_offered: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    max_capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="draft", nullable=False, index=True)


class CampRegistration(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "camp_registrations"

    camp_id: Mapped[str] = mapped_column(String(36), ForeignKey("health_camps.id"), nullable=False, index=True)
    patient_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=True, index=True)
    registered_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    client_idempotency_key: Mapped[str | None] = mapped_column(String(36), unique=True, nullable=True)
    attendee_name_enc: Mapped[str] = mapped_column(Text, nullable=False)
    attendee_phone_enc: Mapped[str | None] = mapped_column(Text, nullable=True)
    attendance_status: Mapped[str] = mapped_column(String(24), default="registered", nullable=False)
    checked_in_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class GovernmentScheme(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "government_schemes"

    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    title_i18n: Mapped[dict] = mapped_column(JSON, nullable=False)
    summary_i18n: Mapped[dict] = mapped_column(JSON, nullable=False)
    eligibility_i18n: Mapped[dict] = mapped_column(JSON, nullable=False)
    benefits_i18n: Mapped[dict] = mapped_column(JSON, nullable=False)
    level: Mapped[str] = mapped_column(String(16), nullable=False)
    state_name: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    official_url: Mapped[str] = mapped_column(String(512), nullable=False)
    publisher: Mapped[str] = mapped_column(String(160), nullable=False)
    last_checked_at: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class KnowledgeDocument(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "knowledge_documents"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    publisher: Mapped[str] = mapped_column(String(40), nullable=False)
    source_url: Mapped[str] = mapped_column(String(512), nullable=False)
    license_note: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    season_tag: Mapped[str | None] = mapped_column(String(40), nullable=True)
    region_tag: Mapped[str | None] = mapped_column(String(80), nullable=True)
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    summary_body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="draft", nullable=False, index=True)
    approved_by_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    last_reviewed_at: Mapped[date] = mapped_column(Date, nullable=False)


class KnowledgeChunk(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "knowledge_chunks"
    __table_args__ = (
        UniqueConstraint("document_id", "chunk_index", name="uq_doc_chunk_idx"),
        CheckConstraint("chunk_index >= 0", name="ck_chunk_idx"),
        CheckConstraint("token_count > 0", name="ck_chunk_tokens"),
    )

    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("knowledge_documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int] = mapped_column(Integer, nullable=False)
    embedding: Mapped[list] = mapped_column(EmbeddingVector(384), nullable=False)


class Notification(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "notifications"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    channel: Mapped[str] = mapped_column(String(24), default="in_app", nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body_enc: Mapped[str] = mapped_column(Text, nullable=False)
    delivery_status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    action_url: Mapped[str | None] = mapped_column(String(255), nullable=True)


class Reminder(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "reminders"
    __table_args__ = (
        CheckConstraint(
            "reminder_type != 'medication' OR prescription_id IS NOT NULL",
            name="ck_med_reminder_rx_only",
        ),
    )

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    reminder_type: Mapped[str] = mapped_column(String(24), nullable=False)
    prescription_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("prescriptions.id"), nullable=True)
    appointment_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("appointments.id"), nullable=True)
    consultation_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("consultations.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    recurrence_cron: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False, index=True)
    last_triggered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class EmergencyContact(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "emergency_contacts"
    __table_args__ = (
        CheckConstraint("priority_order >= 1 AND priority_order <= 5", name="ck_ec_priority"),
    )

    patient_id: Mapped[str] = mapped_column(String(36), ForeignKey("patient_profiles.id"), nullable=False, index=True)
    contact_name_enc: Mapped[str] = mapped_column(Text, nullable=False)
    relationship: Mapped[str] = mapped_column(String(60), nullable=False)
    phone_enc: Mapped[str] = mapped_column(Text, nullable=False)
    priority_order: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)


class ChatHistory(Base, UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "chat_history"

    patient_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("patient_profiles.id"), nullable=True, index=True
    )
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    session_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(24), nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False)
    message_enc: Mapped[str] = mapped_column(Text, nullable=False)
    citations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    retrieval_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    red_flag_triggered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    llm_provider_used: Mapped[str] = mapped_column(String(32), default="demo", nullable=False)


class AuditLog(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "audit_logs"

    actor_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    actor_role: Mapped[str] = mapped_column(String(32), nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    resource_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    patient_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    ip_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent_short: Mapped[str | None] = mapped_column(String(160), nullable=True)
    outcome: Mapped[str] = mapped_column(String(24), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class RefreshToken(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "refresh_tokens"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    family_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    replaced_by_token_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class OtpCode(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "otp_codes"
    __table_args__ = (CheckConstraint("attempts >= 0 AND attempts <= 5", name="ck_otp_attempts"),)

    phone_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    purpose: Mapped[str] = mapped_column(String(32), nullable=False)
    code_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    attempts: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
