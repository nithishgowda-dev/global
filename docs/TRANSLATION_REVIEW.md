# Translation Review Register (`// NEEDS_REVIEW`)

All non-English UI strings in `frontend/src/i18n/locales/` are currently marked with `// NEEDS_REVIEW` and **must be reviewed by native speakers and qualified clinical/public-health reviewers before production deployment**, especially medical, emergency, and DPDP consent terms.

## Files & Status

| Language | BCP-47 Code | Locale File | Status | Keys Requiring Review |
|---|---|---|---|---|
| English | `en-IN` | `frontend/src/i18n/locales/en.ts` | Baseline | Clinical & legal copy review |
| Hindi | `hi-IN` | `frontend/src/i18n/locales/hi.ts` | `// NEEDS_REVIEW` | All keys (`app.*`, `nav.*`, `landing.*`, `auth.*`, `emergency.*`, `common.*`) |
| Kannada | `kn-IN` | `frontend/src/i18n/locales/kn.ts` | `// NEEDS_REVIEW` | All keys (`app.*`, `nav.*`, `landing.*`, `auth.*`, `emergency.*`, `common.*`) |
| Tamil | `ta-IN` | `frontend/src/i18n/locales/ta.ts` | `// NEEDS_REVIEW` | All keys (`app.*`, `nav.*`, `landing.*`, `auth.*`, `emergency.*`, `common.*`) |
| Telugu | `te-IN` | `frontend/src/i18n/locales/te.ts` | `// NEEDS_REVIEW` | All keys (`app.*`, `nav.*`, `landing.*`, `auth.*`, `emergency.*`, `common.*`) |
| Malayalam | `ml-IN` | `frontend/src/i18n/locales/ml.ts` | `// NEEDS_REVIEW` | All keys (`app.*`, `nav.*`, `landing.*`, `auth.*`, `emergency.*`, `common.*`) |

## Review Priorities
1. **Highest Priority**: `emergency.*` (red-flag symptoms, "cannot dispatch help" disclaimer), `auth.dpdpConsent`, `app.notMedicalAdvice`.
2. **Medium Priority**: `nav.*`, `common.noDiagnosis`, `auth.*`.
3. **Standard Priority**: `landing.*`, `app.tagline`, `common.*`.
