import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.config import get_settings
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.core.security import check_rate_limit
from app.db.models import ChatHistory, PatientProfile, User
from app.db.session import get_db
from app.schemas.chat import (
    ChatHistoryItemOut,
    ChatMessageIn,
    ChatMessageOut,
    CitationOut,
    LocalizedAnswerOut,
)
from app.services.llm_adapter import (
    effective_llm_provider,
    format_demo_grounded_reply,
    generate_general_health_gemini_reply,
    generate_grounded_reply,
    generate_medlineplus_health_reply,
    is_likely_health_query,
)
from app.services.rag_service import (
    _expand_multilingual_query,
    get_refusal_message,
    resolve_chunks_for_language,
    retrieve_approved_chunks,
)
from app.services.triage_service import TRIAGE_MESSAGES, detect_red_flag

SUPPORTED_CHAT_LANGUAGES = ("en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN")


def _all_red_flag_translations() -> dict[str, LocalizedAnswerOut]:
    return {
        lang: LocalizedAnswerOut(
            reply=TRIAGE_MESSAGES.get(lang, TRIAGE_MESSAGES["en-IN"]),
            citations=[],
        )
        for lang in SUPPORTED_CHAT_LANGUAGES
    }


def _all_refusal_translations() -> dict[str, LocalizedAnswerOut]:
    return {
        lang: LocalizedAnswerOut(reply=get_refusal_message(lang), citations=[])
        for lang in SUPPORTED_CHAT_LANGUAGES
    }


def _all_grounded_translations(
    db: Session,
    base_chunks: list[dict],
    primary_lang: str | None = None,
    primary_reply: str | None = None,
) -> dict[str, LocalizedAnswerOut]:
    translations: dict[str, LocalizedAnswerOut] = {}
    for lang in SUPPORTED_CHAT_LANGUAGES:
        localized_chunks = resolve_chunks_for_language(db, base_chunks, lang)
        citations = [
            CitationOut(title=c["title"], publisher=c["publisher"], source_url=c["source_url"])
            for c in localized_chunks
        ]
        if lang == primary_lang and primary_reply is not None:
            reply_txt = primary_reply
        elif localized_chunks and localized_chunks[0].get("content"):
            reply_txt = format_demo_grounded_reply(lang, localized_chunks[0])
        else:
            reply_txt = primary_reply or get_refusal_message(lang)
        translations[lang] = LocalizedAnswerOut(reply=reply_txt, citations=citations)
    return translations

router = APIRouter(prefix="/chat", tags=["chatbot"])


def _get_patient_id(db: Session, user: User) -> str | None:
    if user.role != "patient":
        return None
    pat = db.query(PatientProfile).filter(PatientProfile.user_id == user.id).first()
    return pat.id if pat else None


def _is_followup_health_question(query: str) -> bool:
    if is_likely_health_query(query):
        return True
    q = query.lower()
    return any(
        w in q
        for w in (
            "what to do",
            "what should i do",
            "give me a solution",
            "solution",
            "home care",
            "prevent",
            "avoid",
            "how long",
            "how many days",
            "when should",
            "why does it",
            "for this",
            "about this",
            "more details",
            "क्या करें",
            "उपाय",
            "ಏನು ಮಾಡಬೇಕು",
            "ಪರಿಹಾರ",
            "என்ன செய்வது",
            "ఏమి చేయాలి",
            "എന്തുചെയ്യണം",
        )
    )


def _extract_last_user_topic(history_snippets: list[str] | None, current_query: str) -> str | None:
    if not history_snippets:
        return None
    for item in reversed(history_snippets):
        if item.startswith("user:"):
            prev = item[5:].strip()
            if prev and prev.lower() != current_query.strip().lower():
                return prev
    return None


def _run_rag_or_gemini_chat(
    db: Session,
    *,
    query: str,
    language: str,
    history_snippets: list[str] | None = None,
) -> tuple[str, list[dict], float, str, str | None, dict[str, LocalizedAnswerOut]]:
    prev_topic = _extract_last_user_topic(history_snippets, query)
    is_pure_followup = bool(
        prev_topic
        and _is_followup_health_question(query)
        and _expand_multilingual_query(query) == query
    )
    if is_pure_followup:
        effective_query = f"{prev_topic} {query}"
        chunks, confidence = retrieve_approved_chunks(db, query=effective_query, language=language, top_k=3)
    else:
        effective_query = query
        chunks, confidence = retrieve_approved_chunks(db, query=query, language=language, top_k=3)
        if not chunks and _is_followup_health_question(query) and prev_topic:
            effective_query = f"{prev_topic} {query}"
            chunks, confidence = retrieve_approved_chunks(
                db, query=effective_query, language=language, top_k=3
            )

    if not chunks:
        gemini_general = generate_general_health_gemini_reply(
            query=query,
            language=language,
            history_snippets=history_snippets,
        )
        if gemini_general:
            reply_text, provider_used, note = gemini_general
            return reply_text, [], confidence, provider_used, note, {}

        expanded_search = _expand_multilingual_query(effective_query)
        medline = generate_medlineplus_health_reply(
            query=effective_query,
            language=language,
            search_term=expanded_search,
        )
        if medline:
            reply_text, citations, provider_used, note = medline
            citation_objs = [CitationOut(**c) for c in citations]
            translations = {
                lang: LocalizedAnswerOut(reply=reply_text, citations=citation_objs)
                for lang in SUPPORTED_CHAT_LANGUAGES
            }
            return reply_text, citations, confidence, provider_used, note, translations

        return get_refusal_message(language), [], confidence, "rag_threshold_refusal", None, _all_refusal_translations()

    reply_text, provider_used, note = generate_grounded_reply(
        query=effective_query,
        language=language,
        chunks=chunks,
        history_snippets=history_snippets,
    )
    citations = [
        {"title": c["title"], "publisher": c["publisher"], "source_url": c["source_url"]}
        for c in chunks
    ]
    translations = _all_grounded_translations(
        db,
        chunks,
        primary_lang=language,
        primary_reply=reply_text,
    )
    return reply_text, citations, confidence, provider_used, note, translations


@router.post("/public", response_model=ChatMessageOut)
def send_public_chat_message(
    payload: ChatMessageIn,
    request: Request,
    db: Session = Depends(get_db),
):
    """Rate-limited guest chat endpoint using red-flag triage, curated RAG, and Gemini/MedlinePlus without storing PHI."""
    client_host = request.client.host if request.client else "unknown"
    check_rate_limit(f"chat:public:{client_host}", limit=30, window_seconds=60)
    session_id = payload.session_id or str(uuid.uuid4())
    active_llm = effective_llm_provider()

    red_flag = detect_red_flag(payload.message, payload.language)
    if red_flag:
        return ChatMessageOut(
            session_id=session_id,
            reply=red_flag["message"],
            red_flag_triggered=True,
            emergency_numbers=red_flag["emergency_numbers"],
            citations=[],
            retrieval_confidence=None,
            demo_mode=active_llm == "demo",
            llm_provider_used="triage_rules",
            translations=_all_red_flag_translations(),
        )

    history_snippets = [f"user: {h}" for h in payload.history[-6:]] or None
    reply_text, citations, confidence, provider_used, note, translations = _run_rag_or_gemini_chat(
        db,
        query=payload.message,
        language=payload.language,
        history_snippets=history_snippets,
    )
    return ChatMessageOut(
        session_id=session_id,
        reply=reply_text,
        red_flag_triggered=False,
        citations=[CitationOut(**c) for c in citations],
        retrieval_confidence=confidence,
        demo_mode=provider_used == "demo" or active_llm == "demo",
        llm_provider_used=provider_used,
        third_party_provider_note=note,
        translations=translations,
    )


@router.post("/message", response_model=ChatMessageOut)
def send_chat_message(
    payload: ChatMessageIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    check_rate_limit(f"chat:{actor.id}", limit=30, window_seconds=60)
    session_id = payload.session_id or str(uuid.uuid4())
    patient_id = _get_patient_id(db, actor)
    active_llm = effective_llm_provider()

    db.add(
        ChatHistory(
            patient_id=patient_id,
            user_id=actor.id,
            session_id=session_id,
            role="user",
            language=payload.language,
            message_enc=crypto_service.encrypt_str(payload.message) or "",
            llm_provider_used="none",
        )
    )

    # 1. Red-flag emergency detector MUST run BEFORE any LLM or RAG call
    red_flag = detect_red_flag(payload.message, payload.language)
    if red_flag:
        db.add(
            ChatHistory(
                patient_id=patient_id,
                user_id=actor.id,
                session_id=session_id,
                role="system_triage",
                language=payload.language,
                message_enc=crypto_service.encrypt_str(red_flag["message"]) or "",
                red_flag_triggered=True,
                llm_provider_used="triage_rules",
            )
        )
        db.commit()
        record_audit(
            db,
            actor_user_id=actor.id,
            actor_role=actor.role,
            action="chat_red_flag_triage",
            resource_type="chat_history",
            patient_id=patient_id,
            reason=f"Triggered emergency triage ({red_flag['category']})",
            outcome="allowed",
            client_ip=request.client.host if request.client else None,
        )
        return ChatMessageOut(
            session_id=session_id,
            reply=red_flag["message"],
            red_flag_triggered=True,
            emergency_numbers=red_flag["emergency_numbers"],
            citations=[],
            retrieval_confidence=None,
            demo_mode=active_llm == "demo",
            llm_provider_used="triage_rules",
            translations=_all_red_flag_translations(),
        )

    # 2. Retrieve prior turns in this session for follow-ups
    prev_rows = (
        db.query(ChatHistory)
        .filter(
            ChatHistory.user_id == actor.id,
            ChatHistory.session_id == session_id,
            ChatHistory.is_deleted.is_(False),
        )
        .order_by(ChatHistory.created_at.asc())
        .all()
    )
    history_snippets = [
        f"{r.role}: {crypto_service.decrypt_str(r.message_enc) or ''}" for r in prev_rows[-6:]
    ]

    # 3. Retrieve ONLY from approved curated documents (or Gemini health education if enabled)
    reply_text, citations, confidence, provider_used, note, translations = _run_rag_or_gemini_chat(
        db,
        query=payload.message,
        language=payload.language,
        history_snippets=history_snippets,
    )

    db.add(
        ChatHistory(
            patient_id=patient_id,
            user_id=actor.id,
            session_id=session_id,
            role="assistant",
            language=payload.language,
            message_enc=crypto_service.encrypt_str(reply_text) or "",
            citations=citations,
            retrieval_confidence=confidence,
            red_flag_triggered=False,
            llm_provider_used=provider_used,
        )
    )
    db.commit()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="chat_message",
        resource_type="chat_history",
        patient_id=patient_id,
        reason=f"RAG chat ({provider_used})",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return ChatMessageOut(
        session_id=session_id,
        reply=reply_text,
        red_flag_triggered=False,
        citations=[CitationOut(**c) for c in citations],
        retrieval_confidence=confidence,
        demo_mode=provider_used == "demo" or active_llm == "demo",
        llm_provider_used=provider_used,
        third_party_provider_note=note,
        translations=translations,
    )


def _history_row_translations(db: Session, row: ChatHistory, decrypted_msg: str) -> dict[str, LocalizedAnswerOut]:
    if row.role == "user":
        return {}
    if row.red_flag_triggered:
        return _all_red_flag_translations()
    if row.llm_provider_used == "rag_threshold_refusal" or not row.citations:
        return _all_refusal_translations()
    return _all_grounded_translations(
        db,
        row.citations,
        primary_lang=row.language,
        primary_reply=decrypted_msg,
    )


@router.get("/history", response_model=list[ChatHistoryItemOut])
def get_chat_history(
    session_id: str | None = None,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    q = db.query(ChatHistory).filter(ChatHistory.user_id == actor.id, ChatHistory.is_deleted.is_(False))
    if session_id:
        q = q.filter(ChatHistory.session_id == session_id)
    rows = q.order_by(ChatHistory.created_at.asc()).limit(200).all()
    items: list[ChatHistoryItemOut] = []
    for r in rows:
        decrypted = crypto_service.decrypt_str(r.message_enc) or ""
        items.append(
            ChatHistoryItemOut(
                id=r.id,
                session_id=r.session_id,
                role=r.role,
                language=r.language,
                message=decrypted,
                citations=r.citations,
                red_flag_triggered=r.red_flag_triggered,
                created_at=r.created_at,
                translations=_history_row_translations(db, r, decrypted),
            )
        )
    return items


@router.delete("/history/{session_id}")
def delete_chat_session(
    session_id: str,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    updated = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == actor.id, ChatHistory.session_id == session_id, ChatHistory.is_deleted.is_(False))
        .update({"is_deleted": True, "deleted_at": now, "message_enc": "[DELETED]"})
    )
    db.commit()
    return {"deleted_count": updated}


@router.delete("/history")
def delete_all_chat_history(
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    updated = (
        db.query(ChatHistory)
        .filter(ChatHistory.user_id == actor.id, ChatHistory.is_deleted.is_(False))
        .update({"is_deleted": True, "deleted_at": now, "message_enc": "[DELETED]"})
    )
    db.commit()
    return {"deleted_count": updated}
