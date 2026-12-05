from datetime import date, datetime
from pydantic import BaseModel, Field


class ReportStatusOut(BaseModel):
    id: str
    ocr_status: str
    ocr_progress_pct: int
    ocr_error_code: str | None


class ReportResultItemOut(BaseModel):
    id: str
    raw_test_name: str
    canonical_test_code: str | None
    extracted_value_raw: str
    numeric_value: float | None
    unit: str | None
    normalized_value: float | None
    normalized_unit: str | None
    ocr_confidence: float
    is_user_confirmed: bool
    interpretation_status: str
    plain_language_note: str | None


class ReportDetailOut(BaseModel):
    id: str
    patient_id: str
    original_filename_sanitized: str
    mime_type: str
    file_size_bytes: int
    page_count: int
    ocr_status: str
    ocr_progress_pct: int
    user_confirmed_at: datetime | None
    explanation_lines: list[str] = []
    suggested_questions: list[str] = []
    results: list[ReportResultItemOut] = []
    created_at: datetime


class ConfirmedResultItemIn(BaseModel):
    id: str | None = None
    raw_test_name: str = Field(min_length=1, max_length=160)
    value: str = Field(min_length=1, max_length=64)
    unit: str | None = Field(default=None, max_length=40)


class ReportConfirmIn(BaseModel):
    items: list[ConfirmedResultItemIn] = Field(min_length=1, max_length=100)


class ReferenceRangeOut(BaseModel):
    id: str
    test_code: str
    test_name: str
    version: int
    sex_applicable: str
    age_min_years: int
    age_max_years: int
    canonical_unit: str
    low_normal: float | None
    high_normal: float | None
    source_title: str
    source_publisher: str
    source_url: str
    last_reviewed_at: date
