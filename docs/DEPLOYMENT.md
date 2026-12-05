# Deployment & Production Hardening Checklist

## 1. Docker Compose Stack
Services defined in [docker-compose.yml](../docker-compose.yml):
1. `postgres` (`pgvector/pgvector:pg16`): auto-runs [postgres-init.sql](../infra/postgres-init.sql) to enable `CREATE EXTENSION IF NOT EXISTS vector;`.
2. `api`: Python 3.11 FastAPI + Tesseract (`eng`, `hin`, `kan`, `tam`, `tel`, `mal`) + `poppler-utils`. Runs `alembic upgrade head` on startup and mounts `/data/vault` for encrypted report blobs.
3. `frontend`: Multi-stage Node 20 Vite PWA build served behind `nginx:1.27-alpine`.
4. `caddy`: Reverse proxy routing `/api/*` and `/health` to `api:8000` and `/` to `frontend:80` with TLS-ready security headers.

## 2. Mandatory Pre-Production Secrets & Config
Before exposing publicly:
- Generate unique 64+ character `JWT_SECRET_KEY` and `HASH_PEPPER`.
- Generate and KMS-back `ENCRYPTION_KEY_B64` (32 random bytes, Base64-encoded).
- Set `COOKIE_SECURE=true` and terminate HTTPS on Caddy with a real domain (`Caddyfile`).
- Set `APP_ENV=production` and restrict `CORS_ORIGINS` strictly to the production origin.
- Configure `LLM_PROVIDER` (`gemini` | `openai` | `anthropic`) and `SMS_PROVIDER` if disabling Demo Mode, or keep `demo` explicitly if testing without external keys.

## 3. Database Migration, Seed & Knowledge Ingestion
```bash
docker compose exec api alembic upgrade head
docker compose exec api python scripts/seed_data.py
docker compose exec api python scripts/ingest_knowledge.py
```
