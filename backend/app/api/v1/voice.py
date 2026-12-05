from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from app.core.config import get_settings
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import User

router = APIRouter(prefix="/voice", tags=["voice"])

VOICE_COMMANDS_BY_LANG: dict[str, list[dict[str, str]]] = {
    "en-IN": [
        {"phrase": "go to reports", "route": "/reports", "label": "Open Lab Report Explainer"},
        {"phrase": "find hospital", "route": "/facilities", "label": "Find Nearby Hospitals"},
        {"phrase": "open emergency", "route": "/emergency", "label": "Emergency SOS (112 / 108)"},
        {"phrase": "ask ai", "route": "/chat", "label": "Ask Verified Health AI"},
        {"phrase": "go to records", "route": "/records", "label": "View Health Records"},
    ],
    "hi-IN": [
        {"phrase": "रिपोर्ट खोलें", "route": "/reports", "label": "रिपोर्ट समझें"},
        {"phrase": "अस्पताल खोजें", "route": "/facilities", "label": "निकटतम अस्पताल"},
        {"phrase": "आपातकाल खोलें", "route": "/emergency", "label": "आपातकाल SOS (112 / 108)"},
        {"phrase": "एआई से पूछें", "route": "/chat", "label": "स्वास्थ्य सहायक"},
    ],
    "kn-IN": [
        {"phrase": "ವರದಿ ತೆರೆಯಿರಿ", "route": "/reports", "label": "ವರದಿ ವಿವರಣೆ"},
        {"phrase": "ಆಸ್ಪತ್ರೆ ಹುಡುಕಿ", "route": "/facilities", "label": "ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗಳು"},
        {"phrase": "ತುರ್ತು ತೆರೆಯಿರಿ", "route": "/emergency", "label": "ತುರ್ತು SOS"},
    ],
    "ta-IN": [
        {"phrase": "அறிக்கை திற", "route": "/reports", "label": "அறிக்கை விளக்கம்"},
        {"phrase": "மருத்துவமனை தேடு", "route": "/facilities", "label": "அருகிலுள்ள மருத்துவமனை"},
        {"phrase": "அவசரம் திற", "route": "/emergency", "label": "அவசர SOS"},
    ],
    "te-IN": [
        {"phrase": "నివేదిక తెరవండి", "route": "/reports", "label": "నివేదిక వివరణ"},
        {"phrase": "ఆసుపత్రి వెతకండి", "route": "/facilities", "label": "సమీప ఆసుపత్రులు"},
        {"phrase": "అత్యవసరం తెరవండి", "route": "/emergency", "label": "అత్యవసర SOS"},
    ],
    "ml-IN": [
        {"phrase": "റിപ്പോർട്ട് തുറക്കുക", "route": "/reports", "label": "റിപ്പോർട്ട് വിശദീകരണം"},
        {"phrase": "ആശുപത്രി കണ്ടെത്തുക", "route": "/facilities", "label": "അടുത്തുള്ള ആശുപത്രികൾ"},
        {"phrase": "അടിയന്തരം തുറക്കുക", "route": "/emergency", "label": "അടിയന്തര SOS"},
    ],
}


class SynthesizeIn(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    language: str = "en-IN"


@router.get("/capabilities")
def voice_capabilities():
    settings = get_settings()
    return {
        "client_web_speech_primary": True,
        "server_voice_enabled": settings.SERVER_VOICE_ENABLED,
        "supported_languages": ["en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN"],
    }


@router.get("/commands")
def voice_commands(lang: str = "en-IN"):
    return {
        "language": lang if lang in VOICE_COMMANDS_BY_LANG else "en-IN",
        "commands": VOICE_COMMANDS_BY_LANG.get(lang, VOICE_COMMANDS_BY_LANG["en-IN"]),
    }


@router.post("/transcribe")
def server_transcribe(
    _: None = Depends(require_csrf_if_cookie),
    _actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
):
    settings = get_settings()
    if not settings.SERVER_VOICE_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Server-side STT is disabled (SERVER_VOICE_ENABLED=false). Use browser Web Speech API or typed input.",
        )
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="No external server STT provider key configured.",
    )


@router.post("/synthesize")
def server_synthesize(
    _payload: SynthesizeIn,
    _: None = Depends(require_csrf_if_cookie),
    _actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
):
    settings = get_settings()
    if not settings.SERVER_VOICE_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Server-side TTS is disabled (SERVER_VOICE_ENABLED=false). Use browser Web Speech API or text display.",
        )
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="No external server TTS provider key configured.",
    )
