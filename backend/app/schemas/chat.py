from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field


class ChatMessageIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"
    session_id: str | None = Field(default=None, max_length=36)
    history: list[str] = Field(default_factory=list, max_length=10)


class CitationOut(BaseModel):
    title: str
    publisher: str
    source_url: str


class LocalizedAnswerOut(BaseModel):
    reply: str
    citations: list[CitationOut] = []


class ChatMessageOut(BaseModel):
    session_id: str
    reply: str
    red_flag_triggered: bool
    emergency_numbers: list[str] = []
    citations: list[CitationOut] = []
    retrieval_confidence: float | None = None
    demo_mode: bool
    llm_provider_used: str
    third_party_provider_note: str | None = None
    translations: dict[str, LocalizedAnswerOut] = {}


class ChatHistoryItemOut(BaseModel):
    id: str
    session_id: str
    role: str
    language: str
    message: str
    citations: list[dict]
    red_flag_triggered: bool
    created_at: datetime
    translations: dict[str, LocalizedAnswerOut] = {}


class KnowledgeDocIn(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    publisher: str = Field(min_length=2, max_length=40)
    source_url: str = Field(min_length=8, max_length=512)
    license_note: str = Field(min_length=4, max_length=1000)
    language: Literal["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"] = "en-IN"
    category: str = Field(min_length=2, max_length=80)
    season_tag: str | None = Field(default=None, max_length=40)
    region_tag: str | None = Field(default=None, max_length=80)
    version: str = Field(default="2026.1", max_length=32)
    summary_body: str = Field(min_length=10, max_length=8000)
    last_reviewed_at: date


class KnowledgeStatusIn(BaseModel):
    status: Literal["draft", "approved", "retired"]


class KnowledgeDocOut(BaseModel):
    id: str
    title: str
    publisher: str
    source_url: str
    license_note: str
    language: str
    category: str
    season_tag: str | None
    region_tag: str | None
    version: str
    summary_body: str
    status: str
    last_reviewed_at: date
