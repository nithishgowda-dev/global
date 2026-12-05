from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class OtpRequestIn(BaseModel):
    phone: str = Field(min_length=8, max_length=20)
    purpose: Literal["login", "register", "guardian_verify"] = "login"


class OtpVerifyIn(BaseModel):
    phone: str = Field(min_length=8, max_length=20)
    otp: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")
    purpose: Literal["login", "register"] = "login"


class PatientRegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    phone: str = Field(min_length=8, max_length=20)
    otp: str | None = Field(default=None, min_length=6, max_length=6, pattern=r"^\d{6}$")
    password: str | None = Field(default=None, min_length=4, max_length=128)
    role: Literal["patient", "caregiver"] = "patient"
    district: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    preferred_language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"
    age_years: int | None = Field(default=None, ge=0, le=125)
    sex: Literal["female", "male", "other", "prefer_not_to_say"] = "prefer_not_to_say"
    is_minor: bool = False
    guardian_phone: str | None = Field(default=None, max_length=20)
    dpdp_consent_accepted: bool


class PhoneLoginIn(BaseModel):
    phone: str = Field(min_length=8, max_length=20)
    password: str = Field(min_length=4, max_length=128)


class StaffRegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    role: Literal["doctor", "health_worker"]
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=8, max_length=20)
    password: str | None = Field(default=None, min_length=10, max_length=128)
    district: str = Field(min_length=2, max_length=100)
    registration_number: str | None = Field(default=None, max_length=64)
    medical_council: str | None = Field(default=None, max_length=120)
    specialization: str | None = Field(default=None, max_length=120)
    worker_type: Literal["ASHA", "ANM", "CHO", "MPW"] = "ASHA"
    preferred_language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"


class StaffLoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    totp_code: str | None = Field(default=None, min_length=6, max_length=6)


class TotpSetupOut(BaseModel):
    secret: str
    provisioning_uri: str


class TotpVerifyIn(BaseModel):
    code: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")


class UserOut(BaseModel):
    id: str
    role: str
    full_name: str
    preferred_language: str
    is_verified: bool
    is_active: bool
    totp_enabled: bool
    shared_device_mode: bool
    patient_profile_id: str | None = None


class AuthSessionOut(BaseModel):
    user: UserOut
    csrf_token: str
    demo_mode: bool


class PatientSummaryOut(BaseModel):
    id: str
    user_id: str
    full_name: str
    district: str
    state: str
    age_years: int | None
    sex: str
    blood_group: str | None


class AdminUserOut(BaseModel):
    id: str
    role: str
    full_name: str
    is_verified: bool
    is_active: bool
    created_at: datetime


class AuditLogOut(BaseModel):
    id: str
    actor_user_id: str | None
    actor_role: str
    action: str
    resource_type: str
    resource_id: str | None
    patient_id: str | None
    reason: str
    outcome: str
    occurred_at: datetime
