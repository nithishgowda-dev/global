from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), env_file_encoding="utf-8", extra="ignore")

    APP_ENV: str = "development"
    APP_NAME: str = "GRAMHEALTH AI"
    DATABASE_URL: str = "sqlite:///./gramhealth_dev.db"
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    JWT_SECRET_KEY: str = "dev-only-change-this-jwt-secret-at-least-32-chars"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_EXPIRE_DAYS: int = 7

    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"
    ENCRYPTION_KEY_B64: str = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="
    HASH_PEPPER: str = "dev-only-change-this-pepper"

    SMS_PROVIDER: str = "demo"
    OTP_EXPIRE_MINUTES: int = 5

    STORAGE_DIR: str = "./storage_vault"
    DEMO_OCR_FALLBACK: bool = True

    LLM_PROVIDER: str = "demo"
    EMBEDDING_PROVIDER: str = "demo"
    RAG_CONFIDENCE_THRESHOLD: float = 0.25
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    SERVER_VOICE_ENABLED: bool = False
    MEDLINEPLUS_LIVE_ENABLED: bool = False
    OSM_LIVE_REQUESTS_ENABLED: bool = False
    OSM_USER_AGENT: str = "GramHealthAI/0.2 (https://gramhealth.example; contact=admin@gramhealth.demo)"


@lru_cache
def get_settings() -> Settings:
    return Settings()
