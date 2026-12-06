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


def upsert_document_chunks(db: Session, doc: KnowledgeDocument, commit: bool = True) -> int:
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
    if commit:
        db.commit()
    else:
        db.flush()
    return len(pieces)


_PHONETIC_TOPIC_HINTS: list[tuple[tuple[str, ...], str]] = [
    (("bukhar", "bukhaar", "jwar", "jwara", "kaichal", "kaaichal", "pani", "jvaram", "fever", "dengue", "malaria", "machhar", "viral"), "monsoon fever mosquito dengue malaria viral"),
    (("rakta", "raktachap", "raktadottada", "raktapotu", "hypertension", "high bp", "blood pressure", "bp"), "high blood pressure hypertension"),
    (("dast", "atisaar", "atisara", "vayitru", "virechana", "vayarilakkam", "loose motion", "diarrhea", "ors", "dehydrat"), "oral rehydration solution ors diarrhea dehydration"),
    (("madhumeha", "cheeni", "sakkare", "sarkarai", "sugar", "diabetes", "prameham", "insulin", "glucose"), "blood sugar diabetes healthy diet"),
    (("garbh", "garbhavati", "garbhini", "karppini", "pregnant", "pregnancy", "anc", "folic", "maternal"), "antenatal care pregnancy iron folic acid"),
    (("esanjeevani", "sanjeevani", "teleconsult", "video doctor", "online doctor"), "esanjeevani teleconsultation"),
    (("cold", "cough", "dry cough", "wet cough", "coughing", "throat", "sore throat", "hoarse", "flu", "sneezing", "runny nose", "blocked nose", "phlegm", "khansi", "sookhi khansi", "zukam", "sardi", "gala", "kemmu", "onagu kemmu", "negadi", "irumal", "varattu irumal", "daggu", "podi daggu", "chuma", "varanda chuma", "jaladosha", "जुकाम", "खांसी", "सूखी खांसी", "ಶೀತ", "ಕೆಮ್ಮು", "ಒಣ ಕೆಮ್ಮು", "சளி", "இருமல்", "வறட்டு இருமல்", "దగ్గు", "పొడి దగ్గు", "జలుబు", "ജലദോഷം", "ചുമ", "വരണ്ട ചുമ"), "dry cough cold sore throat seasonal flu respiratory"),
    (("headache", "migraine", "head pain", "sir dard", "sar dard", "tala novu", "thalai vali", "tala noppi", "thalavedana", "सिरदर्द", "ತಲೆನೋವು", "தலைவலி", "తలనొప్పి", "തലവേദന"), "headache migraine hydration rest"),
    (("stomach", "abdomen", "belly", "acidity", "gas", "gastritis", "indigestion", "ulcer", "heartburn", "pet dard", "hotte novu", "vayiru vali", "kadupu noppi", "vayaru vedana", "पेट दर्द", "गैस", "ಹೊಟ್ಟೆ ನೋವು", "ವಾಯು", "வயிற்று வலி", "அமிலத்தன்மை", "కడుపు నొప్పి", "గ్యాస్", "വയറുവേദന", "ഗ്യാസ്"), "stomach pain acidity gastritis indigestion"),
    (("vomit", "vomiting", "nausea", "food poisoning", "ulti", "vaanti", "omanti", "chhardi", "उल्टी", "ವಾಂತಿ", "வாந்தி", "వాంతులు", "ഛർദ്ദി"), "nausea vomiting food poisoning safe water"),
    (("constipation", "hard stool", "deworm", "worm", "worms", "kabz", "malabaddha", "कब्ज", "ಮಲಬದ್ಧತೆ", "மலச்சிக்கல்", "మలబద్ధకం", "മലബന്ധം"), "constipation fiber hydration deworming"),
    (("skin", "rash", "itch", "itching", "fungal", "ringworm", "scabies", "eczema", "allergy", "khujli", "daad", "charma", "thol", "चर्म", "खुजली", "ಚರ್ಮ", "ತುರಿಕೆ", "தோல்", "அரிப்பு", "చర్మం", "దురద", "ചർമ്മം", "ചൊറിച്ചിൽ"), "skin rash fungal infection scabies hygiene"),
    (("leg", "legs", "leg pain", "calf", "ankle", "foot", "heel", "thigh", "shin", "knee", "joint", "back pain", "backache", "neck pain", "neck", "shoulder", "arm pain", "arthritis", "body ache", "body pain", "muscle", "cramp", "cramps", "sprain", "gout", "pair dard", "pao dard", "kaalu novu", "kaal vali", "kaalu noppi", "kaal vedana", "jodon", "kamar", "keelu novu", "पैर दर्द", "जोड़ों", "कमर", "ಕಾಲು ನೋವು", "ಮೂಳೆ", "ಬೆನ್ನು", "ಕೀಲು", "கால் வலி", "மூட்டு", "முதுகு", "కాలు నొప్పి", "కీళ్ల నొప్పి", "నడుము", "കാൽ വേദന", "സന്ധി", "നടുവേദന"), "leg pain muscle cramps joint knee neck back pain musculoskeletal"),
    (("asthma", "wheez", "inhaler", "copd", "allergic", "breathless", "dama", "ubbasam", "दमा", "ಅಸ್ತಮಾ", "ಆಸ್ತಮಾ", "ஆஸ்துமா", "ఆస్తమా", "ആസ്ത്മ"), "asthma chronic respiratory inhaler smoke avoidance"),
    (("tb", "tuberculosis", "dots", "ntep", "night sweats", "sputum", "kshaya", "tapedik", "टीबी", "क्षय", "ಕ್ಷಯ", "காசநோய்", "క్షయ", "ക്ഷയം"), "tuberculosis cough dots free screening"),
    (("anemia", "anaemia", "hemoglobin", "haemoglobin", "fatigue", "weak", "weakness", "tired", "pale", "dizzy", "dizziness", "chakkar", "khoon ki kami", "kamzori", "raktaheenata", "रक्तहीनता", "एनीमिया", "चक्कर", "ರಕ್ತಹೀನತೆ", "ತಲೆಸುತ್ತು", "இரத்த சோகை", "தலைச்சுற்றல்", "రక్తహీనత", "తలతిరగడం", "വിളർച്ച", "തലകറക്കം"), "anemia iron nutrition hemoglobin fatigue dizziness weakness"),
    (("uti", "urine", "urinary", "burning urine", "urine burning", "kidney", "stone", "bladder", "peshab", "mootra", "siruneer", "पेशाब", "किडनी", "ಮೂತ್ರ", "ಕಿಡ್ನಿ", "சிறுநீர்", "சிறுநீரகம்", "మూత్ర", "కిడ్నీ", "മൂത്ര", "വൃക്ക"), "urinary tract infection kidney stone hydration"),
    (("thyroid", "hypothyroid", "hyperthyroid", "goitre", "goiter", "iodine", "tsh", "थायराइड", "ಥೈರಾಯ್ಡ್", "தைராய்டு", "థైరాయిడ్", "തൈറോയ്ഡ്"), "thyroid iodized salt tsh checkup"),
    (("typhoid", "cholera", "waterborne", "diarrheal", "टाइफाइड", "हैजा", "ಟೈಫಾಯಿಡ್", "காலரா", "டைபாய்டு", "టైఫాయిడ్", "ടൈഫോയ്ഡ്"), "typhoid cholera clean boiled water sanitation"),
    (("jaundice", "hepatitis", "yellow eyes", "liver", "piliya", "kamale", "manjal kamalai", "pachakamarlu", "manjapitham", "पीलिया", "हेपेटाइटिस", "ಕಾಮಾಲೆ", "ಮಂಜள்", "மஞ்சள் காமாலை", "కామెర్లు", "മഞ്ഞപ്പിത്തം"), "jaundice hepatitis liver safe water vaccination"),
    (("eye", "eyes", "conjunctivitis", "red eye", "cataract", "blurry", "vision", "aankh", "kannu", "kan", "आंख", "ಕಣ್ಣು", "கண்", "కన్ను", "కళ్ళు", "കണ്ണ്"), "eye care conjunctivitis cataract hygiene"),
    (("ear", "earache", "ear pain", "hearing", "ear discharge", "kaan", "kivi", "chevi", "कान", "ಕಿವಿ", "காது", "చెవి", "ചെവി"), "ear pain infection hygiene hearing"),
    (("tooth", "toothache", "gum", "dental", "mouth", "cavity", "ulcer", "daant", "hallu", "pallu", "दांत", "ಹಲ್ಲು", "பல்", "దంత", "പല്ല്"), "dental care toothache gum oral hygiene"),
    (("heatstroke", "sunstroke", "heat wave", "dehydration", "garmi", "loo", "लू", "ಬಿಸಿಲು", "வெயில்", "వడదెబ్బ", "സൂര്യാഘാതം"), "heatstroke summer hydration ors shade"),
    (("dog bite", "rabies", "animal bite", "snake", "snakebite", "burns", "fire burn", "hot water burn", "scald", "wound", "cut", "first aid", "kutte", "naayi", "saanp", "ಹಾವು", "ನಾಯಿ", "पाம்பு", "நாய்", "పాము", "కుక్క", "പാമ്പ്", "നായ", "काटना"), "rabies dog bite snakebite burns first aid"),
    (("stress", "anxiety", "depression", "mental", "sleep", "insomnia", "worry", "tele-manas", "tanav", "tension", "तनाव", "मानसिक", "ಒತ್ತಡ", "ಮಾನಸಿಕ", "மன அழுத்தம்", "మానసిక", "മാനസിക"), "mental wellness stress anxiety sleep tele-manas"),
    (("vaccine", "vaccination", "immunization", "polio", "bcg", "measles", "child", "teeka", "टीका", "ಲಸಿಕೆ", "தடுப்பூசி", "టీకా", "വാക്സിൻ"), "child immunization vaccination schedule"),
    (("period", "periods", "menstrual", "menstruation", "cramp", "mahavari", "माहवारी", "ಋತುಸ್ರಾವ", "மாதவிடாய்", "రుతుస్రావం", "ആർത്തവം"), "menstrual hygiene sanitary women health"),
    (("heart", "cholesterol", "cardiac", "lipid", "fatty", "stroke prevention", "दिल", "ಹೃದಯ", "இதயம்", "గుండె", "ഹൃദയം"), "heart disease cholesterol balanced lifestyle"),
    (("cancer", "lump", "tobacco", "gutka", "oral cancer", "breast cancer", "cervical", "कैंसर", "ಕ್ಯಾನ್ಸರ್", "புற்றுநோய்", "క్యాన్సర్", "ക്യാൻസർ"), "cancer early detection screening tobacco cessation"),
    (("pcos", "pcod", "ovary", "irregular period", "missed period", "facial hair", "hormonal", "पीसीओएस", "अनियमित माहवारी", "ಅನಿಯಮಿತ ಋತುಚಕ್ರ", "ஒழுங்கற்ற மாதவிடாய்", "అనియత రుతుస్రావం", "ക്രമരഹിതമായ ആർത്തവം"), "pcos pcod irregular period hormonal lifestyle"),
    (("piles", "hemorrhoid", "haemorrhoid", "fissure", "rectal", "constipation bleeding", "bawasir", "bawaseer", "मूलव्याधि", "बवासीर", "ಮೂಲವ್ಯಾಧಿ", "மூலம்", "మొలలు", "മൂലക്കുരു"), "piles hemorrhoids anal fissure fiber water"),
    (("mouth ulcer", "canker", "tongue sore", "bleeding gums", "bad breath", "oral", "chhale", "muh ke chhale", "baayi hunnu", "मुंह के छाले", "ಬಾಯಿ ಹುಣ್ಣು", "வாய் புண்", "నోటి పుండు", "വായ്പുണ്ണ്"), "mouth ulcer oral hygiene gums"),
    (("hair fall", "hair loss", "dandruff", "bald", "scalp", "alopecia", "baal jhadna", "kudalu uduruvike", "बाल झड़ना", "डैंड्रफ", "ಕೂದಲು ಉದುರುವಿಕೆ", "ತಲೆಹೊಟ್ಟು", "முடி உதிர்தல்", "பொடுகு", "జుట్టు రాలడం", "చుండ్రు", "മുടി കൊഴിച്ചിൽ", "താരൻ"), "hair fall dandruff scalp nutrition iron"),
    (("acne", "pimple", "pimples", "blackhead", "oily skin", "muhase", "ಮೊಡವೆ", "ಮುಖದ ಗುಳ್ಳೆ", "मुंहासे", "முகப்பரு", "మొటిమలు", "മുഖക്കുരു"), "acne pimples gentle wash skin"),
    (("sinus", "sinusitis", "blocked nose", "stuffy nose", "allergic rhinitis", "dust allergy", "nasal", "ಸೈನಸ್", "ಮೂಗು ಕಟ್ಟುವುದು", "साइनस", "சைனஸ்", "సైనస్", "സൈനസ്"), "sinusitis blocked nose allergy steam"),
    (("tonsil", "tonsils", "tonsillitis", "swollen gland", "difficulty swallowing", "गले के टॉन्सिल", "ಟಾನ್ಸಿಲ್", "டான்சில்", "టాన్సిల్స్", "ടോൺസിൽ"), "tonsillitis swollen throat warm saltwater gargle"),
    (("bronchitis", "pneumonia", "chest congestion", "phlegm", "mucus", "crackles", "फेफड़े", "ಎದೆ ಕಫ", "ಮೂಗು ಕಫ", "நெஞ்சு சளி", "ఛాతీలో కఫం", "നെഞ്ചിൽ കഫം"), "bronchitis pneumonia chest congestion phc checkup"),
    (("vertigo", "spinning", "reeling", "balance", "lightheaded", "chakkar aana", "ತಲೆ ಸುತ್ತು", "चक्कर आना", "தலைசுற்றல்", "తలతిరగడం", "തലകറക്കം"), "vertigo spinning dizziness hydration ear balance"),
    (("chickenpox", "chicken pox", "measles", "blisters", "smallpox", "mata", "chhoti mata", "chechak", "ದಡಾರ", "ಚಿಕನ್ ಪಾಕ್ಸ್", "चिकनपॉक्स", "खसरा", "சின்னம்மை", "தட்டம்மை", "ఆటలమ్మ", "തട്ടമ്മ"), "chickenpox measles viral blisters isolation"),
    (("sciatica", "slipped disc", "nerve pain", "tingling leg", "numbness leg", "lower back", "सियाटिका", "नस का दर्द", "ಸಯಾಟಿಕಾ", "ನರ ನೋವು", "சயாட்டிகா", "సయాటికా", "സയാറ്റിക്ക"), "sciatica nerve pain posture back physiotherapy"),
    (("uric acid", "gout", "swollen toe", "vitamin d", "vitamin b12", "calcium deficiency", "यूरिक एसिड", "गठिया", "ವಿಟಮಿನ್ ಡಿ", "ಯೂರಿಕ್ ಆಸಿಡ್", "யூரிக் அமிலம்", "యూరిక్ యాసిడ్", "യൂറിക് ആസിഡ്"), "uric acid gout vitamin d b12 bone weakness"),
]


_STOPWORDS = {
    "i", "am", "is", "are", "was", "were", "have", "has", "had", "do", "does", "did",
    "a", "an", "the", "my", "me", "we", "you", "your", "to", "for", "of", "in", "on",
    "at", "with", "and", "or", "it", "this", "that", "what", "how", "why", "when",
    "can", "could", "should", "get", "got", "feel", "feeling", "having", "some", "very",
    "since", "from", "suffering", "problem", "issue",
}


def _trigger_matches(trigger: str, lower_query: str, query_tokens: set[str]) -> bool:
    if len(trigger) <= 3 and trigger.isascii():
        return trigger in query_tokens
    return trigger in lower_query


def _expand_multilingual_query(query: str) -> str:
    """Append canonical English keywords for common Indian phonetic/transliterated terms."""
    lower = query.lower()
    query_tokens = set(re.findall(r"[\w\u0900-\u0DFF]+", lower))
    extras = [
        canonical
        for triggers, canonical in _PHONETIC_TOPIC_HINTS
        if any(_trigger_matches(t, lower, query_tokens) for t in triggers)
    ]
    if not extras:
        return query
    return f"{query} {' '.join(extras)}"


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def _keyword_score(query: str, text: str) -> float:
    all_tokens = [t for t in re.findall(r"[\w\u0900-\u0DFF]+", query.lower()) if len(t) >= 2]
    q_tokens = {t for t in all_tokens if t not in _STOPWORDS} or set(all_tokens)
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
    # Deduplicate by source_url while preserving highest rank so multi-symptom queries retrieve distinct guides
    distinct_top: list[tuple[float, float, KnowledgeChunk, KnowledgeDocument]] = []
    seen_urls: set[str] = set()
    for item in candidates:
        if item[3].source_url in seen_urls:
            continue
        seen_urls.add(item[3].source_url)
        distinct_top.append(item)
        if len(distinct_top) >= top_k:
            break
    if not distinct_top:
        return [], 0.0

    best_raw = max(item[1] for item in distinct_top)
    best_score = round(distinct_top[0][0], 4)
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
        for rank_score, raw_score, chunk, doc in distinct_top
        if raw_score >= threshold * 0.65
    ]
    return resolve_chunks_for_language(db, base_items, language), best_score
