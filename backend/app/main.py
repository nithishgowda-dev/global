from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.audit import register_audit_immutability
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine
from app.services.llm_adapter import effective_llm_provider
from app.services.scheduler import start_reminder_scheduler, stop_reminder_scheduler

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    register_audit_immutability()
    if settings.APP_ENV != "test":
        start_reminder_scheduler()
    try:
        yield
    finally:
        stop_reminder_scheduler()


app = FastAPI(
    title=settings.APP_NAME,
    version="0.2.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-CSRF-Token", "Authorization"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' data: https://*.tile.openstreetmap.org;"
    return response


@app.get("/health")
def health():
    llm_used = effective_llm_provider(settings)
    return {
        "status": "ok",
        "env": settings.APP_ENV,
        "demo_mode": llm_used == "demo" or settings.SMS_PROVIDER == "demo",
        "sms_provider": settings.SMS_PROVIDER,
        "llm_provider": llm_used,
    }


@app.get("/api/v1/meta/capabilities")
def capabilities():
    llm_used = effective_llm_provider(settings)
    return {
        "llm_provider": llm_used,
        "sms_enabled": settings.SMS_PROVIDER != "demo",
        "server_voice_enabled": settings.SERVER_VOICE_ENABLED,
        "demo_mode": llm_used == "demo",
    }


app.include_router(api_router)
