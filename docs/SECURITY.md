# Security Architecture — GRAMHEALTH AI

## 1. Authentication & Session Controls
- **Patients / Caregivers / ASHA**: Phone + 6-digit OTP (`OtpCode` hashed with SHA-256 + `HASH_PEPPER`, 5-minute expiry, attempt throttling, 60-second resend cooldown). Demo mode logs OTPs clearly prefixed with `[DEMO OTP]` when `SMS_PROVIDER=demo`.
- **Doctors / Admins**: Email + Argon2id password hash + optional TOTP MFA (`pyotp`).
- **Tokens & Cookies**: 15-minute JWT access tokens and 7-day rotating refresh tokens (`RefreshToken` table tracking `token_family_id`, `revoked_at`, and `replaced_by_id`) stored in `httpOnly`, `SameSite`, and TLS-ready `Secure` cookies. Refresh-token reuse revokes the entire token family immediately.
- **CSRF Protection**: Double-submit `csrf_token` cookie verified via `X-CSRF-Token` header (`require_csrf_if_cookie`) on state-changing requests.
- **Rate Limiting**: In-memory / sliding-window rate limits applied to OTP, login, chat, and upload endpoints.

## 2. Server-Side RBAC (Deny by Default)
Enforced across every endpoint via `require_roles(...)` and `verify_patient_access(...)` in `backend/app/core/rbac.py`:
- **Patient**: own records only (`patient.user_id == actor.id`).
- **Caregiver**: active, non-expired `CaregiverLink` backed by a revocable `ConsentRecord`.
- **Health Worker (ASHA/ANM)**: only assigned patients (`patient.assigned_health_worker_id == hw.id`).
- **Doctor**: only verified doctors (`is_verified_doctor == True`) with an active `ConsentRecord` or assigned appointment.
- **Admin**: explicitly **denied** access to patient-level PHI (`403 Forbidden`); views only k-anonymized (`k >= 10`) aggregate metrics, audit metadata, facility registry, and knowledge moderation.

## 3. Application-Level Encryption & File Vault
- **Field Encryption**: `CryptoService` (`backend/app/core/crypto.py`) encrypts sensitive PHI columns (diagnoses, notes, prescriptions, allergies, chat history, medical report parsed results/text, emergency contacts, camp attendee names) with AES-256-GCM (`ENCRYPTION_KEY_B64` via KMS-ready provider abstraction).
- **Encrypted File Vault**: Uploaded reports (PDF/JPG/PNG, max 10 MB) are validated via extension, magic bytes, page limit (`<= 20`), and PDF dangerous-token checks (`/JavaScript`, `/JS`, `/Launch`, `/EmbeddedFile`, `/RichMedia`). Image EXIF metadata is stripped via Pillow, and stored files are encrypted at rest on disk with AES-256-GCM (`file_storage_key_id`).

## 4. Immutable Audit Logging & AI Defense
- **Immutable Audit Logs**: `AuditLog` ORM `before_update` / `before_delete` listeners block modification or deletion at runtime; logs record `who / what / when / why / outcome` without storing raw PHI or unhashed IPs.
- **Prompt Injection & PII Redaction**: Retrieved RAG text and extracted OCR text are stripped of prompt-injection directives (`sanitize_untrusted_text`) and placed inside untrusted context blocks. `redact_pii()` masks phones, emails, Aadhaar-like 12-digit numbers, and PINs before invoking any external LLM provider.
- **Security Headers & CORS**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, restrictive CSP, and explicit `CORS_ORIGINS` allowlist.
