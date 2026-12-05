# Privacy & DPDP Act 2023 Support Guide — GRAMHEALTH AI

> **Compliance Notice**: This platform is **designed to support Digital Personal Data Protection (DPDP) Act 2023 requirements; it requires formal legal review before production deployment**. It does **not** claim ABDM/ABHA integration or legal compliance certification.

## 1. Consent Notice & Withdrawal
- **Plain-Language Multilingual Notice**: Served at `/api/v1/dpdp/notice?lang=...` across `en-IN`, `hi-IN`, `kn-IN`, `ta-IN`, `te-IN`, `ml-IN` prior to data collection during registration (`dpdp_consent_accepted: true` required).
- **Purpose-Specific & Withdrawable**: `ConsentRecord` tracks distinct purposes (`platform_core_phi`, `ai_assistant_processing`, `caregiver_access`, `doctor_share`, `health_worker_assist`, `analytics_anonymized`, `sms_location_emergency`), expiration dates (`expires_at`), and instant revocation (`POST /api/v1/consents/{id}/revoke`).
- **Guardian Consent for Minors**: Registration requires `guardian_phone` verification when `is_minor=true`.

## 2. Data Principal Rights (`backend/app/api/v1/dpdp.py`)
1. **Right to Access & Portability**: `GET /api/v1/dpdp/export?format=json` and `format=pdf` export decrypted user records, allergies, prescriptions, reports, and measurements on demand.
2. **Right to Correction**: `PATCH /api/v1/patients/{id}/profile` edits demographic & chronic-condition details with full audit trail.
3. **Right to Grievance Redressal**: Dedicated Grievance & DPDP rights page (`/privacy`) with contact workflow.
4. **Right to Nominate**: `PUT /api/v1/dpdp/nominee` stores an encrypted `nominee_enc` contact.
5. **Right to Erasure**: `POST /api/v1/dpdp/erase` deletes/anonymizes account identifiers, encrypted records, files, chat history, and revokes active tokens & consents while preserving legally required anonymized immutable audit entries (`AuditLog`).

## 3. Data-Minimization Review
- **Zero PHI in Client Caches or Logs**: Workbox caches strictly non-PHI public resources (`/knowledge/library`, `/schemes`, `/facilities`, `/voice/*`); all patient/report/appointment/chat routes use `NetworkOnly`. `localStorage` never holds PHI.
- **Shared-Device Protection**: `sharedDeviceMode` disables offline IndexedDB queuing, purges existing queued items (`clearOfflineQueue()`), auto-logs out after 5 minutes of inactivity, and provides a one-click **"Log Out & Clear Local Data"** button.
- **No GPS Stored**: Facility distance and emergency SMS location text default to manual district selection and explicit moment-in-time consent checkboxes (`includeLocation`).
- **k-Anonymity (`k >= 10`)**: Admin and doctor population analytics suppress any district bucket with fewer than 10 distinct patients (`suppressed: true`, counts/percentages nulled and omitted from CSV exports).

## 4. Incident & Breach-Response Runbook
1. **Detection & Containment (0–1 hour)**:
   - Monitor `/api/v1/admin/audit-logs` for unexpected `denied` spikes or abnormal mass reads.
   - Rotate `JWT_SECRET_KEY`, `HASH_PEPPER`, and revoke active `RefreshToken` rows if token compromise is suspected.
   - Disable affected external LLM/SMS/adapter keys via `.env`.
2. **Triage & Scope Assessment (1–6 hours)**:
   - Query immutable `AuditLog` by `actor_user_id`, `patient_id`, and `occurred_at` window to identify touched records.
   - Confirm AES-256-GCM encryption keys (`ENCRYPTION_KEY_B64`) and vault storage isolation status.
3. **Notification & Remediation (Within statutory DPDP timelines)**:
   - Notify Data Protection Board of India and impacted Data Principals per legal counsel guidance.
   - Document root cause, patch verification, and audit trail before restoring normal traffic.
