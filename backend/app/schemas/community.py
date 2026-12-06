from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class FacilityOut(BaseModel):
    id: str
    name: str
    facility_type: str
    address: str
    district: str
    state: str
    pincode: str | None
    latitude: float
    longitude: float
    phone: str | None
    emergency_capable: bool
    open_24x7: bool
    services: list[str]
    verified: bool
    last_verified_at: datetime | None
    source: str
    external_osm_id: str | None
    distance_km: float | None = None
    osm_directions_url: str


class FacilityCreateIn(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    facility_type: Literal["govt_hospital", "phc", "chc", "private_hospital", "clinic", "pharmacy", "lab"]
    address: str = Field(min_length=3, max_length=500)
    district: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    pincode: str | None = Field(default=None, max_length=10)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    phone: str | None = Field(default=None, max_length=40)
    emergency_capable: bool = False
    open_24x7: bool = False
    services: list[str] = Field(default_factory=list)
    verified: bool = True
    source: str = Field(default="Admin Verified Registry", min_length=2, max_length=120)


class OverpassImportIn(BaseModel):
    district: str = Field(min_length=2, max_length=100)
    state: str = Field(default="Karnataka", min_length=2, max_length=100)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    radius_m: int = Field(default=15000, ge=1000, le=50000)


class GeocodeResultOut(BaseModel):
    query: str
    display_name: str
    latitude: float
    longitude: float
    source: str
    cached: bool


class HealthCampCreateIn(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=2000)
    facility_id: str | None = None
    district: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    location_name: str = Field(min_length=2, max_length=200)
    latitude: float | None = Field(default=None, ge=-90.0, le=90.0)
    longitude: float | None = Field(default=None, ge=-180.0, le=180.0)
    starts_at: datetime
    ends_at: datetime
    services_offered: list[str] = Field(default_factory=list)
    max_capacity: int | None = Field(default=100, ge=1, le=5000)

    @model_validator(mode="after")
    def check_dates(self) -> "HealthCampCreateIn":
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be after starts_at")
        return self


class HealthCampOut(BaseModel):
    id: str
    title: str
    description: str
    district: str
    state: str
    location_name: str
    latitude: float | None
    longitude: float | None
    starts_at: datetime
    ends_at: datetime
    services_offered: list[str]
    max_capacity: int | None
    status: str
    registered_count: int = 0


class CampRegisterIn(BaseModel):
    patient_id: str | None = None
    attendee_name: str = Field(min_length=2, max_length=160)
    attendee_phone: str | None = Field(default=None, max_length=20)
    client_idempotency_key: str | None = Field(default=None, min_length=8, max_length=36)


class CampRegistrationOut(BaseModel):
    id: str
    camp_id: str
    patient_id: str | None
    attendee_name: str | None = None
    attendance_status: str
    checked_in_at: datetime | None


class CampAttendancePatchIn(BaseModel):
    registration_id: str
    attendance_status: Literal["registered", "attended", "no_show"]


class SchemeCreateIn(BaseModel):
    slug: str = Field(min_length=2, max_length=80)
    title_i18n: dict[str, str]
    summary_i18n: dict[str, str]
    eligibility_i18n: dict[str, str]
    benefits_i18n: dict[str, str]
    level: Literal["central", "state"]
    state_name: str | None = Field(default=None, max_length=100)
    official_url: str = Field(min_length=8, max_length=512)
    publisher: str = Field(min_length=2, max_length=160)
    last_checked_at: date


class SchemeTranslationOut(BaseModel):
    title: str
    summary: str
    eligibility: str
    benefits: str


class SchemeOut(BaseModel):
    id: str
    slug: str
    title: str
    summary: str
    eligibility: str
    benefits: str
    level: str
    state_name: str | None
    official_url: str
    publisher: str
    last_checked_at: date
    is_active: bool
    translations: dict[str, SchemeTranslationOut] = {}
