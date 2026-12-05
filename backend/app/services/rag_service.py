"""Curated-only RAG service with publisher allowlist, pgvector/cosine retrieval, multilingual resolution, and confidence gating."""
import math
import re
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.models import KnowledgeChunk, KnowledgeDocument
from app.services.llm_adapter import embed_text

ALLOWED_PUBLISHERS = {
    "MoHFW",
    "NHM",
    "ICMR",
    "WHO",
    "NCDC",
    "e-Sanjeevani",
    "NHP_India",
    "Official_Scheme_Portal",
}

REFUSAL_MESSAGE = "I don't have verified information on this, please ask a doctor or health worker."

REFUSAL_MESSAGES: dict[str, str] = {
    "en-IN": REFUSAL_MESSAGE,
    "hi-IN": "मेरे पास इस विषय पर सत्यापित जानकारी नहीं है, कृपया किसी डॉक्टर या स्वास्थ्य कार्यकर्ता से पूछें।",
    "kn-IN": "ನನ್ನ ಬಳಿ ಈ ವಿಷಯದ ಬಗ್ಗೆ ಪರಿಶೀಲಿಸಿದ ಮಾಹಿತಿ ಇಲ್ಲ, ದಯವಿಟ್ಟು ವೈದ್ಯರು ಅಥವಾ ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರನ್ನು ಕೇಳಿ.",
    "ta-IN": "இதைப் பற்றி சரிபார்க்கப்பட்ட தகவல் என்னிடம் இல்லை, தயவுசெய்து மருத்துவர் அல்லது சுகாதாரப் பணியாளரிடம் கேளுங்கள்.",
    "te-IN": "దీనిపై నా వద్ద ధృవీకరించబడిన సమాచారం లేదు, దయచేసి వైద్యుడు లేదా ఆరోగ్య కార్యకర్తను అడగండి.",
    "ml-IN": "ഇതിനെക്കുറിച്ച് എന്റെ പക്കൽ പരിശോധിച്ച വിവരങ്ങളില്ല, ദಯവായി ഒരു ഡോക്ടറോടോ ആരോഗ്യ പ്രവർത്തകരോടോ ചോദിക്കുക.",
}


def get_refusal_message(language: str = "en-IN") -> str:
    return REFUSAL_MESSAGES.get(language, REFUSAL_MESSAGE)


def validate_publisher(publisher: str) -> str:
    if publisher not in ALLOWED_PUBLISHERS:
        raise HTTPException(
            status_code=400,
            detail=f"Publisher '{publisher}' is not in verified allowlist: {sorted(ALLOWED_PUBLISHERS)}",
        )
    return publisher


def chunk_text(text: str, max_words: int = 80, overlap: int = 15) -> list[str]:
    words = text.split()
    if not words:
        return []
    if len(words) <= max_words:
        return [" ".join(words)]
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = max(0, end - overlap)
    return chunks


def upsert_document_chunks(db: Session, doc: KnowledgeDocument) -> int:
    db.query(KnowledgeChunk).filter(KnowledgeChunk.document_id == doc.id).delete()
    full_text = f"{doc.title}. {doc.summary_body}"
    pieces = chunk_text(full_text)
    for idx, content in enumerate(pieces):
        vec = embed_text(content)
        db.add(
            KnowledgeChunk(
                document_id=doc.id,
                chunk_index=idx,
                content=content,
                token_count=max(1, len(content.split())),
                embedding=vec,
            )
        )
    db.commit()
    return len(pieces)


_PHONETIC_TOPIC_HINTS: list[tuple[tuple[str, ...], str]] = [
    (("bukhar", "bukhaar", "jwar", "jwara", "kaichal", "kaaichal", "pani", "jvaram", "fever", "dengue", "malaria", "machhar"), "monsoon fever mosquito dengue malaria"),
    (("rakta", "raktachap", "raktadottada", "raktapotu", "hypertension", "high bp", "blood pressure", "bp"), "high blood pressure hypertension"),
    (("dast", "atisaar", "atisara", "vayitru", "virechana", "vayarilakkam", "loose motion", "diarrhea", "ors"), "oral rehydration solution ors diarrhea"),
    (("madhumeha", "cheeni", "sakkare", "sarkarai", "sugar", "diabetes", "prameham"), "blood sugar diabetes healthy diet"),
    (("garbh", "garbhavati", "garbhini", "karppini", "pregnant", "pregnancy", "anc", "iron", "folic"), "antenatal care pregnancy iron folic acid"),
    (("esanjeevani", "sanjeevani", "teleconsult", "video doctor"), "esanjeevani teleconsultation"),
]


def _expand_multilingual_query(query: str) -> str:
    """Append canonical English keywords for common Indian phonetic/transliterated terms."""
    lower = query.lower()
    extras = [canonical for triggers, canonical in _PHONETIC_TOPIC_HINTS if any(t in lower for t in triggers)]
    if not extras:
        return query
    return f"{query} {' '.join(extras)}"


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def _keyword_score(query: str, text: str) -> float:
    q_tokens = {t for t in re.findall(r"[\w\u0900-\u0DFF]+", query.lower()) if len(t) >= 2}
    if not q_tokens:
        return 0.0
    t_tokens = set(re.findall(r"[\w\u0900-\u0DFF]+", text.lower()))
    overlap = len(q_tokens & t_tokens)
    return overlap / len(q_tokens)


def resolve_chunks_for_language(
    db: Session,
    base_items: list[dict],
    target_language: str,
) -> list[dict]:
    """Resolve matched chunks or citations into approved sibling documents in target_language."""
    if not base_items:
        return []
    approved_lang_docs = {
        (d.source_url, d.language): d
        for d in db.query(KnowledgeDocument)
        .filter(KnowledgeDocument.status == "approved", KnowledgeDocument.language == target_language)
        .all()
    }
    resolved: list[dict] = []
    seen_urls: set[str] = set()
    for item in base_items:
        source_url = item["source_url"]
        if source_url in seen_urls:
            continue
        seen_urls.add(source_url)

        sibling = approved_lang_docs.get((source_url, target_language))
        if sibling:
            sibling_chunk = (
                db.query(KnowledgeChunk)
                .filter(KnowledgeChunk.document_id == sibling.id)
                .order_by(KnowledgeChunk.chunk_index.asc())
                .first()
            )
            if sibling_chunk:
                resolved.append(
                    {
                        "document_id": sibling.id,
                        "title": sibling.title,
                        "publisher": sibling.publisher,
                        "source_url": sibling.source_url,
                        "language": sibling.language,
                        "content": sibling_chunk.content,
                        "score": item.get("score", 1.0),
                    }
                )
                continue
        resolved.append(dict(item))
    return resolved


def retrieve_approved_chunks(
    db: Session,
    *,
    query: str,
    language: str = "en-IN",
    top_k: int = 3,
) -> tuple[list[dict], float]:
    expanded_query = _expand_multilingual_query(query)
    q_vec = embed_text(expanded_query)
    dialect_name = db.bind.dialect.name if db.bind else "sqlite"

    candidates: list[tuple[float, float, KnowledgeChunk, KnowledgeDocument]] = []
    if dialect_name == "postgresql":
        dist_col = KnowledgeChunk.embedding.cosine_distance(q_vec).label("dist")
        rows = (
            db.query(KnowledgeChunk, KnowledgeDocument, dist_col)
            .join(KnowledgeDocument, KnowledgeChunk.document_id == KnowledgeDocument.id)
            .filter(KnowledgeDocument.status == "approved")
            .order_by(dist_col)
            .limit(top_k * 6)
            .all()
        )
        for chunk, doc, dist in rows:
            cos_sim = max(0.0, 1.0 - float(dist))
            kw = _keyword_score(expanded_query, f"{doc.title} {chunk.content}")
            raw_score = min(1.0, 0.55 * cos_sim + 0.45 * kw)
            rank_score = min(1.0, raw_score + (0.05 if doc.language == language else 0.0))
            candidates.append((rank_score, raw_score, chunk, doc))
    else:
        rows = (
            db.query(KnowledgeChunk, KnowledgeDocument)
            .join(KnowledgeDocument, KnowledgeChunk.document_id == KnowledgeDocument.id)
            .filter(KnowledgeDocument.status == "approved")
            .all()
        )
        for chunk, doc in rows:
            cos_sim = max(0.0, _cosine(q_vec, chunk.embedding))
            kw = _keyword_score(expanded_query, f"{doc.title} {chunk.content}")
            raw_score = min(1.0, 0.55 * cos_sim + 0.45 * kw)
            rank_score = min(1.0, raw_score + (0.05 if doc.language == language else 0.0))
            candidates.append((rank_score, raw_score, chunk, doc))

    candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
    top = candidates[:top_k]
    if not top:
        return [], 0.0

    best_raw = max(item[1] for item in top)
    best_score = round(top[0][0], 4)
    threshold = get_settings().RAG_CONFIDENCE_THRESHOLD
    if best_raw < threshold:
        return [], round(best_raw, 4)

    base_items = [
        {
            "document_id": doc.id,
            "title": doc.title,
            "publisher": doc.publisher,
            "source_url": doc.source_url,
            "language": doc.language,
            "content": chunk.content,
            "score": round(rank_score, 4),
        }
        for rank_score, raw_score, chunk, doc in top
        if raw_score >= threshold * 0.7
    ]
    return resolve_chunks_for_language(db, base_items, language), best_score
