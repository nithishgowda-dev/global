from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field


class ConsentGrantIn(BaseModel):
    recipient_email: str | None = None
    recipient_phone: str | None = None
    recipient_user_id: str | None = None
    purpose: Literal[
        "platform_core_phi",
        "ai_assistant_processing",
        "caregiver_access",
        "doctor_share",
        "health_worker_assist",
        "analytics_anonymized",
        "sms_location_emergency",
    ]
    scope: list[str] = Field(default_factory=lambda: ["read_records"])
    expires_in_days: int = Field(default=90, ge=1, le=3650)
    notice_language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"


class ConsentRevokeIn(BaseModel):
    reason: str = Field(default="Withdrawn by data principal", max_length=255)


class ConsentOut(BaseModel):
    id: str
    patient_id: str
    recipient_user_id: str | None
    recipient_name: str | None
    purpose: str
    scope: list[str]
    notice_version: str
    notice_language: str
    status: str
    granted_at: datetime
    expires_at: datetime | None
    revoked_at: datetime | None


class CaregiverInviteIn(BaseModel):
    caregiver_phone: str = Field(min_length=8, max_length=20)
    relationship: str = Field(min_length=2, max_length=60)
    expires_in_days: int = Field(default=180, ge=1, le=1825)
    notice_language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"


class CaregiverLinkOut(BaseModel):
    id: str
    patient_id: str
    caregiver_user_id: str
    caregiver_name: str
    relationship: str
    consent_id: str
    status: str
    expires_at: datetime


class AssistedPatientCreateIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    phone: str = Field(min_length=8, max_length=20)
    district: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    preferred_language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"
    age_years: int | None = Field(default=None, ge=0, le=125)
    sex: Literal["female", "male", "other", "prefer_not_to_say"] = "prefer_not_to_say"
    dpdp_consent_accepted: bool


class PatientProfilePatchIn(BaseModel):
    age_years: int | None = Field(default=None, ge=0, le=125)
    sex: Literal["female", "male", "other", "prefer_not_to_say"] | None = None
    blood_group: str | None = Field(default=None, max_length=10)
    district: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    village_or_town: str | None = Field(default=None, max_length=120)
    chronic_conditions: str | None = Field(default=None, max_length=1000)


class HealthRecordIn(BaseModel):
    record_type: Literal["medical_history", "immunization", "surgery", "hospitalization", "vital_summary", "other"]
    title: str = Field(min_length=2, max_length=200)
    summary: str = Field(min_length=2, max_length=2000)
    clinical_notes: str | None = Field(default=None, max_length=2000)
    recorded_date: date
    source_facility: str | None = Field(default=None, max_length=200)


class HealthRecordOut(BaseModel):
    id: str
    patient_id: str
    record_type: str
    title: str
    summary: str
    clinical_notes: str | None
    recorded_date: date
    source_facility: str | None


class AllergyIn(BaseModel):
    allergen: str = Field(min_length=1, max_length=200)
    reaction: str | None = Field(default=None, max_length=500)
    severity: Literal["mild", "moderate", "severe", "life_threatening"] = "moderate"


class AllergyOut(BaseModel):
    id: str
    patient_id: str
    allergen: str
    reaction: str | None
    severity: str
    verified_by_doctor: bool


class PrescriptionIn(BaseModel):
    medication_name: str = Field(min_length=2, max_length=200)
    dosage: str = Field(min_length=1, max_length=120)
    frequency_code: str = Field(min_length=2, max_length=40)
    schedule_times: list[str] = Field(default_factory=lambda: ["08:00"])
    duration_days: int = Field(ge=1, le=365)
    instructions: str | None = Field(default=None, max_length=500)
    start_date: date
    end_date: date


class PrescriptionOut(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    medication_name: str
    dosage: str
    frequency_code: str
    schedule_times: list[str]
    duration_days: int
    instructions: str | None
    start_date: date
    end_date: date
    status: str


class ConsultationIn(BaseModel):
    consultation_mode: Literal["in_person", "teleconsult", "camp"] = "teleconsult"
    chief_complaint: str = Field(min_length=2, max_length=1000)
    clinical_notes: str = Field(min_length=2, max_length=4000)
    assessment: str | None = Field(default=None, max_length=2000)
    follow_up_date: date | None = None
    follow_up_instructions: str | None = Field(default=None, max_length=1000)


class ConsultationOut(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    consultation_mode: str
    chief_complaint: str
    clinical_notes: str
    assessment: str | None
    follow_up_date: date | None
    follow_up_instructions: str | None
    consulted_at: datetime


class EmergencyContactIn(BaseModel):
    contact_name: str = Field(min_length=2, max_length=120)
    relationship: str = Field(min_length=2, max_length=60)
    phone: str = Field(min_length=8, max_length=20)
    priority_order: int = Field(default=1, ge=1, le=5)


class EmergencyContactOut(BaseModel):
    id: str
    patient_id: str
    contact_name: str
    relationship: str
    phone: str
    priority_order: int


class DpdpCorrectIn(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    district: str | None = Field(default=None, min_length=2, max_length=100)
    state: str | None = Field(default=None, min_length=2, max_length=100)
    age_years: int | None = Field(default=None, ge=0, le=125)
    sex: Literal["female", "male", "other", "prefer_not_to_say"] | None = None
    blood_group: str | None = Field(default=None, max_length=10)


class DpdpNomineeIn(BaseModel):
    nominee_name: str = Field(min_length=2, max_length=120)
    nominee_contact: str = Field(min_length=5, max_length=120)
