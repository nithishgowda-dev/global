from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class EmergencyContactSummaryOut(BaseModel):
    id: str
    contact_name: str
    relationship: str
    phone: str
    priority_order: int


class EmergencyFacilityOut(BaseModel):
    id: str
    name: str
    facility_type: str
    district: str
    phone: str | None
    open_24x7: bool
    distance_km: float | None
    osm_directions_url: str


class EmergencyInfoOut(BaseModel):
    warning_banner: str = "Call emergency services now. This app cannot dispatch help."
    dispatch_supported: bool = False
    helplines: list[dict[str, str]]
    sms_location_consent_note: str = (
        "Location text is only added to your SMS draft if you tap consent at that moment."
    )
    emergency_contacts: list[EmergencyContactSummaryOut]
    nearest_facilities: list[EmergencyFacilityOut]


class DoctorDirectoryOut(BaseModel):
    doctor_profile_id: str
    user_id: str
    full_name: str
    specialization: str
    languages_spoken: list[str]
    facility_id: str | None


class AppointmentCreateIn(BaseModel):
    patient_id: str | None = None
    doctor_id: str | None = None
    facility_id: str | None = None
    client_idempotency_key: str | None = Field(default=None, min_length=8, max_length=36)
    preferred_slot_start: datetime
    mode: Literal["teleconsult", "in_person"] = "teleconsult"
    reason: str = Field(min_length=3, max_length=1000)


class AppointmentSyncIn(BaseModel):
    items: list[AppointmentCreateIn] = Field(min_length=1, max_length=25)


class AppointmentRespondIn(BaseModel):
    action: Literal["accept", "reschedule", "decline"]
    confirmed_slot_start: datetime | None = None
    doctor_note: str | None = Field(default=None, max_length=500)


class AppointmentOut(BaseModel):
    id: str
    patient_id: str
    patient_name: str
    doctor_id: str | None
    doctor_name: str | None
    facility_id: str | None
    preferred_slot_start: datetime
    confirmed_slot_start: datetime | None
    mode: str
    reason: str
    status: str
    doctor_note: str | None = None
    client_idempotency_key: str | None = None


class ReminderCreateFromRxIn(BaseModel):
    scheduled_at: datetime
    recurrence_cron: str | None = Field(default=None, max_length=64)


class ReminderOut(BaseModel):
    id: str
    patient_id: str
    reminder_type: str
    prescription_id: str | None
    appointment_id: str | None
    title: str
    scheduled_at: datetime
    status: str
    last_triggered_at: datetime | None


class NotificationOut(BaseModel):
    id: str
    category: str
    channel: str
    title: str
    body: str
    delivery_status: str
    is_read: bool
    read_at: datetime | None
    action_url: str | None
    created_at: datetime
