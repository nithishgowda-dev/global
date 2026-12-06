"""Ingests curated ORIGINAL short public-health summaries into KnowledgeDocuments & KnowledgeChunks."""
from datetime import date
from sqlalchemy.orm import Session
from app.db.base import Base
from app.db.models import KnowledgeDocument
from app.db.session import SessionLocal, engine
from app.services.rag_service import upsert_document_chunks, validate_publisher
from scripts.illness_knowledge import expand_illness_seed_docs

CURATED_SEED_DOCS = [
    {
        "title": "Managing High Blood Pressure Safely",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/hypertension",
        "license_note": "Original summary of WHO hypertension public-health guidance; link provided for full document.",
        "language": "en-IN",
        "category": "chronic_care",
        "season_tag": "all_year",
        "region_tag": "all_india",
        "version": "2026.1",
        "summary_body": (
            "Adults with elevated blood pressure (hypertension) benefit from eating less salt (under 5 grams per day), "
            "eating fresh vegetables and fruits, staying physically active with 30 minutes of daily walking, "
            "avoiding tobacco and alcohol, and taking prescribed medicines regularly without skipping doses."
        ),
        "status": "approved",
        "last_reviewed_at": date(2026, 11, 15),
    },
    {
        "title": "Oral Rehydration Solution (ORS) and Zinc for Diarrhea",
        "publisher": "NHM",
        "source_url": "https://nhm.gov.in/",
        "license_note": "Original summary based on NHM/ICMR diarrhea management protocol.",
        "language": "en-IN",
        "category": "child_family",
        "season_tag": "summer",
        "region_tag": "all_india",
        "version": "2026.1",
        "summary_body": (
            "For acute watery diarrhea, mix one full packet of WHO-ORS in one litre of clean boiled or safe drinking water "
            "and offer frequent small sips. Do not boil ORS after mixing. Continue feeding and breastfeeding. "
            "Visit a doctor or PHC urgently if there is blood in stool, persistent vomiting, sunken eyes, or extreme drowsiness."
        ),
        "status": "approved",
        "last_reviewed_at": date(2026, 11, 15),
    },
    {
        "title": "Monsoon Fever and Mosquito Prevention",
        "publisher": "NCDC",
        "source_url": "https://ncdc.mohfw.gov.in/",
        "license_note": "Original summary of NCDC vector-borne and monsoon hygiene guidance.",
        "language": "en-IN",
        "category": "seasonal",
        "season_tag": "monsoon",
        "region_tag": "all_india",
        "version": "2026.1",
        "summary_body": (
            "Prevent dengue and malaria during monsoon by emptying stagnant water from coolers, tyres, and pots weekly, "
            "covering water storage drums, using mosquito nets, and wearing long sleeves. "
            "Seek prompt medical testing at your PHC for fever lasting more than two days."
        ),
        "status": "approved",
        "last_reviewed_at": date(2026, 11, 15),
    },
    {
        "title": "Healthy Diet and Blood Sugar Care",
        "publisher": "ICMR",
        "source_url": "https://main.icmr.nic.in/",
        "license_note": "Original summary of ICMR diabetes dietary lifestyle recommendations.",
        "language": "en-IN",
        "category": "chronic_care",
        "season_tag": "all_year",
        "region_tag": "all_india",
        "version": "2026.1",
        "summary_body": (
            "To support healthy blood sugar levels, choose whole millets, pulses, leafy vegetables, and high-fibre foods, "
            "limit sweets and sugary drinks, eat smaller balanced meals at regular times, and walk daily. "
            "Have your fasting blood sugar checked at your local PHC or health camp as advised by your doctor."
        ),
        "status": "approved",
        "last_reviewed_at": date(2026, 11, 15),
    },
    {
        "title": "Antenatal Care Checkups and Iron-Folic Acid",
        "publisher": "MoHFW",
        "source_url": "https://pmsma.mohfw.gov.in/",
        "license_note": "Original summary of MoHFW/PMSMA maternal health awareness guidance.",
        "language": "en-IN",
        "category": "maternal_health",
        "season_tag": "all_year",
        "region_tag": "all_india",
        "version": "2026.1",
        "summary_body": (
            "Pregnant women should attend at least four antenatal checkups at a PHC, CHC, or PMSMA clinic on the 9th of every month, "
            "monitor blood pressure and hemoglobin, and take iron-folic acid and calcium supplements prescribed by their doctor or ANM. "
            "Go to a hospital immediately for severe headache, blurred vision, swelling, convulsions, or vaginal bleeding."
        ),
        "status": "approved",
        "last_reviewed_at": date(2026, 11, 15),
    },
    {
        "title": "Teleconsultation via e-Sanjeevani",
        "publisher": "e-Sanjeevani",
        "source_url": "https://esanjeevani.mohfw.gov.in/",
        "license_note": "Original summary of Government of India e-Sanjeevani telemedicine service.",
        "language": "en-IN",
        "category": "services",
        "season_tag": "all_year",
        "region_tag": "all_india",
        "version": "2026.1",
        "summary_body": (
            "e-Sanjeevani provides free doctor teleconsultations from home or through your nearest Ayushman Arogya Mandir / PHC "
            "with assistance from a Community Health Officer or ASHA worker."
        ),
        "status": "approved",
        "last_reviewed_at": date(2026, 11, 15),
    },
]


TRANSLATED_SUMMARIES: dict[str, dict[str, tuple[str, str]]] = {
    "https://www.who.int/news-room/fact-sheets/detail/hypertension": {
        "hi-IN": (
            "उच्च रक्तचाप (हाई बीपी) का सुरक्षित प्रबंधन",
            "उच्च रक्तचाप (बीपी / हाइपरटेंशन) वाले वयस्कों को दिन में 5 ग्राम से कम नमक खाना चाहिए, "
            "ताजी सब्जियां और फल खाने चाहिए, रोजाना 30 मिनट पैदल चलकर सक्रिय रहना चाहिए, "
            "तंबाकू और शराब से बचना चाहिए और डॉक्टर की दी हुई दवाएं बिना नागा समय पर लेनी चाहिए।",
        ),
        "kn-IN": (
            "ಅಧಿಕ ರಕ್ತದೊತ್ತಡದ (ಹೈ ಬಿಪಿ) ಸುರಕ್ಷಿತ ನಿರ್ವಹಣೆ",
            "ಅಧಿಕ ರಕ್ತದೊತ್ತಡ (ಬಿಪಿ / ಹೈಪರ್‌ಟೆನ್ಷನ್) ಇರುವ ವಯಸ್ಕರು ದಿನಕ್ಕೆ 5 ಗ್ರಾಂ ಗಿಂತ ಕಡಿಮೆ ಉಪ್ಪು ಸೇವಿಸಬೇಕು, "
            "ತಾಜಾ ತರಕಾರಿ ಮತ್ತು ಹಣ್ಣುಗಳನ್ನು ತಿನ್ನಬೇಕು, ಪ್ರತಿದಿನ 30 ನಿಮಿಷ ನಡಿಗೆಯ ಮೂಲಕ ಚಟುವಟಿಕೆಯಿಂದಿರಬೇಕು, "
            "ತಂಬಾಕು ಮತ್ತು ಮದ್ಯಪಾನವನ್ನು ತ್ಯಜಿಸಿ ವೈದ್ಯರು ಸೂಚಿಸಿದ ಔಷಧಿಗಳನ್ನು ತಪ್ಪದೆ ನಿಯಮಿತವಾಗಿ ತೆಗೆದುಕೊಳ್ಳಬೇಕು.",
        ),
        "ta-IN": (
            "உயர் இரத்த அழுத்தத்தை (ஹை பிபி) பாதுகாப்பாக நிர்வகித்தல்",
            "உயர் இரத்த அழுத்தம் (பிபி) உள்ள பெரியவர்கள் தினமும் 5 கிராமுக்கு குறைவான உப்பைப் பயன்படுத்த வேண்டும், "
            "புதிய காய்கறிகள் மற்றும் பழங்களை உண்ண வேண்டும், தினமும் 30 நிமிடம் நடைப்பயிற்சி செய்ய வேண்டும், "
            "புகையிலை மற்றும் மதுவைத் தவிர்த்து, மருத்துவர் பரிந்துரைத்த மருந்துகளை தவறாமல் எடுத்துக்கொள்ள வேண்டும்.",
        ),
        "te-IN": (
            "అధిక రక్తపోటు (హై బీపీ) సురక్షిత నిర్వహణ",
            "అధిక రక్తపోటు (బీపీ) ఉన్న పెద్దలు రోజుకు 5 గ్రాముల కంటే తక్కువ ఉప్పు తీసుకోవాలి, "
            "తాజా కూరగాయలు మరియు పండ్లు తినాలి, ప్రతిరోజూ 30 నిమిషాలు నడవడం ద్వారా చురుకుగా ఉండాలి, "
            "పొగాకు మరియు మద్యానికి దూరంగా ఉండి డాక్టర్ సూచించిన మందులను క్రమం తప్పకుండా వేసుకోవాలి.",
        ),
        "ml-IN": (
            "ഉയർന്ന രക്തസമ്മർദ്ദം (ഹൈ ബിപി) സുരക്ഷിതമായി നിയന്ത്രിക്കൽ",
            "ഉയർന്ന രക്തസമ്മർദ്ദം (ബിപി) ഉള്ള മുതിർന്നവർ ദിവസവും 5 ഗ്രാമിൽ താഴെ മാത്രം ഉപ്പ് ഉപയോഗിക്കണം, "
            "പുതിയ പച്ചക്കറികളും പഴങ്ങളും കഴിക്കണം, ദിവസവും 30 മിനിറ്റ് നടന്ന് സജീവമായിരിക്കണം, "
            "പുകയിലയും മദ്യവും ഒഴിവാക്കി ഡോക്ടർ നിർദ്ദേശിച്ച മരുന്നുകൾ മുടങ്ങാതെ കൃത്യമായി കഴിക്കണം.",
        ),
    },
    "https://nhm.gov.in/": {
        "hi-IN": (
            "दस्त के लिए ओआरएस (ORS) और जिंक",
            "तेज पानी जैसे दस्त में एक पूरा डब्ल्यूएचओ ओआरएस (WHO-ORS) पैकेट एक लीटर साफ उबले या पीने योग्य पानी में घोलें "
            "और थोड़ी-थोड़ी मात्रा में बार-बार पिलाएं। घोलने के बाद ओआरएस को उबालें नहीं। सामान्य भोजन और स्तनपान जारी रखें। "
            "मल में खून आए, लगातार उल्टी हो, आंखें धंसी हों या अत्यधिक सुस्ती हो तो तुरंत डॉक्टर या पीएचसी (PHC) जाएं।",
        ),
        "kn-IN": (
            "ಅತಿಸಾರಕ್ಕೆ ಓಆರ್‌ಎಸ್ (ORS) ಮತ್ತು ಜಿಂಕ್",
            "ನೀರಿನಂತಹ ಅತಿಸಾರಕ್ಕೆ ಒಂದು ಪೂರ್ಣ WHO-ORS ಪ್ಯಾಕೆಟ್ ಅನ್ನು ಒಂದು ಲೀಟರ್ ಕುದಿಸಿ ಆರಿಸಿದ ಅಥವಾ ಶುದ್ಧ ಕುಡಿಯುವ ನೀರಿನಲ್ಲಿ ಕರಗಿಸಿ "
            "ಸ್ವಲ್ಪ ಸ್ವಲ್ಪವಾಗಿ ಪದೇ ಪದೇ ಕುಡಿಸಿ. ಕರಗಿಸಿದ ನಂತರ ORS ಅನ್ನು ಕುದಿಸಬೇಡಿ. ಆಹಾರ ಮತ್ತು ತಾಯಿಹಾಲು ನೀಡುವುದನ್ನು ಮುಂದುವರಿಸಿ. "
            "ಮಲದಲ್ಲಿ ರಕ್ತ ಕಂಡುಬಂದರೆ, ನಿರಂತರ ವಾಂತಿ, ಗುಳಿಬಿದ್ದ ಕಣ್ಣುಗಳು ಅಥವಾ ತೀವ್ರ ನಿತ್ರಾಣ ಇದ್ದರೆ ತಕ್ಷಣ ವೈದ್ಯರು ಅಥವಾ PHCಗೆ ಭೇಟಿ ನೀಡಿ.",
        ),
        "ta-IN": (
            "வயிற்றுப்போக்கிற்கு ஓஆர்எஸ் (ORS) மற்றும் துத்தநாகம் (Zinc)",
            "நீர் போன்ற வயிற்றுப்போக்கிற்கு ஒரு முழு WHO-ORS பாக்கெட்டை ஒரு லிட்டர் கொதிக்க வைத்து ஆறிய சுத்தமான குடிநீரில் கரைத்து "
            "அடிக்கடி சிறிது சிறிதாகக் கொடுக்கவும். கரைத்த பிறகு ORS-ஐ கொதிக்க வைக்க வேண்டாம். உணவையும் தாய்ப்பாலையும் தொடரவும். "
            "மலத்தில் இரத்தம், தொடர் வாந்தி, கண்கள் குழி விழுதல் அல்லது அதிக சோர்வு இருந்தால் உடனடியாக மருத்துவர் அல்லது PHC செல்லவும்.",
        ),
        "te-IN": (
            "విరేచనాలకు ఓఆర్‌ఎస్ (ORS) మరియు జింక్",
            "నీళ్ల విరేచనాల సమయంలో ఒక పూర్తి WHO-ORS ప్యాకెట్‌ను ఒక లీటరు కాచి చల్లార్చిన లేదా శుభ్రమైన త్రాగునీటిలో కలిపి "
            "కొద్దికొద్దిగా తరచుగా త్రాగించండి. కలిపిన తర్వాత ORS ను వేడి చేయకండి. ఆహారం మరియు తల్లిపాలు ఇవ్వడం కొనసాగించండి. "
            "మలంలో రక్తం, ఆగని వాంతులు, కళ్ళు లోతుకు పోవడం లేదా తీవ్రమైన మగత ఉంటే వెంటనే డాక్టర్ లేదా PHC కి వెళ్ళండి.",
        ),
        "ml-IN": (
            "വയറിളക്കത്തിന് ഒ.ആർ.എസ് (ORS), സിങ്ക്",
            "വെള്ളം പോലുള്ള വയറിളക്കത്തിന് ഒരു മുഴുവൻ WHO-ORS പാക്കറ്റ് ഒരു ലിറ്റർ തിളപ്പിച്ചാറിയ ശുദ്ധജലത്തിൽ കലക്കി "
            "ഇടയ്ക്കിടെ ചെറിയ അളവിൽ കുടിക്കാൻ നൽകുക. കലക്കിയ ശേഷം ORS തിളപ്പിക്കരുത്. ഭക്ഷണവും മുലയൂട്ടലും തുടരുക. "
            "മലത്തിൽ രക്തം, തുടർച്ചയായ ഛർദ്ദി, കുഴിഞ്ഞ കണ്ണുകൾ, അല്ലെങ്കിൽ കടുത്ത ക്ഷീണം എന്നിവ ഉണ്ടെങ്കിൽ ഉടൻ ഡോക്ടറെയോ PHC-യോ സമീപിക്കുക.",
        ),
    },
    "https://ncdc.mohfw.gov.in/": {
        "hi-IN": (
            "मानसून बुखार और मच्छरों से बचाव",
            "मानसून में डेंगू और मलेरिया से बचने के लिए हर हफ्ते कूलर, टायर और गमलों का रुका हुआ पानी खाली करें, "
            "पानी की टंकियों को ढककर रखें, मच्छरदानी का उपयोग करें और पूरी बाजू के कपड़े पहनें। "
            "दो दिन से अधिक बुखार रहने पर अपने नजदीकी पीएचसी (PHC) में तुरंत जांच कराएं।",
        ),
        "kn-IN": (
            "ಮಳೆಗಾಲದ ಜ್ವರ ಮತ್ತು ಸೊಳ್ಳೆ ತಡೆಗಟ್ಟುವಿಕೆ",
            "ಮಳೆಗಾಲದಲ್ಲಿ ಡೆಂಗ್ಯೂ ಮತ್ತು ಮಲೇರಿಯಾ ತಡೆಯಲು ಪ್ರತಿ ವಾರ ಕೂಲರ್, ಟೈರ್ ಮತ್ತು ಕುಂಡಗಳಲ್ಲಿ ನಿಂತಿರುವ ನೀರನ್ನು ಖಾಲಿ ಮಾಡಿ, "
            "ನೀರಿನ ತೊಟ್ಟಿಗಳನ್ನು ಮುಚ್ಚಿಡಿ, ಸೊಳ್ಳೆ ಪರದೆ ಬಳಸಿ ಮತ್ತು ಪೂರ್ಣ ತೋಳಿನ ಬಟ್ಟೆ ಧರಿಸಿ. "
            "ಎರಡು ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು ಕಾಲ ಜ್ವರ ಇದ್ದರೆ ನಿಮ್ಮ ಹತ್ತಿರದ PHCಯಲ್ಲಿ ತಕ್ಷಣ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.",
        ),
        "ta-IN": (
            "மழைக்கால காய்ச்சல் மற்றும் கொசு தடுப்பு",
            "மழைக்காலத்தில் டெங்கு மற்றும் மலேரியாவைத் தடுக்க வாரந்தோறும் கூலர், டயர் மற்றும் தொட்டிகளில் தேங்கிய நீரை அகற்றவும், "
            "தண்ணீர் சேமிப்புப் பாத்திரங்களை மூடி வைக்கவும், கொசுவலை பயன்படுத்தவும், முழுக்கை ஆடை அணியவும். "
            "இரண்டு நாட்களுக்கு மேல் காய்ச்சல் இருந்தால் அருகிலுள்ள PHC-ல் உடனடியாகப் பரிசோதனை செய்யவும்.",
        ),
        "te-IN": (
            "వర్షాకాలపు జ్వరం మరియు దోమల నివారణ",
            "వర్షాకాలంలో డెంగ్యూ మరియు మలేరియా రాకుండా ఉండటానికి వారానికి ఒకసారి కూలర్లు, టైర్లు, కుండీలలో నిలిచిన నీటిని ఖాళీ చేయండి, "
            "నీటి డ్రమ్ములను మూసి ఉంచండి, దోమతెరలు వాడండి మరియు పూర్తి చేతుల బట్టలు ధరించండి. "
            "రెండు రోజులకు పైగా జ్వరం ఉంటే వెంటనే మీ సమీప PHC లో పరీక్ష చేయించుకోండి.",
        ),
        "ml-IN": (
            "മഴക്കാല പനിയും കൊതുക് പ്രതിരോധവും",
            "മഴക്കാലത്ത് ഡെങ്കിപ്പനിയും മലേറിയയും തടയാൻ ആഴ്ചതോറും കൂളറുകൾ, ടയറുകൾ, ചട്ടികൾ എന്നിവയിൽ കെട്ടിക്കിടക്കുന്ന വെള്ളം ഒഴിച്ചുകളയുക, "
            "വെള്ളം സൂക്ഷിക്കുന്ന പാത്രങ്ങൾ മൂടിവയ്ക്കുക, കൊതുകുവല ഉപയോഗിക്കുക, മുഴുവൻ കൈയുള്ള വസ്ത്രങ്ങൾ ധരിക്കുക. "
            "രണ്ട് ദിവസത്തിൽ കൂടുതൽ പനി നീണ്ടുനിന്നാൽ അടുത്തുള്ള PHC-യിൽ ഉടൻ പരിശോധന നടത്തുക.",
        ),
    },
    "https://main.icmr.nic.in/": {
        "hi-IN": (
            "स्वस्थ आहार और ब्लड शुगर (मधुमेह) की देखभाल",
            "ब्लड शुगर (डायबिटीज / मधुमेह) को संतुलित रखने के लिए साबुत मोटे अनाज (बाजरा, ज्वार, रागी), दालें, हरी पत्तेदार सब्जियां और फाइबर युक्त भोजन चुनें, "
            "मिठाइयां और मीठे पेय सीमित करें, तय समय पर छोटा संतुलित भोजन लें और रोजाना टहलें। "
            "डॉक्टर की सलाह के अनुसार अपने स्थानीय पीएचसी (PHC) या स्वास्थ्य शिविर में फास्टिंग ब्लड शुगर की जांच कराएं।",
        ),
        "kn-IN": (
            "ಆರೋಗ್ಯಕರ ಆಹಾರ ಮತ್ತು ರಕ್ತದ ಸಕ್ಕರೆ (ಮಧುಮೇಹ) ಆರೈಕೆ",
            "ರಕ್ತದ ಸಕ್ಕರೆ ಮಟ್ಟವನ್ನು (ಶುಗರ್ / ಮಧುಮೇಹ) ನಿಯಂತ್ರಣದಲ್ಲಿಡಲು ಸಿರಿಧಾನ್ಯಗಳು (ರಾಗಿ, ಜೋಳ), ಬೇಳೆಕಾಳುಗಳು, ಹಸಿರು ಸೊಪ್ಪು-ತರಕಾರಿಗಳು ಮತ್ತು ನಾರಿನಂಶವಿರುವ ಆಹಾರ ಸೇವಿಸಿ, "
            "ಸಿಹಿತಿಂಡಿ ಮತ್ತು ಸಿಹಿ ಪಾನೀಯಗಳನ್ನು ಕಡಿಮೆ ಮಾಡಿ, ನಿಯಮಿತ ಸಮಯದಲ್ಲಿ ಸಮತೋಲಿತ ಆಹಾರ ಸೇವಿಸಿ ಮತ್ತು ಪ್ರತಿದಿನ ನಡೆಯಿರಿ. "
            "ವೈದ್ಯರ ಸಲಹೆಯಂತೆ ಹತ್ತಿರದ PHC ಅಥವಾ ಆರೋಗ್ಯ ಶಿಬಿರದಲ್ಲಿ ಫಾಸ್ಟಿಂಗ್ ಬ್ಲಡ್ ಶುಗರ್ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.",
        ),
        "ta-IN": (
            "ஆரோக்கியமான உணவு மற்றும் இரத்த சர்க்கரை (நீரிழிவு) பராமரிப்பு",
            "இரத்த சர்க்கரை அளவை (சர்க்கரை நோய் / நீரிழிவு) சீராக வைத்திருக்க சிறுதானியங்கள், பருப்பு வகைகள், கீரைகள் மற்றும் நார்ச்சத்து நிறைந்த உணவுகளை உண்ணுங்கள், "
            "இனிப்புகள் மற்றும் இனிப்பு பானங்களைக் குறைத்து, சரியான நேரத்தில் சிறிய சமச்சீரான உணவை உண்டு தினமும் நடங்கள். "
            "மருத்துவர் ஆலோசனைப்படி அருகிலுள்ள PHC அல்லது சுகாதார முகாமில் வெறும் வயிற்று இரத்த சர்க்கரை பரிசோதனை செய்யுங்கள்.",
        ),
        "te-IN": (
            "ఆరోగ్యకరమైన ఆహారం మరియు రక్తంలో చక్కెర (మధుమేహం) సంరక్షణ",
            "రక్తంలో చక్కెర స్థాయిలను (షుగర్ / మధుమేహం) నియంత్రణలో ఉంచడానికి చిరుధాన్యాలు, పప్పులు, ఆకుకూరలు మరియు ఫైబర్ ఎక్కువగా ఉండే ఆహారం తీసుకోండి, "
            "తీపి పదార్థాలు మరియు కూల్ డ్రింక్స్ తగ్గించండి, సమయానికి తగినంత సమతుల్య ఆహారం తీసుకుని రోజూ నడవండి. "
            "డాక్టర్ సలహా మేరకు మీ సమీప PHC లేదా ఆరోగ్య శిబిరంలో ఫాస్టింగ్ బ్లడ్ షుగర్ పరీక్ష చేయించుకోండి.",
        ),
        "ml-IN": (
            "ആരോഗ്യകരമായ ഭക്ഷണവും രക്തത്തിലെ പഞ്ചസാര (പ്രമേഹം) പരിചരണവും",
            "രക്തത്തിലെ പഞ്ചസാരയുടെ അളവ് (ഷുഗർ / പ്രമേഹം) നിയന്ത്രിക്കാൻ ചെറുധാന്യങ്ങൾ, പയർവർഗ്ഗങ്ങൾ, ഇലക്കറികൾ, നാരുകൾ അടങ്ങിയ ഭക്ഷണങ്ങൾ എന്നിവ തിരഞ്ഞെടുക്കുക, "
            "മധുരപലഹാരങ്ങളും മധുരപാനീയങ്ങളും കുറയ്ക്കുക, കൃത്യസമയത്ത് മിതമായ സമീകൃതാഹാരം കഴിച്ച് ദിവസവും നടക്കുക. "
            "ഡോക്ടറുടെ നിർദ്ദേശപ്രകാരം അടുത്തുള്ള PHC-യിലോ ആരോഗ്യ ക്യാമ്പിലോ ഫാസ്റ്റിംഗ് ബ്ലഡ് ഷുഗർ പരിശോധിക്കുക.",
        ),
    },
    "https://pmsma.mohfw.gov.in/": {
        "hi-IN": (
            "गर्भावस्था जांच (ANC) और आयरन-फोलिक एसिड",
            "गर्भवती महिलाओं को कम से कम चार प्रसव-पूर्व जांच (ANC) पीएचसी, सीएचसी या हर महीने की 9 तारीख को पीएमएसएमए (PMSMA) क्लिनिक में करानी चाहिए, "
            "ब्लड प्रेशर और हीमोग्लोबिन की जांच करानी चाहिए तथा डॉक्टर या एएनएम (ANM) द्वारा दी गई आयरन-फोलिक एसिड और कैल्शियम की गोलियां लेनी चाहिए। "
            "तेज सिरदर्द, धुंधली दृष्टि, सूजन, दौरे या योनि से रक्तस्राव होने पर तुरंत अस्पताल जाएं।",
        ),
        "kn-IN": (
            "ಗರ್ಭಿಣಿ ತಪಾಸಣೆ (ANC) ಮತ್ತು ಕಬ್ಬಿಣ-ಫೋಲಿಕ್ ಆಮ್ಲ",
            "ಗರ್ಭಿಣಿಯರು PHC, CHC ಅಥವಾ ಪ್ರತಿ ತಿಂಗಳ 9ನೇ ತಾರೀಖಿನ PMSMA ಕ್ಲಿನಿಕ್‌ನಲ್ಲಿ ಕನಿಷ್ಠ ನಾಲ್ಕು ಪ್ರಸವಪೂರ್ವ ತಪಾಸಣೆಗಳನ್ನು (ANC) ಮಾಡಿಸಬೇಕು, "
            "ರಕ್ತದೊತ್ತಡ ಮತ್ತು ಹಿಮೋಗ್ಲೋಬಿನ್ ಪರೀಕ್ಷಿಸಿ ವೈದ್ಯರು ಅಥವಾ ANM ನೀಡಿದ ಕಬ್ಬಿಣ-ಫೋಲಿಕ್ ಆಮ್ಲ ಹಾಗೂ ಕ್ಯಾಲ್ಸಿಯಂ ಮಾತ್ರೆಗಳನ್ನು ಸೇವಿಸಬೇಕು. "
            "ತೀವ್ರ ತಲೆನೋವು, ದೃಷ್ಟಿ ಮಂದವಾಗುವುದು, ಊತ, ಸೆಳೆತ ಅಥವಾ ರಕ್ತಸ್ರಾವ ಕಂಡುಬಂದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.",
        ),
        "ta-IN": (
            "கர்ப்பகால பரிசோதனை (ANC) மற்றும் இரும்பு-ஃபோலிக் அமிலம்",
            "கர்ப்பிணிப் பெண்கள் PHC, CHC அல்லது ஒவ்வொரு மாதமும் 9-ஆம் தேதி நடைபெறும் PMSMA முகாமில் குறைந்தது நான்கு மகப்பேறுக்கு முந்தைய பரிசோதனைகளை (ANC) மேற்கொள்ள வேண்டும், "
            "இரத்த அழுத்தம் மற்றும் ஹீமோகுளோபின் அளவை சரிபார்த்து மருத்துவர் அல்லது ANM வழங்கும் இரும்பு-ஃபோலிக் அமிலம் மற்றும் கால்சியம் மாத்திரைகளை உட்கொள்ள வேண்டும். "
            "கடுமையான தலைவலி, மங்கலான பார்வை, வீக்கம், வலிப்பு அல்லது இரத்தப்போக்கு ஏற்பட்டால் உடனடியாக மருத்துவமனைக்குச் செல்லவும்.",
        ),
        "te-IN": (
            "గర్భధారణ పరీక్షలు (ANC) మరియు ఐరన్-ఫోలిక్ యాసిడ్",
            "గర్భిణీ స్త్రీలు PHC, CHC లేదా ప్రతి నెల 9వ తేదీన జరిగే PMSMA క్లినిక్‌లో కనీసం నాలుగు ప్రసవ పూర్వ పరీక్షలు (ANC) చేయించుకోవాలి, "
            "రక్తపోటు మరియు హిమోగ్లోబిన్ పరీక్షించి డాక్టర్ లేదా ANM సూచించిన ఐరన్-ఫోలిక్ యాసిడ్ మరియు కాల్షియం మాత్రలు వేసుకోవాలి. "
            "తీవ్రమైన తలనొప్పి, చూపు మసకబారడం, వాపు, ఫిట్స్ లేదా రక్తస్రావం ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.",
        ),
        "ml-IN": (
            "ഗർഭകാല പരിശോധനകളും (ANC) അയൺ-ഫോളിക് ആസിഡും",
            "ഗർഭിണികൾ PHC, CHC അല്ലെങ്കിൽ എല്ലാ മാസവും 9-ആം തീയതി നടക്കുന്ന PMSMA ക്ലിനിക്കിൽ കുറഞ്ഞത് നാല് പ്രസവപൂർവ പരിശോധനകളെങ്കിലും (ANC) നടത്തണം, "
            "രക്തസമ്മർദ്ദവും ഹീമോഗ്ലോബിനും പരിശോധിച്ച് ഡോക്ടറോ ANM-ഓ നൽകുന്ന അയൺ-ഫോളിക് ആസിഡ്, കാൽസ്യം ഗുളികകൾ കഴിക്കണം. "
            "കടുത്ത തലവേദന, കാഴ്ച മങ്ങൽ, നീര്, അപസ്മാരം, അല്ലെങ്കിൽ രക്തസ്രാവം എന്നിവ ഉണ്ടായാൽ ഉടൻ ആശുപത്രിയിൽ പോകുക.",
        ),
    },
    "https://esanjeevani.mohfw.gov.in/": {
        "hi-IN": (
            "ई-संजीवनी (e-Sanjeevani) के माध्यम से टेलीकंसल्टेशन",
            "ई-संजीवनी (e-Sanjeevani) घर बैठे या आपके नजदीकी आयुष्मान आरोग्य मंदिर / पीएचसी (PHC) में "
            "कम्युनिटी हेल्थ ऑफिसर (CHO) या आशा (ASHA) कार्यकर्ता की मदद से मुफ्त डॉक्टर वीडियो परामर्श (टेलीकंसल्टेशन) की सुविधा देता है।",
        ),
        "kn-IN": (
            "ಇ-ಸಂಜೀವಿನಿ (e-Sanjeevani) ಮೂಲಕ ಟೆಲಿಕನ್ಸಲ್ಟೇಶನ್",
            "ಇ-ಸಂಜೀವಿನಿ (e-Sanjeevani) ಮನೆಯಿಂದಲೇ ಅಥವಾ ನಿಮ್ಮ ಹತ್ತಿರದ ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ / PHC ಯಲ್ಲಿ "
            "ಸಮುದಾಯ ಆರೋಗ್ಯ ಅಧಿಕಾರಿ (CHO) ಅಥವಾ ಆಶಾ (ASHA) ಕಾರ್ಯಕರ್ತೆಯ ಸಹಾಯದಿಂದ ಉಚಿತ ವೈದ್ಯರ ವೀಡಿಯೋ ಸಮಾಲೋಚನೆ ನೀಡುತ್ತದೆ.",
        ),
        "ta-IN": (
            "இ-சஞ்சீவனி (e-Sanjeevani) வழியாக தொலைமருத்துவ ஆலோசனை",
            "இ-சஞ்சீவனி (e-Sanjeevani) வீட்டிலிருந்தே அல்லது அருகிலுள்ள ஆயுஷ்மான் ஆரோக்கிய மந்திர் / PHC மூலம் "
            "சமூக சுகாதார அதிகாரி (CHO) அல்லது ஆஷா (ASHA) பணியாளர் உதவியுடன் இலவச மருத்துவர் ஆலோசனையை வழங்குகிறது.",
        ),
        "te-IN": (
            "ఈ-సంజీవని (e-Sanjeevani) ద్వారా టెలీకన్సల్టేషన్",
            "ఈ-సంజీవని (e-Sanjeevani) ఇంటి నుండే లేదా మీ సమీప ఆయుష్మాన్ ఆరోగ్య మందిర్ / PHC లో "
            "కమ్యూనిటీ హెల్త్ ఆఫీసర్ (CHO) లేదా ఆశా (ASHA) కార్యకర్త సహాయంతో ఉచిత డాక్టర్ వీడియో సంప్రదింపును అందిస్తుంది.",
        ),
        "ml-IN": (
            "ഇ-സഞ്ജീവനി (e-Sanjeevani) വഴി ടെലികൺസൾട്ടേഷൻ",
            "ഇ-സഞ്ജീവനി (e-Sanjeevani) വീട്ടിൽ നിന്നോ അടുത്തുള്ള ആയുഷ്മാൻ ആരോഗ്യ മന്ദിർ / PHC വഴിയോ "
            "കമ്മ്യൂണിറ്റി ഹെൽത്ത് ഓഫീസർ (CHO) അല്ലെങ്കിൽ ആശാ (ASHA) പ്രവർത്തകയുടെ സഹായത്തോടെ സൗജന്യ ഡോക്ടർ കൺസൾട്ടേഷൻ നൽകുന്നു.",
        ),
    },
}


def _build_all_seed_docs() -> list[dict]:
    """Expand CURATED_SEED_DOCS and comprehensive human illness guides into all 6 languages."""
    docs = list(CURATED_SEED_DOCS)
    for base_doc in CURATED_SEED_DOCS:
        translations = TRANSLATED_SUMMARIES.get(base_doc["source_url"], {})
        for lang_code, (localized_title, localized_body) in translations.items():
            docs.append(
                {
                    **base_doc,
                    "language": lang_code,
                    "title": localized_title,
                    "summary_body": localized_body,
                }
            )
    docs.extend(expand_illness_seed_docs())
    return docs


def ingest_seed_knowledge(db: Session | None = None) -> dict:
    own = db is None
    if own:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
    try:
        added = 0
        chunks_total = 0
        existing_map = {
            (d.source_url, d.language, d.version): d
            for d in db.query(KnowledgeDocument).all()
        }
        for item in _build_all_seed_docs():
            validate_publisher(item["publisher"])
            key = (item["source_url"], item["language"], item["version"])
            existing = existing_map.get(key)
            if existing:
                existing.title = item["title"]
                existing.summary_body = item["summary_body"]
                existing.license_note = item["license_note"]
                doc = existing
            else:
                doc = KnowledgeDocument(**item)
                db.add(doc)
                db.flush()
                existing_map[key] = doc
                added += 1
            chunks_total += upsert_document_chunks(db, doc, commit=False)
        db.commit()
        return {"documents_added": added, "chunks_upserted": chunks_total}
    finally:
        if own:
            db.close()


if __name__ == "__main__":
    print(ingest_seed_knowledge())
