# Medical & AI Safety Guardrails — GRAMHEALTH AI

1. **Non-Diagnostic Information System**:
   - Persistent top warning banner across every route: *"Information only. Never replaces a doctor. Does not diagnose or prescribe."*
   - Prompt constraints and deterministic post-checks enforce that chatbot and tracking explanations say **"discuss with a doctor"**, never **"you have X"** and never suggest medication names or doses.

2. **Deterministic Red-Flag Triage Before Any AI Call**:
   - `backend/app/services/triage_service.py` evaluates multilingual red-flag keywords (chest pain, breathing difficulty, stroke signs, severe bleeding, pregnancy danger signs, poisoning/pesticide ingestion, unconsciousness) across all 6 languages **before** RAG retrieval or LLM invocation.
   - Matched inputs immediately return emergency guidance showing `112 / 108 / 102` call actions and **never invoke an LLM**.

3. **RAG Grounding & Refusal Threshold**:
   - Only `status="approved"` `KnowledgeDocument` entries from allowlisted public health authorities (MoHFW, NHM, ICMR, WHO, NCDC, e-Sanjeevani, NHP India, Official State Portals) are retrievable.
   - Every response cites retrieved `title`, `publisher`, and `source_url`.
   - If top cosine similarity score falls below `RAG_CONFIDENCE_THRESHOLD` (`0.25`), the assistant refuses to speculate and returns: *"I don't have verified information on this, please ask a doctor or health worker."*

4. **Lab Report Explainer Safety (`backend/app/services/report_parser.py`)**:
   - OCR extraction shows parsed test names, values, units, and confidence in an **editable confirmation table** before comparison.
   - Only versioned `ReferenceRange` entries (with unit conversion and age/sex matching) are compared; unrecognized tests are explicitly listed as **"not interpreted"**.
   - Outputs plain-language range status plus **5 suggested questions for the doctor** — zero diagnoses.

5. **Clinical Tracking Rules & Secondary ML**:
   - Primary health-tracking flags come exclusively from the versioned, cited configuration [clinical_rules.json](file:///c:/Users/akash/OneDrive/Desktop/rural%20ai/backend/app/config/clinical_rules.json) (WHO HEARTS 2021, ICMR Diabetes Guidelines 2018, MoHFW protocols).
   - `scikit-learn` `IsolationForest` produces `ml_anomaly_score` / `ml_is_secondary_anomaly` strictly as an informational secondary outlier signal and **never overrides** primary rules.

6. **Prescription-Only Medication Reminders**:
   - Enforced at both database (`CHECK (reminder_type != 'medication' OR prescription_id IS NOT NULL)`) and API (`/api/v1/reminders/from-prescription/{prescription_id}`) levels: medication reminders can only originate from active prescriptions entered by verified doctors.

7. **Emergency Non-Dispatch Honesty**:
   - Emergency screen states: *"Call emergency services now. This app cannot dispatch help."* and exposes native `tel:112`, `tel:108`, `tel:102`, and opt-in `sms:` links only.
