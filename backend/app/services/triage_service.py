"""Deterministic multilingual red-flag emergency detector (runs BEFORE any LLM call)."""

RED_FLAG_CATEGORIES: dict[str, list[str]] = {
    "chest_pain": [
        "chest pain",
        "pain in chest",
        "chest tightness",
        "seene me dard",
        "seene mein dard",
        "chati me dard",
        "ede novu",
        "nenju vali",
        "chhati noppi",
        "nenju vedana",
        "सीने में दर्द",
        "छाती में दर्द",
        "ಎದೆ ನೋವು",
        "நெஞ்சு வலி",
        "ఛాతీ నొప్పి",
        "നെഞ്ചുവേദന",
    ],
    "breathing_difficulty": [
        "breathing difficulty",
        "difficulty breathing",
        "cannot breathe",
        "can't breathe",
        "shortness of breath",
        "saans nahi",
        "sans lene me takleef",
        "usirata tondare",
        "moochu thinaral",
        "moochu muttu",
        "swasa aadakapovadam",
        "swasamuttal",
        "सांस लेने में कठिनाई",
        "सांस फूलना",
        "ಉಸಿರಾಟದ ತೊಂದರೆ",
        "மூச்சுத் திணறல்",
        "శ్వాస ఆడకపోవడం",
        "ശ്വാസതടസ്സം",
    ],
    "stroke_signs": [
        "face drooping",
        "sudden weakness",
        "slurred speech",
        "paralysis",
        "चेहरा टेढ़ा",
        "अचानक कमजोरी",
        "ಮುಖ ವಕ್ರ",
        "முகம் கோணுதல்",
        "ముఖం వంకర",
        "മുഖം കോടിപ്പോകൽ",
    ],
    "severe_bleeding": [
        "severe bleeding",
        "heavy bleeding",
        "bleeding heavily",
        "भारी रक्तस्राव",
        "ತೀವ್ರ ರಕ್ತಸ್ರಾವ",
        "அதிக இரத்தப்போக்கு",
        "తీవ్ర రక్తస్రావం",
        "കനത്ത രക്തസ്രാവം",
    ],
    "pregnancy_danger": [
        "pregnancy bleeding",
        "bleeding in pregnancy",
        "fits in pregnancy",
        "गर्भावस्था में रक्तस्राव",
        "गर्भावस्था के खतरे",
        "ಗರ್ಭಾವಸ್ಥೆಯ ರಕ್ತಸ್ರಾವ",
        "கர்ப்ப கால இரத்தப்போக்கு",
        "గర్భధారణ రక్తస్రావం",
        "ഗർഭകാല രക്തസ്രാവം",
    ],
    "poisoning": [
        "poisoning",
        "swallowed poison",
        "pesticide",
        "कीटनाशक पी लिया",
        "ज़हर",
        "ವಿಷಪ್ರಾಶನ",
        "நஞ்சு",
        "విషప్రయోగం",
        "വിഷം",
    ],
    "unconsciousness": [
        "unconscious",
        "not waking up",
        "fainted and not waking",
        "behosh",
        "mayakkam",
        "बेहोश",
        "बेहोशी",
        "ಪ್ರಜ್ಞಾಹೀನ",
        "மயக்கம்",
        "స్పృహ కోల్పోవడం",
        "അബോധാവസ്ഥ",
    ],
}

TRIAGE_MESSAGES: dict[str, str] = {
    "en-IN": (
        "EMERGENCY SIGN DETECTED: Call emergency services (112 / 108 / 102) now. "
        "This app cannot dispatch help. Go to the nearest emergency hospital immediately."
    ),
    "hi-IN": (
        "आपातकालीन लक्षण पहचाने गए: अभी 112 / 108 / 102 आपातकालीन सेवाओं को कॉल करें। "
        "यह ऐप एम्बुलेंस नहीं भेज सकता। तुरंत निकटतम आपातकालीन अस्पताल जाएं।"
    ),
    "kn-IN": (
        "ತುರ್ತು ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ: ತಕ್ಷಣ 112 / 108 / 102 ತುರ್ತು ಸೇವೆಗಳಿಗೆ ಕರೆ ಮಾಡಿ. "
        "ಈ ಆಪ್ ಸಹಾಯವನ್ನು ಕಳುಹಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ತಕ್ಷಣ ಹತ್ತಿರದ ತುರ್ತು ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ."
    ),
    "ta-IN": (
        "அவசர அறிகுறி கண்டறியப்பட்டது: உடனடியாக 112 / 108 / 102 அவசர சேவைகளை அழைக்கவும். "
        "இந்த செயலி உதவியை அனுப்ப முடியாது. உடனே அருகிலுள்ள அவசர மருத்துவமனைக்குச் செல்லவும்."
    ),
    "te-IN": (
        "అత్యవసర లక్షణాలు గుర్తించబడ్డాయి: వెంటనే 112 / 108 / 102 అత్యవసర సేవలకు కాల్ చేయండి. "
        "ఈ యాప్ సహాయాన్ని పంపలేదు. వెంటనే సమీప అత్యవసర ఆసుపత్రికి వెళ్లండి."
    ),
    "ml-IN": (
        "അടിയന്തര ലക്ഷണങ്ങൾ കണ്ടെത്തി: ഉടൻ തന്നെ 112 / 108 / 102 അടിയന്തര സേവനങ്ങളെ വിളിക്കുക. "
        "ഈ ആപ്പിന് സഹായം അയയ്ക്കാൻ കഴിയില്ല. ഉടൻ അടുത്തുള്ള എമർജൻസി ആശുപത്രിയിൽ പോകുക."
    ),
}


def detect_red_flag(text: str, language: str = "en-IN") -> dict | None:
    normalized = " ".join(text.lower().split())
    msg = TRIAGE_MESSAGES.get(language, TRIAGE_MESSAGES["en-IN"])
    for category, phrases in RED_FLAG_CATEGORIES.items():
        for phrase in phrases:
            if phrase.lower() in normalized:
                return {
                    "red_flag_triggered": True,
                    "category": category,
                    "matched_phrase": phrase,
                    "emergency_numbers": ["112", "108", "102"],
                    "message": msg,
                }
    return None
