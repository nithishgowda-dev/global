# GRAMHEALTH AI — Rural AI Healthcare Assistant

A multilingual (`en-IN`, `hi-IN`, `kn-IN`, `ta-IN`, `te-IN`, `ml-IN`), voice-first, low-bandwidth PWA web application designed for rural communities, elderly users, farmers, ASHA/ANM workers, doctors, and administrators.

> **Important Notice**: Features requiring unconfigured external keys (SMS OTP gateway, external LLMs/embeddings, server-side STT/TTS, WhatsApp/Web-Push notifications, live OSM queries) run in clearly labelled **DEMO MODE** or safe disabled states. This system is **not a medical device** and **designed to support DPDP Act 2023 requirements; needs legal review before production**.

## Architecture Summary
- **Frontend**: React 18, Vite, Tailwind CSS, React Router, `react-i18next`, bundled Noto Sans fonts (Latin + Devanagari, Kannada, Tamil, Telugu, Malayalam), Recharts, Leaflet + OpenStreetMap tiles, Workbox PWA (`vite-plugin-pwa`), IndexedDB offline sync queue.
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, Uvicorn, APScheduler, `pandas` + `scikit-learn` (`IsolationForest` secondary outlier signal only), `pdfplumber` / `pdf2image` / `pytesseract`, `cryptography` (AES-256-GCM), `argon2-cffi`, `PyJWT`, `pyotp`.
- **Database**: PostgreSQL 16 + `pgvector` (via Docker Compose) with local SQLite test/dev fallback using `EmbeddingVector` `TypeDecorator`.
- **Reverse Proxy**: Caddy 2 (`Caddyfile`) serving frontend + proxying `/api/*` with security headers.

## Quick Start (Local Development)

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe scripts/seed_data.py
.\.venv\Scripts\python.exe scripts/ingest_knowledge.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Frontend
```powershell
cd frontend
npm install
npm run dev
```

### Docker Compose (Full Stack + PostgreSQL 16 pgvector + Tesseract 6-Pack)
```bash
cp .env.example .env
docker compose up --build -d
```

## Documentation Index
- [Security Architecture & Threat Model](docs/SECURITY.md)
- [Privacy & DPDP Act 2023 Controls, Data Minimization & Breach Runbook](docs/PRIVACY_DPDP.md)
- [Medical & AI Safety Guardrails](docs/MEDICAL_SAFETY.md)
- [REST API Reference](docs/API.md)
- [Deployment & Operations Guide](docs/DEPLOYMENT.md)
- [Multilingual Translation Review Log](docs/TRANSLATION_REVIEW.md)
