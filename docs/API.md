# REST API Reference — GRAMHEALTH AI (`/api/v1`)

All endpoints enforce Pydantic validation and server-side RBAC. State-changing routes protected by cookie auth require the `X-CSRF-Token` header matching the `csrf_token` cookie.

## Health & Capabilities
- `GET /health` — Service status & active adapter flags (`demo_mode`, `llm_provider`, `sms_provider`)
- `GET /api/v1/meta/capabilities` — AI, SMS, and voice capabilities

## Auth (`/api/v1/auth`)
- `POST /api/v1/auth/otp/request` — Request 6-digit phone OTP (`demo` mode prints `[DEMO OTP]`)
- `POST /api/v1/auth/otp/verify` — Verify OTP and set httpOnly JWT cookies
- `POST /api/v1/auth/register/patient` — Self/caregiver registration requiring `dpdp_consent_accepted=true` (+ guardian check for minors)
- `POST /api/v1/auth/login` — Doctor/Admin email + password (+ optional TOTP code) login
- `POST /api/v1/auth/totp/setup`, `POST /api/v1/auth/totp/enable` — Staff MFA enrollment
- `POST /api/v1/auth/refresh`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/me`

## Patients, Records & DPDP (`/api/v1/patients`, `/api/v1/consents`, `/api/v1/dpdp`)
- `GET /api/v1/patients`, `POST /api/v1/patients/register-assisted`, `PATCH /api/v1/patients/{id}/profile`
- `GET/POST /api/v1/patients/{id}/records`, `/allergies`, `/prescriptions`, `/consultations`, `/emergency-contacts`
- `GET/POST /api/v1/consents`, `POST /api/v1/consents/{id}/revoke`, `POST /api/v1/consents/caregiver-invite`
- `GET /api/v1/dpdp/notice`, `GET /api/v1/dpdp/export?format=json|pdf`, `PUT /api/v1/dpdp/nominee`, `POST /api/v1/dpdp/erase`

## AI Chatbot & Knowledge Base (`/api/v1/chat`, `/api/v1/knowledge`)
- `POST /api/v1/chat/message` — Deterministic red-flag check -> RAG retrieval -> cited response or verified-info refusal
- `GET /api/v1/chat/history`, `DELETE /api/v1/chat/history`
- `GET /api/v1/knowledge/library` — Public approved library (filterable by `lang`, `category`, `season`)
- `POST /api/v1/knowledge/documents`, `PATCH /api/v1/knowledge/documents/{id}/approve`, `PATCH .../retire` (Admin)

## Lab Reports & OCR (`/api/v1/reports`)
- `POST /api/v1/reports/upload` — Magic-byte validated, EXIF-stripped, encrypted vault upload + OCR extraction
- `GET /api/v1/reports/{id}`, `POST /api/v1/reports/{id}/confirm` — User-confirmed edit & cited reference-range interpretation + 5 doctor questions

## Voice (`/api/v1/voice`)
- `GET /api/v1/voice/capabilities`, `GET /api/v1/voice/commands?lang=...`
- `POST /api/v1/voice/transcribe`, `POST /api/v1/voice/synthesize` (`501` when `SERVER_VOICE_ENABLED=false`)

## Health Tracking & k-Anonymized Analytics (`/api/v1/patients/{id}/measurements`, `/api/v1/analytics`)
- `GET/POST/DELETE /api/v1/patients/{id}/measurements`, `POST /api/v1/patients/{id}/measurements/sync`
- `GET /api/v1/analytics/overview`, `GET /api/v1/analytics/export.csv` (`k >= 10` suppression; Admin & Doctor only)

## Facilities, Camps & Schemes (`/api/v1/facilities`, `/api/v1/camps`, `/api/v1/schemes`)
- `GET /api/v1/facilities`, `GET /api/v1/facilities/geocode`, `POST /api/v1/facilities`, `PATCH /api/v1/facilities/{id}/verify`, `POST /api/v1/facilities/import-overpass`
- `GET/POST /api/v1/camps`, `PATCH /api/v1/camps/{id}/publish`, `POST /api/v1/camps/{id}/register`, `GET /api/v1/camps/{id}/registrations`, `PATCH /api/v1/camps/{id}/attendance`
- `GET/POST /api/v1/schemes`

## Emergency, Appointments & Notifications (`/api/v1/emergency`, `/api/v1/appointments`, `/api/v1/notifications`, `/api/v1/reminders`)
- `GET /api/v1/emergency/info`
- `GET /api/v1/appointments/doctors`, `GET/POST /api/v1/appointments`, `POST /api/v1/appointments/sync`, `PATCH /api/v1/appointments/{id}/respond`
- `GET /api/v1/notifications/channels`, `GET /api/v1/notifications`, `PATCH /api/v1/notifications/{id}/read`
- `GET /api/v1/reminders`, `POST /api/v1/reminders/from-prescription/{rx_id}`, `POST /api/v1/reminders/process-due`
