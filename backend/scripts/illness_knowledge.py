"""Curated, original 6-language public-health & human illness guides (WHO / MoHFW / ICMR / NHM / NCDC / NHP_India)."""
from datetime import date

ILLNESS_GUIDES: list[dict] = [
    {
        "title": "Dry Cough, Cold, Sore Throat and Seasonal Flu",
        "publisher": "MoHFW",
        "source_url": "https://www.mohfw.gov.in/illness/cold-cough-flu",
        "license_note": "Original summary of MoHFW/WHO respiratory hygiene guidance.",
        "category": "respiratory",
        "season_tag": "winter",
        "translations": {
            "en-IN": (
                "Dry Cough, Cold, Sore Throat and Seasonal Flu",
                "For dry cough, sore throat, viral colds, and mild flu: rest, sip warm water frequently, inhale steam, do warm saltwater gargles, and avoid smoke or cold dust triggers (honey in warm water can soothe dry cough in adults and children over 1 year; never give honey to infants under 1 year). Do not take antibiotics without a prescription. Visit a PHC if cough lasts over 2 weeks (free TB test), fever persists >3 days, or breathing becomes fast.",
            ),
            "hi-IN": (
                "सूखी खांसी, सामान्य सर्दी, गले में खराश और फ्लू",
                "सूखी खांसी, गले की खराश और वायरल सर्दी में आराम करें, गुनगुना पानी बार-बार पिएं, भाप लें, नमक-पानी से गरारे करें और धुएं/धूल से बचें (1 वर्ष से बड़े बच्चों व वयस्कों को गुनगुने पानी में शहद राहत दे सकता है)। बिना डॉक्टर की सलाह के एंटीबायोटिक न लें। 2 सप्ताह से अधिक खांसी या 3 दिन से ज्यादा बुखार होने पर PHC जाएं।",
            ),
            "kn-IN": (
                "ಒಣ ಕೆಮ್ಮು, ಶೀತ, ಗಂಟಲು ನೋವು ಮತ್ತು ಫ್ಲೂ",
                "ಒಣ ಕೆಮ್ಮು, ಗಂಟಲು ನೋವು ಮತ್ತು ಶೀತಕ್ಕೆ ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ, ಬೆಚ್ಚಗಿನ ನೀರು ಕುಡಿಯಿರಿ, ಆವಿ ತೆಗೆದುಕೊಳ್ಳಿ, ಉಪ್ಪುನೀರಿನ ಗಾರ್ಗಲ್ ಮಾಡಿ ಮತ್ತು ಧೂಳು/ಹೊಗೆಯಿಂದ ದೂರವಿರಿ (1 ವರ್ಷಕ್ಕಿಂತ ಮೇಲ್ಪಟ್ಟವರಿಗೆ ಬೆಚ್ಚಗಿನ ನೀರಿನಲ್ಲಿ ಜೇನುತುಪ್ಪ ಸಹಾಯ ಮಾಡುತ್ತದೆ). ವೈದ್ಯರ ಸಲಹೆಯಿಲ್ಲದೆ ಆಂಟಿಬಯೋಟಿಕ್ ಬೇಡ. 2 ವಾರಕ್ಕಿಂತ ಹೆಚ್ಚು ಕೆಮ್ಮು ಇದ್ದರೆ PHCಗೆ ಭೇಟಿ ನೀಡಿ.",
            ),
            "ta-IN": (
                "வறட்டு இருமல், சளி, தொண்டை வலி மற்றும் காய்ச்சல்",
                "வறட்டு இருமல், தொண்டை வலி மற்றும் சளிக்கு ஓய்வெடுத்து வெதுவெதுப்பான நீர், நீராவி, உப்பு நீர் கொப்பளித்தல் மேற்கொள்ளுங்கள்; புகை-தூசியைத் தவிர்க்கவும். மருத்துவர் ஆலோசனையின்றி ஆன்டிபயாடிக் எடுக்க வேண்டாம். 2 வாரங்களுக்கு மேல் இருமல் அல்லது 3 நாட்களுக்கு மேல் காய்ச்சல் இருந்தால் PHC செல்லவும்.",
            ),
            "te-IN": (
                "పొడి దగ్గు, జలుబు, గొంతు నొప్పి మరియు ఫ్ಲూ",
                "పొడి దగ్గు, గొంతు నొప్పి మరియు జలుబుకు విశ్రాంతి తీసుకోండి, గోరువెచ్చని నీరు తరచుగా త్రాగండి, ఆవిరి పట్టండి, ఉప్పునీటితో గార్గ్లింగ్ చేయండి మరియు పొగ-దుమ్ముకు దూరంగా ఉండండి. 2 వారాలకు పైగా దగ్గు ఉంటే ఉచిత పరీక్ష కోసం PHC కి వెళ్ళండి.",
            ),
            "ml-IN": (
                "വരണ്ട ചുമ, ജലദോഷം, തൊണ്ടവേദന, പനി",
                "വരണ്ട ചുമ, തൊണ്ടവേദന, ജലദോഷം എന്നിവയ്ക്ക് വിശ്രമം, ചൂടുവെള്ളം, ആവി പിടിക്കൽ, ഉപ്പുവെള്ളം കവിൾക്കൊള്ളൽ എന്നിവ ചെയ്യുക; പുകയും പൊടിയും ഒഴിവാക്കുക. ഡോക്ടറുടെ നിർദ്ദേശമില്ലാതെ ആന്റിബയോട്ടിക്കുകൾ കഴിക്കരുത്. രണ്ടാഴ്ചയിൽ കൂടുതൽ ചുമ ഉണ്ടെങ്കിൽ PHC-യിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Headache and Migraine Self-Care",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/headache-disorders",
        "license_note": "Original summary of WHO headache disorder public guidance.",
        "category": "neurology",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Headache and Migraine Self-Care",
                "Tension headaches and migraines are often triggered by dehydration, skipped meals, eye strain, poor sleep, or stress. Drink water, rest in a quiet dark room, eat regular balanced meals, and limit screen glare. Avoid overusing painkillers daily. Seek emergency hospital care for a sudden thunderclap headache, stiff neck, fever, confusion, or blurred vision.",
            ),
            "hi-IN": (
                "सिरदर्द और माइग्रेन की देखभाल",
                "सिरदर्द और माइग्रेन अक्सर पानी की कमी, भोजन छोड़ने, आंखों के तनाव, नींद की कमी या तनाव से होते हैं। पर्याप्त पानी पिएं, शांत अंधेरे कमरे में आराम करें और समय पर भोजन लें। रोजाना दर्द निवारक दवाएं न खाएं। अचानक असहनीय सिरदर्द, गर्दन अकड़ने या धुंधली दृष्टि होने पर तुरंत अस्पताल जाएं।",
            ),
            "kn-IN": (
                "ತಲೆನೋವು ಮತ್ತು ಮೈಗ್ರೇನ್ ಆರೈಕೆ",
                "ತಲೆನೋವು ಮತ್ತು ಮೈಗ್ರೇನ್ ಸಾಮಾನ್ಯವಾಗಿ ನಿರ್ಜಲೀಕರಣ, ಊಟ ಬಿಡುವುದು, ಕಣ್ಣಿನ ಆಯಾಸ ಅಥವಾ ನಿದ್ರೆಯ ಕೊರತೆಯಿಂದ ಬರುತ್ತವೆ. ಸಾಕಷ್ಟು ನೀರು ಕುಡಿಯಿರಿ, ಶಾಂತ ಕತ್ತಲೆಯ ಕೋಣೆಯಲ್ಲಿ ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ. ಪ್ರತಿದಿನ ನೋವು ನಿವಾರಕ ಮಾತ್ರೆ ಸೇವಿಸಬೇಡಿ. ಹಠಾತ್ ತೀವ್ರ ತಲೆನೋವು, ಜ್ವರ ಅಥವಾ ಕತ್ತು ಬಿಗಿತ ಇದ್ದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.",
            ),
            "ta-IN": (
                "தலைவலி மற்றும் ஒற்றைத் தலைவலி (மைக்ரேன்) பராமரிப்பு",
                "தலைவலி மற்றும் மைக்ரேன் பெரும்பாலும் நீர்ச்சத்து குறைபாடு, நேரம் தவறிய உணவு, கண் சோர்வு மற்றும் தூக்கமின்மையால் ஏற்படுகின்றன. தண்ணீர் குடித்து அமைதியான இருண்ட அறையில் ஓய்வெடுக்கவும். தினமும் வலி நிவாரணி மாத்திரைகள் எடுக்க வேண்டாம். திடீர் கடுமையான தலைவலி அல்லது கழுத்து விறைப்பு ஏற்பட்டால் உடனே மருத்துவமனை செல்லவும்.",
            ),
            "te-IN": (
                "తలనొప్పి మరియు మైగ్రేన్ సంరక్షణ",
                "తలనొప్పి మరియు మైగ్రేన్ తరచుగా నీటి కొరత, భోజనం దాటవేయడం, కంటి అలసట లేదా నిద్రలేమి వల్ల వస్తాయి. తగినంత నీరు త్రాగండి మరియు ప్రశాంతమైన చీకటి గదిలో విశ్రాంతి తీసుకోండి. రోజూ నొప్పి నివారణ మాత్రలు వాడకండి. అకస్మాత్తుగా తీవ్ర తలనొప్పి లేదా మెడ బిగుతు ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.",
            ),
            "ml-IN": (
                "തലവേദനയും മൈഗ്രെയ്ൻ പരിചരണവും",
                "നിർജ്ജലീകരണം, ഭക്ഷണം മുടക്കൽ, കണ്ണിന്റെ ആയാസം, ഉറക്കക്കുറവ് എന്നിവയാണ് പലപ്പോഴും തലവേദനയ്ക്കും മൈഗ്രെയ്നും കാരണമാകുന്നത്. ധാരാളം വെള്ളം കുടിക്കുകയും ഇരുണ്ട മുറിയിൽ വിശ്രമിക്കുകയും ചെയ്യുക. ദിവസവും വേദനസംഹാരികൾ കഴിക്കരുത്. പെട്ടെന്നുള്ള കടുത്ത തലവേദനയോ കഴുത്ത് വേദനയോ ഉണ്ടെങ്കിൽ ഉടൻ ആശുപത്രിയിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Stomach Pain, Acidity, Gastritis and Indigestion",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/digestive/gastritis-acidity",
        "license_note": "Original summary of National Health Portal gastric wellness guidance.",
        "category": "digestive",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Stomach Pain, Acidity, Gastritis and Indigestion",
                "Relieve mild acidity, gas, and indigestion by eating smaller meals on time, avoiding very spicy, oily, or fried food, cutting back on tea/coffee on an empty stomach, avoiding tobacco/painkillers, and not lying down immediately after eating. Visit a doctor for persistent upper abdominal pain, black stools, unexplained weight loss, or vomiting.",
            ),
            "hi-IN": (
                "पेट दर्द, एसिडिटी, गैस और अपच की देखभाल",
                "हल्की एसिडिटी, गैस और अपच में समय पर थोड़ा-थोड़ा भोजन करें, बहुत मसालेदार या तला हुआ खाना न खाएं, खाली पेट चाय-कॉफी कम करें और खाना खाने के तुरंत बाद न लेटें। लगातार पेट दर्द, काला मल या बार-बार उल्टी होने पर डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಹೊಟ್ಟೆ ನೋವು, ಆಮ್ಲೀಯತೆ (ಗ್ಯಾಸ್) ಮತ್ತು ಅಜೀರ್ಣ",
                "ಸೌಮ್ಯ ಆಮ್ಲೀಯತೆ ಮತ್ತು ಗ್ಯಾಸ್ ಕಡಿಮೆ ಮಾಡಲು ಸಮಯಕ್ಕೆ ಸರಿಯಾಗಿ ಕಡಿಮೆ ಪ್ರಮಾಣದ ಆಹಾರ ಸೇವಿಸಿ, ಹೆಚ್ಚು ಖಾರ ಮತ್ತು ಎಣ್ಣೆಯುಕ್ತ ಆಹಾರ ತಪ್ಪಿಸಿ, ಖಾಲಿ ಹೊಟ್ಟೆಯಲ್ಲಿ ಚಹಾ-ಕಾಫಿ ಕಡಿಮೆ ಮಾಡಿ ಮತ್ತು ಊಟದ ನಂತರ ತಕ್ಷಣ ಮಲಗಬೇಡಿ. ನಿರಂತರ ಹೊಟ್ಟೆ ನೋವು ಅಥವಾ ಕಪ್ಪು ಮಲ ಕಂಡರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "வயிற்று வலி, அமிலத்தன்மை (கேஸ்) மற்றும் அஜீரணம்",
                "சிறிய அளவில் சரியான நேரத்தில் உணவருந்துதல், காரம் மற்றும் எண்ணெய் உணவுகளைக் குறைத்தல், வெறும் வயிற்றில் தேநீர்-காபி தவிர்த்தல் மூலம் அமிலத்தன்மையைக் குறைக்கலாம். தொடர் வயிற்று வலி, கருப்பு மலம் அல்லது வாந்தி இருந்தால் மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "కడుపు నొప్పి, ఎసిడిటీ, గ్యాస్ మరియు అజీర్ణం",
                "సమయానికి కొద్దికొద్దిగా భోజనం చేయడం, కారం మరియు నూనె పదార్థాలు తగ్గించడం, ఖాళీ కడుపుతో టీ-కాఫీ మానడం ద్వారా ఎసిడిటీని తగ్గించుకోవచ్చు. నిరంతర కడుపు నొప్పి, నల్లటి మలం లేదా వాంతులు ఉంటే డాక్టర్‌ను సంప్రదించండి.",
            ),
            "ml-IN": (
                "വയറുവേദന, അസിഡിറ്റി, ഗ്യാസ്, ദഹനക്കേട്",
                "സമയത്തിന് ചെറിയ അളവിൽ ഭക്ഷണം കഴിക്കുക, എരിവും എണ്ണയും കൂടുതലുള്ള ഭക്ഷണം ഒഴിവാക്കുക, വെറും വയറ്റിൽ ചായ/കാപ്പി കുറയ്ക്കുക എന്നിവ അസിഡിറ്റി കുറയ്ക്കും. തുടർച്ചയായ വയറുവേദനയോ കറുത്ത മലമോ ഉണ്ടെങ്കിൽ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Nausea, Vomiting and Food Poisoning Care",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/food-safety",
        "license_note": "Original summary of WHO foodborne illness & hydration care.",
        "category": "digestive",
        "season_tag": "summer",
        "translations": {
            "en-IN": (
                "Nausea, Vomiting and Food Poisoning Care",
                "For mild nausea or food poisoning, rest the stomach briefly, then take small frequent sips of WHO-ORS or clean water. Eat bland cooked foods once tolerated and wash hands before eating. Prevent illness by keeping cooked food covered and eating freshly prepared hot meals. Seek urgent PHC care for blood in vomit, high fever, or inability to keep fluids down.",
            ),
            "hi-IN": (
                "मतली, उल्टी और फूड पॉइजनिंग की देखभाल",
                "हल्की उल्टी या फूड पॉइजनिंग में थोड़ी-थोड़ी मात्रा में बार-बार साफ पानी या WHO-ORS पिलाएं। आराम होने पर हल्का पका भोजन लें और खाना हमेशा ढककर रखें। खून की उल्टी, तेज बुखार या पानी बिल्कुल न पचने पर तुरंत PHC जाएं।",
            ),
            "kn-IN": (
                "ವಾಕರಿಕೆ, ವಾಂತಿ ಮತ್ತು ಫುಡ್ ಪಾಯ್ಸನಿಂಗ್ ಆರೈಕೆ",
                "ಸೌಮ್ಯ ವಾಂತಿ ಅಥವಾ ಫುಡ್ ಪಾಯ್ಸನಿಂಗ್‌ನಲ್ಲಿ ಸ್ವಲ್ಪ ಸ್ವಲ್ಪವಾಗಿ WHO-ORS ಅಥವಾ ಶುದ್ಧ ನೀರು ಕುಡಿಸಿ. ಹಸಿ ಆಹಾರದ ಬದಲು ಬಿಸಿಯಾದ ತಾಜಾ ಮೃದು ಆಹಾರ ಸೇವಿಸಿ. ರಕ್ತದ ವಾಂತಿ, ತೀವ್ರ ಜ್ವರ ಅಥವಾ ದ್ರವ ಉಳಿಯದಿದ್ದರೆ ತಕ್ಷಣ PHCಗೆ ಭೇಟಿ ನೀಡಿ.",
            ),
            "ta-IN": (
                "குமட்டல், வாந்தி மற்றும் உணவு நச்சு பராமரிப்பு",
                "லேசான வாந்தி அல்லது உணவு நச்சு ஏற்பட்டால் சிறிது சிறிதாக சுத்தமான நீர் அல்லது WHO-ORS கொடுக்கவும். சுத்தமான சூடான உணவை உண்ணவும். இரத்த வாந்தி, அதிக காய்ச்சல் அல்லது நீர் குடிக்க முடியாவிட்டால் உடனடியாக PHC செல்லவும்.",
            ),
            "te-IN": (
                "వికారం, వాంతులు మరియు ఫుడ్ పాయిజనింగ్ సంరక్షణ",
                "తేలికపాటి వాంతులు లేదా ఫుడ్ పాయిజనింగ్‌లో కొద్దికొద్దిగా శుభ్రమైన నీరు లేదా WHO-ORS త్రాగించండి. తాజాగా వండిన వేడి ఆహారం మాత్రమే తీసుకోండి. రక్తపు వాంతులు, తీవ్ర జ్వరం లేదా నీరు తాగలేకపోతే వెంటనే PHC కి వెళ్ళండి.",
            ),
            "ml-IN": (
                "ഓക്കാനം, ഛർദ്ദി, ഭക്ഷ്യവിഷബാധ പരിചരണം",
                "നേരിയ ഛർദ്ദിയോ ഭക്ഷ്യവിഷബാധയോ ഉണ്ടായാൽ ചെറിയ അളവിൽ ശുദ്ധജലമോ WHO-ORS-ഓ നൽകുക. ചൂടോടെ പാകം ചെയ്ത ഭക്ഷണം മാത്രം കഴിക്കുക. രക്തം ഛർദ്ദിക്കുക, കടുത്ത പനി, അല്ലെങ്കിൽ വെള്ളം കുടിക്കാൻ കഴിയാതെ വരിക എന്നിവയുണ്ടെങ്കിൽ ഉടൻ PHC-യിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Constipation and Intestinal Worm Prevention",
        "publisher": "NHM",
        "source_url": "https://nhm.gov.in/illness/constipation-deworming",
        "license_note": "Original summary of NHM digestive & National Deworming Day guidance.",
        "category": "digestive",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Constipation and Intestinal Worm Prevention",
                "Prevent constipation by drinking plenty of safe water, eating fibre-rich fruits, green leafy vegetables, whole millets, and walking daily. To prevent intestinal worms, wash hands with soap before meals and after toilet use, wear footwear outdoors, wash raw produce thoroughly, and participate in ASHA/school deworming drives.",
            ),
            "hi-IN": (
                "कब्ज और पेट के कीड़ों (कृमि) से बचाव",
                "कब्ज से बचने के लिए पर्याप्त पानी पिएं, हरी सब्जियां, फल और साबुत अनाज खाएं तथा रोज टहलें। पेट के कीड़ों से बचाव के लिए साबुन से हाथ धोएं, बाहर चप्पल पहनें और आशा/स्कूल कृमि मुक्ति कार्यक्रम में भाग लें।",
            ),
            "kn-IN": (
                "ಮಲಬದ್ಧತೆ ಮತ್ತು ಜಂತುಹುಳು ತಡೆಗಟ್ಟುವಿಕೆ",
                "ಮಲಬದ್ಧತೆ ತಡೆಯಲು ಸಾಕಷ್ಟು ನೀರು ಕುಡಿಯಿರಿ, ಹಸಿರು ತರಕಾರಿ, ಹಣ್ಣು ಮತ್ತು ನಾರಿನಂಶವಿರುವ ಆಹಾರ ಸೇವಿಸಿ, ಪ್ರತಿದಿನ ನಡೆಯಿರಿ. ಜಂತುಹುಳು ತಡೆಯಲು ಊಟಕ್ಕೂ ಮೊದಲು ಸಾಬೂನಿನಿಂದ ಕೈ ತೊಳೆಯಿರಿ ಮತ್ತು ಪಾದರಕ್ಷೆ ಧರಿಸಿ.",
            ),
            "ta-IN": (
                "மலச்சிக்கல் மற்றும் குடற்புழு தடுப்பு",
                "மலச்சிக்கலைத் தவிர்க்க நிறைய தண்ணீர் குடித்து நார்ச்சத்துள்ள காய்கறிகள், பழங்கள் உண்டு தினமும் நடக்கவும். குடற்புழுவைத் தடுக்க சோப்பு போட்டு கை கழுவி வெளியில் செருப்பு அணியவும்.",
            ),
            "te-IN": (
                "మలబద్ధకం మరియు కడుపులో నులిపురుగుల నివారణ",
                "మలబద్ధకం రాకుండా తగినంత నీరు త్రాగండి, ఆకుకూరలు, పండ్లు మరియు ఫైబర్ ఆహారం తీసుకోండి. నులిపురుగులను నివారించడానికి భోజనానికి ముందు సబ్బుతో చేతులు కడుక్కోండి మరియు బయట చెప్పులు ధరించండి.",
            ),
            "ml-IN": (
                "മലബന്ധവും വിരബാധ പ്രതിരോധവും",
                "മലബന്ധം ഒഴിവാക്കാൻ ധാരാളം വെള്ളം കുടിക്കുകയും പഴങ്ങളും ഇലക്കറികളും കഴിക്കുകയും ദിവസവും നടക്കുകയും ചെയ്യുക. വിരബാധ തടയാൻ സോപ്പ് ഉപയോഗിച്ച് കൈ കഴുകുകയും പുറത്ത് ചെരിപ്പ് ധരിക്കുകയും ചെയ്യുക.",
            ),
        },
    },
    {
        "title": "Skin Rashes, Fungal Infections and Scabies Hygiene",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/skin/skin-infections-hygiene",
        "license_note": "Original summary of NHP India dermatology hygiene guidance.",
        "category": "skin",
        "season_tag": "monsoon",
        "translations": {
            "en-IN": (
                "Skin Rashes, Fungal Infections and Scabies Hygiene",
                "Keep skin folds dry and clean, wear loose cotton clothing, never share towels, combs, or bedding, and wash clothes in hot water. Do not apply random over-the-counter steroid creams on ringworm or rashes, as steroids worsen fungal infections. Consult a PHC doctor for accurate antifungal or anti-scabies treatment.",
            ),
            "hi-IN": (
                "चर्म रोग, दाद (फंगल संक्रमण) और खुजली की देखभाल",
                "त्वचा को सूखा और साफ रखें, ढीले सूती कपड़े पहनें और तौलिया या बिस्तर साझा न करें। दाद या खुजली पर बिना डॉक्टर की सलाह के स्टेरॉयड क्रीम न लगाएं क्योंकि इससे फंगल संक्रमण बढ़ता है। सही इलाज के लिए PHC डॉक्टर से मिलें।",
            ),
            "kn-IN": (
                "ಚರ್ಮದ ದದ್ದು, ಹುಳುಕಡ್ಡಿ (ಫಂಗಲ್) ಮತ್ತು ತುರಿಕೆ ಆರೈಕೆ",
                "ಚರ್ಮವನ್ನು ಒಣಗಿಸಿ ಸ್ವಚ್ಛವಾಗಿಡಿ, ಸಡಿಲ ಹತ್ತಿ ಬಟ್ಟೆ ಧರಿಸಿ ಮತ್ತು ಟವೆಲ್‌ಗಳನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಹುಳುಕಡ್ಡಿ ಅಥವಾ ದದ್ದುಗಳಿಗೆ ವೈದ್ಯರ ಸಲಹೆಯಿಲ್ಲದೆ ಸ್ಟೀರಾಯ್ಡ್ ಕ್ರೀಮ್ ಹಚ್ಚಬೇಡಿ; ಇದು ಸೋಂಕನ್ನು ಹೆಚ್ಚಿಸುತ್ತದೆ. PHC ವೈದ್ಯರಿಂದ ಚಿಕಿತ್ಸೆ ಪಡೆಯಿರಿ.",
            ),
            "ta-IN": (
                "தோல் தடிப்பு, பூஞ்சை (படர்தாமரை) மற்றும் சிரங்கு பராமரிப்பு",
                "தோலை உலர்வாகவும் சுத்தமாகவும் வைத்திருங்கள்; பருத்தி ஆடை அணியுங்கள். மருத்துவர் ஆலோசனையின்றி ஸ்டீராய்டு க்ரீம்களைப் பயன்படுத்த வேண்டாம், அது பூஞ்சை தொற்றை அதிகப்படுத்தும். PHC மருத்துவரிடம் சிகிச்சை பெறவும்.",
            ),
            "te-IN": (
                "చర్మపు దద్దుర్లు, ఫంగల్ ఇన్ఫెక్షన్ మరియు గజ్జి సంరక్షణ",
                "చర్మాన్ని పొడిగా మరియు శుభ్రంగా ఉంచండి, వదులైన కాటన్ బట్టలు ధరించండి. డాక్టర్ సలహా లేకుండా తామరపై స్టెరాయిడ్ క్రీమ్‌లు రాయకండి, అవి ఫంగల్ ఇన్ఫెక్షన్‌ను పెంచుతాయి. సరైన చికిత్స కోసం PHC డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "ചർമ്മരോഗങ്ങൾ, ഫംഗസ് അണുബാധ, ചൊറിച്ചിൽ പരിചരണം",
                "ചർമ്മം വരണ്ടതും വൃത്തിയുള്ളതുമായി സൂക്ഷിക്കുക, അയഞ്ഞ കോട്ടൺ വസ്ത്രങ്ങൾ ധരിക്കുക. ഡോക്ടറുടെ നിർദ്ദേശമില്ലാതെ സ്റ്റിറോയിഡ് ക്രീമുകൾ പുരട്ടരുത്; ഇത് ഫംഗസ് ബാധ വർദ്ധിപ്പിക്കും. കൃത്യമായ ചികിത്സയ്ക്കായി PHC ഡോക്ടറെ സമീപിക്കുക.",
            ),
        },
    },
    {
        "title": "Leg Pain, Muscle Cramps, Joint and Back Pain Care",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/musculoskeletal-conditions",
        "license_note": "Original summary of WHO musculoskeletal care guidance.",
        "category": "musculoskeletal",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Leg Pain, Muscle Cramps, Joint and Back Pain Care",
                "For mild leg pain, muscle cramps, knee, neck, or back pain: rest the painful limb, elevate legs when resting, stay well hydrated, do gentle stretching after warm compresses (or wrapped cold packs for a fresh ankle/leg sprain), and avoid daily unsupervised painkillers (kidney/stomach risk). Visit a doctor urgently for sudden one-sided calf swelling/redness/warmth, inability to walk, numbness, or fever.",
            ),
            "hi-IN": (
                "पैर दर्द, मांसपेशियों में ऐंठन, जोड़ों और कमर दर्द की देखभाल",
                "पैर दर्द, पिंडली की ऐंठन, घुटने, गर्दन या कमर दर्द में आराम करें, पैर को थोड़ा ऊंचा रखें, पर्याप्त पानी पिएं और हल्की सिकाई व स्ट्रेचिंग करें (ताजी मोच में ठंडी सिकाई करें)। बिना डॉक्टर की सलाह के रोज दर्द की गोलियां न खाएं। पैर में अचानक एक तरफ सूजन, लालिमा, सुन्नपन या चलने में असमर्थता होने पर तुरंत डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಕಾಲು ನೋವು, ಸ್ನಾಯು ಸೆಳೆತ, ಕೀಲು ಮತ್ತು ಬೆನ್ನು ನೋವು ಆರೈಕೆ",
                "ಕಾಲು ನೋವು, ಮೀನಖಂಡ ಸೆಳೆತ, ಮೊಣಕಾಲು, ಕತ್ತು ಅಥವಾ ಬೆನ್ನು ನೋವಿಗೆ ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ, ಕಾಲುಗಳನ್ನು ಸ್ವಲ್ಪ ಎತ್ತರದಲ್ಲಿಡಿ, ಸಾಕಷ್ಟು ನೀರು ಕುಡಿಯಿರಿ ಮತ್ತು ಸೌಮ್ಯ ಶಾಖ/ಸ್ಟ್ರೆಚಿಂಗ್ ಮಾಡಿ. ವೈದ್ಯರ ಸಲಹೆಯಿಲ್ಲದೆ ದೀರ್ಘಕಾಲ ನೋವು ನಿವಾರಕ ಮಾತ್ರೆ ಸೇವಿಸಬೇಡಿ. ಕಾಲಿನಲ್ಲಿ ಹಠಾತ್ ಊತ, ಕೆಂಪಾಗುವಿಕೆ ಅಥವಾ ಮರಗಟ್ಟುವಿಕೆ ಇದ್ದರೆ ತಕ್ಷಣ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "கால் வலி, தசைப்பிடிப்பு, மூட்டு மற்றும் முதுகு வலி பராமரிப்பு",
                "கால் வலி, தசைப்பிடிப்பு, முழங்கால், கழுத்து அல்லது முதுகு வலிக்கு ஓய்வெடுத்து காலை உயர்த்தி வைக்கவும், போதுமான நீர் குடித்து மென்மையான ஒத்தடம்/நீட்சி செய்யவும். தொடர்ந்து வலி நிவாரணிகள் எடுக்க வேண்டாம். திடீர் கால் வீக்கம், சிவப்பு, மரத்துப்போதல் அல்லது நடக்க முடியாவிட்டால் உடனே மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "కాలు నొప్పి, కండరాల నొప్పులు, కీళ్ల మరియు నడుము నొప్పి",
                "కాలు నొప్పి, పిక్కల పట్టేయడం, మోకాలు, మెడ లేదా నడుము నొప్పికి విశ్రాంతి తీసుకోండి, కాలును ఎత్తులో ఉంచండి, తగినంత నీరు త్రాగండి మరియు వేడి/చల్లని కాపడం పెట్టండి. డాక్టర్ సలహా లేకుండా రోజూ నొప్పి మాత్రలు వాడకండి. కాలులో అకస్మాత్తుగా వాపు, ఎరుపు లేదా తిమ్మిరి ఉంటే వెంటనే డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "കാൽ വേദന, പേശീവലിവ്, സന്ധി, നടുവേദന പരിചരണം",
                "കാൽ വേദന, പേശീവലിവ്, കാൽമുട്ട്, കഴുത്ത് അല്ലെങ്കിൽ നടുവേദനയ്ക്ക് വിശ്രമം എടുക്കുക, കാൽ അല്പം ഉയർത്തി വയ്ക്കുക, ധാരാളം വെള്ളം കുടിക്കുക. ഡോക്ടറുടെ നിർദ്ദേശമില്ലാതെ ദിവസവും വേദനസംഹാരികൾ കഴിക്കരുത്. കാലിൽ പെട്ടെന്നുള്ള നീരോ ചുവപ്പോ മരവിപ്പോ ഉണ്ടെങ്കിൽ ഉടൻ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Asthma and Chronic Respiratory Care",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/asthma",
        "license_note": "Original summary of WHO asthma awareness guidance.",
        "category": "respiratory",
        "season_tag": "winter",
        "translations": {
            "en-IN": (
                "Asthma and Chronic Respiratory Care",
                "Control asthma and chronic breathing issues by avoiding indoor chulha/biomass smoke, tobacco smoke, and heavy dust, keeping living spaces ventilated, and using doctor-prescribed inhalers correctly rather than stopping when feeling slightly better. Seek emergency hospital care immediately for severe breathlessness or bluish lips.",
            ),
            "hi-IN": (
                "दमा (अस्थमा) और सांस की पुरानी बीमारी की देखभाल",
                "अस्थमा को नियंत्रित रखने के लिए चूल्हे के धुएं, तंबाकू के धुएं और धूल से बचें, घर में हवादार माहौल रखें और डॉक्टर द्वारा बताए गए इनहेलर का नियमित सही उपयोग करें। गंभीर सांस फूलने पर तुरंत अस्पताल जाएं।",
            ),
            "kn-IN": (
                "ಅಸ್ತಮಾ ಮತ್ತು ದೀರ್ಘಕಾಲದ ಉಸಿರಾಟದ ಆರೈಕೆ",
                "ಅಸ್ತಮಾ ನಿಯಂತ್ರಿಸಲು ಒಲೆ ಹೊಗೆ, ತಂಬಾಕು ಹೊಗೆ ಮತ್ತು ಧೂಳಿನಿಂದ ದೂರವಿರಿ ಹಾಗೂ ವೈದ್ಯರು ಸೂಚಿಸಿದ ಇನ್‌ಹೇಲರ್ ಅನ್ನು ನಿಯಮಿತವಾಗಿ ಬಳಸಿ. ತೀವ್ರ ಉಸಿರಾಟದ ತೊಂದರೆ ಇದ್ದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.",
            ),
            "ta-IN": (
                "ஆஸ்துமா மற்றும் நாள்பட்ட சுவாசப் பராமரிப்பு",
                "ஆஸ்துமாவைக் கட்டுப்படுத்த அடுப்புப் புகை, புகையிலைப் புகை மற்றும் தூசியைத் தவிர்த்து மருத்துவர் பரிந்துரைத்த இன்ஹேலரைத் தொடர்ந்து பயன்படுத்தவும். கடுமையான மூச்சுத் திணறல் ஏற்பட்டால் உடனடியாக மருத்துவமனை செல்லவும்.",
            ),
            "te-IN": (
                "ఆస్తమా మరియు దీర్ఘకాలిక శ్వాసకోశ సంరక్షణ",
                "ఆస్తమాను నియంత్రించడానికి పొయ్యి పొగ, పొగాకు పొగ మరియు దుమ్ముకు దూరంగా ఉండండి మరియు డాక్టర్ సూచించిన ఇన్హేలర్‌ను క్రమంగా వాడండి. తీవ్రమైన శ్వాస ఆడకపోవడం ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.",
            ),
            "ml-IN": (
                "ആസ്ത്മയും വിട്ടുമാറാത്ത ശ്വാസകോശ പരിചരണവും",
                "അടുപ്പിൽ നിന്നുള്ള പുക, പുകയിലപ്പുക, പൊടി എന്നിവ ഒഴിവാക്കി ഡോക്ടർ നിർദ്ദേശിച്ച ഇൻഹേലർ കൃത്യമായി ഉപയോഗിക്കുക. കടുത്ത ശ്വാസതടസ്സം ഉണ്ടായാൽ ഉടൻ ആശുപത്രിയിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Tuberculosis (TB) Screening and Free NTEP Care",
        "publisher": "MoHFW",
        "source_url": "https://www.mohfw.gov.in/illness/tuberculosis-ntep",
        "license_note": "Original summary of MoHFW National TB Elimination Programme guidance.",
        "category": "infectious",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Tuberculosis (TB) Screening and Free NTEP Care",
                "If a cough lasts more than two weeks—especially with evening fever, night sweats, weight loss, or blood in sputum—get free sputum testing at your nearest PHC or Nikshay center. TB is completely curable when the full free government treatment course is completed without interruption.",
            ),
            "hi-IN": (
                "टीबी (क्षय रोग) की जांच और मुफ्त सरकारी उपचार",
                "दो सप्ताह से अधिक खांसी, शाम को बुखार, रात में पसीना या वजन घटने पर नजदीकी PHC या निक्षय केंद्र में मुफ्त बलगम जांच कराएं। पूरा मुफ्त सरकारी कोर्स बिना बीच में छोड़े पूरा करने पर टीबी पूरी तरह ठीक हो जाती है।",
            ),
            "kn-IN": (
                "ಕ್ಷಯರೋಗ (TB) ಪರೀಕ್ಷೆ ಮತ್ತು ಉಚಿತ ಸರ್ಕಾರಿ ಚಿಕಿತ್ಸೆ",
                "ಎರಡು ವಾರಕ್ಕಿಂತ ಹೆಚ್ಚು ಕೆಮ್ಮು, ಸಂಜೆ ಜ್ವರ, ರಾತ್ರಿ ಬೆವರು ಅಥವಾ ತೂಕ ಇಳಿಕೆ ಇದ್ದರೆ ಹತ್ತಿರದ PHCಯಲ್ಲಿ ಉಚಿತ ಕಫ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ. ಪೂರ್ಣ ಉಚಿತ ಸರ್ಕಾರಿ ಔಷಧಿ ಕೋರ್ಸ್ ಮುಗಿಸಿದರೆ TB ಸಂಪೂರ್ಣವಾಗಿ ಗುಣವಾಗುತ್ತದೆ.",
            ),
            "ta-IN": (
                "காசநோய் (TB) பரிசோதனை மற்றும் இலவச அரசு சிகிச்சை",
                "இரண்டு வாரங்களுக்கு மேல் இருமல், மாலை நேர காய்ச்சல் அல்லது எடை குறைவு இருந்தால் அருகிலுள்ள PHC-ல் இலவச சளி பரிசோதனை செய்யுங்கள். முழு அரசு மருந்து சிகிச்சையை முடித்தால் காசநோய் முற்றிலும் குணமாகும்.",
            ),
            "te-IN": (
                "క్షయవ్యాధి (TB) పరీక్ష మరియు ఉచిత ప్రభుత్వ చికిత్స",
                "రెండు వారాలకు పైగా దగ్గు, సాయంత్రం జ్వరం, రాత్రి చెమటలు లేదా బరువు తగ్గడం ఉంటే సమీప PHC లో ఉచిత కఫ పరీక్ష చేయించుకోండి. పూర్తి ప్రభుత్వ చికిత్స కోర్సును పూర్తి చేస్తే TB పూర్తిగా నయమవుతుంది.",
            ),
            "ml-IN": (
                "ക്ഷയരോഗ (TB) പരിശോധനയും സൗജന്യ ചികിത്സയും",
                "രണ്ടാഴ്ചയിൽ കൂടുതൽ ചുമ, വൈകുന്നേരത്തെ പനി, ഭാരം കുറയൽ എന്നിവയുണ്ടെങ്കിൽ അടുത്തുള്ള PHC-യിൽ സൗജന്യ കഫപരിശോധന നടത്തുക. മുഴുവൻ സൗജന്യ സർക്കാർ ചികിത്സയും പൂർത്തിയാക്കിയാൽ TB പൂർണ്ണമായും ഭേദമാകും.",
            ),
        },
    },
    {
        "title": "Anemia, Weakness and Iron-Rich Nutrition",
        "publisher": "NHM",
        "source_url": "https://nhm.gov.in/illness/anemia-mukt-bharat",
        "license_note": "Original summary of NHM Anemia Mukt Bharat nutrition guidance.",
        "category": "nutrition",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Anemia, Weakness and Iron-Rich Nutrition",
                "Anemia (low hemoglobin) causes tiredness, dizziness, pale eyes/palms, and shortness of breath on exertion. Eat green leafy vegetables, jaggery, millets (ragi), pulses, and vitamin C foods (amla, lemon) to boost iron absorption, avoid tea right after meals, and get hemoglobin tested at your PHC for prescribed iron-folic acid.",
            ),
            "hi-IN": (
                "एनीमिया (खून की कमी), कमजोरी और आयरन युक्त आहार",
                "एनीमिया से थकान, चक्कर आना और कमजोरी होती है। हरी पत्तेदार सब्जियां, गुड़, रागी, दालें और आंवला/नींबू खाएं, खाने के तुरंत बाद चाय न पिएं और PHC में हीमोग्लोबिन जांच कराकर डॉक्टर/ANM द्वारा दी गई आयरन गोलियां लें।",
            ),
            "kn-IN": (
                "ರಕ್ತಹೀನತೆ (ಅನಿಮಿಯಾ), ನಿತ್ರಾಣ ಮತ್ತು ಕಬ್ಬಿಣಯುಕ್ತ ಆಹಾರ",
                "ರಕ್ತಹೀನತೆ ಆಯಾಸ ಮತ್ತು ತಲೆಸುತ್ತು ಉಂಟುಮಾಡುತ್ತದೆ. ಹಸಿರು ಸೊಪ್ಪು, ರಾಗಿ, ಬೆಲ್ಲ, ಬೇಳೆಕಾಳು ಮತ್ತು ನಿಂಬೆ/ನೆಲ್ಲಿಕಾಯಿ ಸೇವಿಸಿ, ಊಟದ ತಕ್ಷಣ ಚಹಾ ಕುಡಿಯಬೇಡಿ ಹಾಗೂ PHCಯಲ್ಲಿ ಹಿಮೋಗ್ಲೋಬಿನ್ ಪರೀಕ್ಷಿಸಿ ಕಬ್ಬಿಣದ ಮಾತ್ರೆ ಪಡೆಯಿರಿ.",
            ),
            "ta-IN": (
                "இரத்த சோகை, சோர்வு மற்றும் இரும்புச்சத்து உணவு",
                "இரத்த சோகை சோர்வு மற்றும் தலைச்சுற்றலை ஏற்படுத்தும். கீரைகள், ராகி, வெல்லம், பருப்பு மற்றும் நெல்லிக்காய்/எலுமிச்சை உண்ணுங்கள்; சாப்பிட்ட உடனே தேநீர் குடிக்காமல் PHC-ல் ஹீமோகுளோபின் பரிசோதனை செய்யுங்கள்.",
            ),
            "te-IN": (
                "రక్తహీనత (అనీమియా), నీరసం మరియు ఐరన్ ఆహారం",
                "రక్తహీనత అలసట మరియు తలతిరగడానికి కారణమవుతుంది. ఆకుకూరలు, రాగులు, బెల్లం, పప్పులు మరియు ఉసిరి/నిమ్మకాయ తీసుకోండి; భోజనం వెంటనే టీ త్రాగకుండా PHC లో హిమోగ్లోబిన్ పరీక్ష చేయించుకోండి.",
            ),
            "ml-IN": (
                "വിളർച്ച (അനീമിയ), ക്ഷീണം, അയൺ സമ്പുഷ്ടമായ ഭക്ഷണം",
                "വിളർച്ച ക്ഷീണവും തലകറക്കവും ഉണ്ടാക്കുന്നു. ഇലക്കറികൾ, റാഗി, പയർവർഗ്ഗങ്ങൾ, നെല്ലിക്ക/നാരങ്ങ എന്നിവ കഴിക്കുക, ഭക്ഷണത്തിന് ഉടൻ ചായ കുടിക്കാതെ PHC-യിൽ ഹീമോഗ്ലോബിൻ പരിശോധിക്കുക.",
            ),
        },
    },
    {
        "title": "Urinary Tract Infection (UTI) and Kidney Stone Prevention",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/urology/uti-kidney-health",
        "license_note": "Original summary of NHP India urinary health guidance.",
        "category": "renal",
        "season_tag": "summer",
        "translations": {
            "en-IN": (
                "Urinary Tract Infection (UTI) and Kidney Stone Prevention",
                "Help prevent UTIs and kidney stones by drinking sufficient clean water daily, not holding urine for long periods, maintaining good genital hygiene, and moderating excessive salt intake. See a doctor promptly for burning urination, lower back/flank pain, cloudy/bloody urine, or fever.",
            ),
            "hi-IN": (
                "पेशाब में संक्रमण (UTI) और किडनी स्टोन से बचाव",
                "UTI और पथरी से बचने के लिए रोज पर्याप्त साफ पानी पिएं, पेशाब न रोकें, स्वच्छता बनाए रखें और अधिक नमक कम करें। पेशाब में जलन, कमर के निचले हिस्से में दर्द, खून या बुखार होने पर तुरंत डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಮೂತ್ರನಾಳದ ಸೋಂಕು (UTI) ಮತ್ತು ಕಿಡ್ನಿ ಕಲ್ಲು ತಡೆಗಟ್ಟುವಿಕೆ",
                "UTI ಮತ್ತು ಕಿಡ್ನಿ ಕಲ್ಲು ತಡೆಯಲು ಪ್ರತಿದಿನ ಸಾಕಷ್ಟು ಶುದ್ಧ ನೀರು ಕುಡಿಯಿರಿ, ಮೂತ್ರವನ್ನು ತಡೆಹಿಡಿಯಬೇಡಿ ಮತ್ತು ಸ್ವಚ್ಛತೆ ಪಾಲಿಸಿ. ಮೂತ್ರ ವಿಸರ್ಜನೆಯಲ್ಲಿ ಉರಿ, ಸೊಂಟ ನೋವು ಅಥವಾ ಜ್ವರ ಇದ್ದರೆ ತಕ್ಷಣ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "சிறுநீர் பாதை தொற்று (UTI) மற்றும் சிறுநீரக கல் தடுப்பு",
                "தினமும் போதிய சுத்தமான நீர் குடித்தல், சிறுநீரை அடக்காதிருத்தல் மற்றும் சுகாதாரம் பேணுதல் மூலம் UTI மற்றும் சிறுநீரக கல்லைத் தடுக்கலாம். சிறுநீர் கழிக்கும்போது எரிச்சல் அல்லது காய்ச்சல் இருந்தால் மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "మూత్ర నాళ ఇన్ఫెక్షన్ (UTI) మరియు కిడ్నీ స్టోన్స్ నివారణ",
                "తగినంత శుభ్రమైన నీరు త్రాగడం, మూత్రాన్ని ఆపకుండా ఉండటం మరియు పరిశుభ్రత పాటించడం ద్వారా UTI మరియు కిడ్నీలో రాళ్లను నివారించవచ్చు. మూత్రంలో మంట, నడుము నొప్పి లేదా జ్వరం ఉంటే వెంటనే డాక్టర్‌ను సంప్రదించండి.",
            ),
            "ml-IN": (
                "മൂത്രാശയ അണുബാധയും (UTI) വൃക്കയിലെ കല്ല് പ്രതിരോധവും",
                "ധാരാളം ശുദ്ധജലം കുടിക്കുക, മൂത്രം പിടിച്ചുവയ്ക്കാതിരിക്കുക, ശുചിത്വം പാലിക്കുക എന്നിവയിലൂടെ UTI-യും വൃക്കയിലെ കല്ലും തടയാം. മൂത്രമൊഴിക്കുമ്പോൾ എരിച്ചിലോ പനിയോ ഉണ്ടെങ്കിൽ ഉടൻ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Thyroid Awareness and Iodized Salt",
        "publisher": "ICMR",
        "source_url": "https://main.icmr.nic.in/illness/thyroid-iodine",
        "license_note": "Original summary of ICMR / NIDDCP thyroid & iodine public guidance.",
        "category": "endocrine",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Thyroid Awareness and Iodized Salt",
                "Always use properly stored iodized salt in household cooking to prevent iodine deficiency and goitre. Persistent tiredness, unexplained weight gain or loss, neck swelling, cold intolerance, or irregular periods should be checked with a simple TSH blood test and managed under medical supervision.",
            ),
            "hi-IN": (
                "थायराइड जागरूकता और आयोडीन युक्त नमक",
                "घेंघा और आयोडीन की कमी रोकने के लिए हमेशा सही ढंग से रखा आयोडीन युक्त नमक इस्तेमाल करें। लगातार थकान, अचानक वजन बढ़ना-घटना या गले में सूजन होने पर TSH रक्त जांच कराएं और डॉक्टर की सलाह से दवा लें।",
            ),
            "kn-IN": (
                "ಥೈರಾಯ್ಡ್ ಅರಿವು ಮತ್ತು ಅಯೋಡಿನ್‌ಯುಕ್ತ ಉಪ್ಪು",
                "ಅಯೋಡಿನ್ ಕೊರತೆ ತಡೆಯಲು ಯಾವಾಗಲೂ ಅಯೋಡಿನ್‌ಯುಕ್ತ ಉಪ್ಪು ಬಳಸಿ. ನಿರಂತರ ಆಯಾಸ, ತೂಕದಲ್ಲಿ ಅನಿರೀಕ್ಷಿತ ಬದಲಾವಣೆ ಅಥವಾ ಕತ್ತಿನ ಊತ ಇದ್ದರೆ TSH ರಕ್ತ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ ವೈದ್ಯರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
            ),
            "ta-IN": (
                "தைராய்டு விழிப்புணர்வு மற்றும் அயோடின் உப்பு",
                "அயோடின் குறைபாட்டைத் தடுக்க எப்போதும் அயோடின் கலந்த உப்பைப் பயன்படுத்துங்கள். தொடர் சோர்வு, திடீர் எடை மாற்றம் அல்லது கழுத்து வீக்கம் இருந்தால் TSH இரத்தப் பரிசோதனை செய்து மருத்துவ ஆலோசனை பெறவும்.",
            ),
            "te-IN": (
                "థైరాయిడ్ అవగాహన మరియు అయోడైజ్డ్ ఉప్పు",
                "అయోడిన్ లోపాన్ని నివారించడానికి ఎల్లప్పుడూ అయోడైజ్డ్ ఉప్పు వాడండి. నిరంతర అలసట, బరువులో మార్పులు లేదా గొంతు వాపు ఉంటే TSH రక్త పరీక్ష చేయించుకుని డాక్టర్ సలహా తీసుకోండి.",
            ),
            "ml-IN": (
                "തൈറോയ്ഡ് അവബോധവും അയഡൈസ്ഡ് ഉപ്പും",
                "അയഡിൻ കുറവ് തടയാൻ എപ്പോഴും അയഡൈസ്ഡ് ഉപ്പ് ഉപയോഗിക്കുക. തുടർച്ചയായ ക്ഷീണം, അകാരണമായ ഭാരമാറ്റം, അല്ലെങ്കിൽ കഴുത്തിലെ വീക്കം എന്നിവയുണ്ടെങ്കിൽ TSH രക്തപരിശോധന നടത്തി ഡോക്ടറുടെ നിർദ്ദേശം തേടുക.",
            ),
        },
    },
    {
        "title": "Typhoid, Cholera and Safe Drinking Water",
        "publisher": "NCDC",
        "source_url": "https://ncdc.mohfw.gov.in/illness/typhoid-cholera-water",
        "license_note": "Original summary of NCDC waterborne illness prevention guidance.",
        "category": "infectious",
        "season_tag": "monsoon",
        "translations": {
            "en-IN": (
                "Typhoid, Cholera and Safe Drinking Water",
                "Prevent typhoid and cholera by boiling or chlorinating drinking water, washing hands thoroughly with soap after using the toilet and before handling food, eating freshly cooked hot meals, and avoiding cut uncovered street fruit. Seek medical care promptly for prolonged step-ladder fever or severe watery diarrhea.",
            ),
            "hi-IN": (
                "टाइफाइड, हैजा और सुरक्षित पेयजल",
                "टाइफाइड और हैजा से बचने के लिए पानी उबालकर या क्लोरीन मिलाकर पिएं, साबुन से हाथ धोएं और ताजा पका गर्म भोजन करें। लगातार बढ़ते बुखार या तेज दस्त होने पर तुरंत PHC में जांच कराएं।",
            ),
            "kn-IN": (
                "ಟೈಫಾಯಿಡ್, ಕಾಲರಾ ಮತ್ತು ಸುರಕ್ಷಿತ ಕುಡಿಯುವ ನೀರು",
                "ಟೈಫಾಯಿಡ್ ಮತ್ತು ಕಾಲರಾ ತಡೆಯಲು ನೀರನ್ನು ಕುದಿಸಿ ಕುಡಿಯಿರಿ, ಸಾಬೂನಿನಿಂದ ಕೈ ತೊಳೆಯಿರಿ ಮತ್ತು ತಾಜಾ ಬಿಸಿ ಆಹಾರ ಸೇವಿಸಿ. ನಿರಂತರ ಜ್ವರ ಅಥವಾ ತೀವ್ರ ಅತಿಸಾರ ಇದ್ದರೆ ತಕ್ಷಣ PHCಗೆ ಭೇಟಿ ನೀಡಿ.",
            ),
            "ta-IN": (
                "டைபாய்டு, காலரா மற்றும் பாதுகாப்பான குடிநீர்",
                "டைபாய்டு மற்றும் காலராவைத் தடுக்க நீரைக் கொதிக்க வைத்து குடியுங்கள், சோப்பு போட்டு கை கழுவுங்கள், சூடான உணவை உண்ணுங்கள். தொடர் காய்ச்சல் அல்லது கடுமையான வயிற்றுப்போக்கிற்கு உடனே PHC செல்லவும்.",
            ),
            "te-IN": (
                "టైఫాయిడ్, కలరా మరియు సురక్షిత త్రాగునీరు",
                "టైఫాయిడ్ మరియు కలరా రాకుండా నీటిని కాచి చల్లార్చి త్రాగండి, సబ్బుతో చేతులు కడుక్కోండి మరియు తాజా వేడి ఆహారం తీసుకోండి. దీర్ఘకాలపు జ్వరం లేదా తీవ్ర విరేచనాలు ఉంటే వెంటనే PHC కి వెళ్ళండి.",
            ),
            "ml-IN": (
                "ടൈഫോയ്ഡ്, കോളറ, ശുദ്ധജല ഉപയോഗം",
                "ടൈഫോയ്ഡും കോളറയും തടയാൻ വെള്ളം തിളപ്പിച്ച് കുടിക്കുക, സോപ്പ് ഉപയോഗിച്ച് കൈ കഴുകുക, ചൂടുള്ള ഭക്ഷണം കഴിക്കുക. നീണ്ടുനിൽക്കുന്ന പനിയോ കടുത്ത വയറിളക്കമോ ഉണ്ടെങ്കിൽ ഉടൻ PHC-യിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Jaundice, Hepatitis Prevention and Liver Health",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/hepatitis-b",
        "license_note": "Original summary of WHO viral hepatitis & liver safety guidance.",
        "category": "infectious",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Jaundice, Hepatitis Prevention and Liver Health",
                "Jaundice causes yellowing of the eyes/skin, dark urine, appetite loss, and nausea. Prevent hepatitis A/E through safe boiled water and food hygiene, and prevent hepatitis B/C by using only sterile single-use needles and getting Hepatitis B vaccination. Avoid alcohol and unprescribed herbal remedies that strain the liver.",
            ),
            "hi-IN": (
                "पीलिया (जॉन्डिस), हेपेटाइटिस और लिवर की देखभाल",
                "पीलिया में आंखें पीली, पेशाब गहरा और भूख कम हो जाती है। उबला साफ पानी पीकर हेपेटाइटिस A/E से बचें तथा नई सुई और हेपेटाइटिस B टीका लगवाएं। शराब और बिना जांच की दवाएं न लें और डॉक्टर से परामर्श करें।",
            ),
            "kn-IN": (
                "ಕಾಮಾಲೆ (ಜಾಂಡೀಸ್), ಹೆಪಟೈಟಿಸ್ ಮತ್ತು ಯಕೃತ್ತಿನ ಆರೈಕೆ",
                "ಕಾಮಾಲೆಯಲ್ಲಿ ಕಣ್ಣು ಹಳದಿ, ಗಾಢ ಮೂತ್ರ ಮತ್ತು ಹಸಿವಿಲ್ಲದಂತಾಗುತ್ತದೆ. ಕುದಿಸಿದ ನೀರಿನಿಂದ ಹೆಪಟೈಟಿಸ್ A/E ತಡೆಯಿರಿ ಮತ್ತು ಹೆಪಟೈಟಿಸ್ B ಲಸಿಕೆ ಪಡೆಯಿರಿ. ಮದ್ಯಪಾನ ತಪ್ಪಿಸಿ ವೈದ್ಯರ ಚಿಕಿತ್ಸೆ ಪಡೆಯಿರಿ.",
            ),
            "ta-IN": (
                "மஞ்சள் காமாலை, ஹெபடைடிஸ் மற்றும் கல்லீரல் பாதுகாப்பு",
                "மஞ்சள் காமாலையில் கண்கள் மஞ்சளாகவும் சிறுநீர் அடர்த்தியாகவும் இருக்கும். கொதிக்க வைத்த நீர் மூலம் ஹெபடைடிஸ் A/E-ஐத் தடுக்கலாம்; ஹெபடைடிஸ் B தடுப்பூசி போட்டு மதுவைத் தவிர்த்து மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "కామెర్లు (జాండిస్), హెపటైటిస్ మరియు కాలేయ ఆరోగ్యం",
                "కామెర్లలో కళ్లు పసుపు రంగులోకి మారడం, ముదురు మూత్రం మరియు ఆకలి లేకపోవడం ఉంటాయి. కాచి చల్లార్చిన నీరు, హెపటైటిస్ B టీకా మరియు మద్యపానం మానడం ద్వారా కాలేయాన్ని కాపాడుకోండి.",
            ),
            "ml-IN": (
                "മഞ്ഞപ്പിത്തം, ഹെപ്പറ്റൈറ്റിസ് പ്രതിരോധം, കരൾ ആരോഗ്യം",
                "മഞ്ഞപ്പിത്തത്തിൽ കണ്ണുകൾ മഞ്ഞനിറമാവുകയും മൂത്രം കടുത്ത നിറത്തിലാവുകയും ചെയ്യുന്നു. തിളപ്പിച്ച വെള്ളവും ഹെപ്പറ്റൈറ്റിസ് B വാക്സിനും ഉപയോഗിച്ച് കരളിനെ സംരക്ഷിക്കുക; മദ്യപാനം ഒഴിവാക്കി ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Eye Care, Conjunctivitis and Cataract Screening",
        "publisher": "NHM",
        "source_url": "https://nhm.gov.in/illness/npcbvi-eye-care",
        "license_note": "Original summary of NHM National Programme for Control of Blindness guidance.",
        "category": "ophthalmology",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Eye Care, Conjunctivitis and Cataract Screening",
                "Avoid rubbing red or itchy eyes, wash hands often, never share eye drops or towels, and never put steroid drops or home oils into eyes. Visit your PHC or Vision Centre for pink eye (conjunctivitis), blurry distance vision, or cloudy vision in elders (free cataract evaluation is available under NPCBVI).",
            ),
            "hi-IN": (
                "आंखों की देखभाल, कंजंक्टिवाइटिस (आई फ्लू) और मोतियाबिंद",
                "लाल या खुजली वाली आंखों को न रगड़ें, तौलिया/आई-ड्रॉप साझा न करें और आंखों में घरेलू तेल या बिना सलाह के ड्रॉप न डालें। धुंधली दृष्टि या मोतियाबिंद की जांच के लिए PHC विजन सेंटर जाएं।",
            ),
            "kn-IN": (
                "ಕಣ್ಣಿನ ಆರೈಕೆ, ಕಣ್ಣು ಕೆಂಪಾಗುವಿಕೆ ಮತ್ತು ಪೊರೆ ಪರೀಕ್ಷೆ",
                "ಕೆಂಪಾದ ಕಣ್ಣುಗಳನ್ನು ಉಜ್ಜಬೇಡಿ, ಟವೆಲ್ ಅಥವಾ ಕಣ್ಣಿನ ಡ್ರಾಪ್‌ಗಳನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಕಣ್ಣು ಮಂಜಾಗುವಿಕೆ ಅಥವಾ ಕಣ್ಣಿನ ಪೊರೆ ಪರೀಕ್ಷೆಗಾಗಿ ಹತ್ತಿರದ PHC ದೃಷ್ಟಿ ಕೇಂದ್ರಕ್ಕೆ ಭೇಟಿ ನೀಡಿ.",
            ),
            "ta-IN": (
                "கண் பராமரிப்பு, கண் சிவப்பு மற்றும் கண்புரை பரிசோதனை",
                "சிவந்த கண்களைத் தேய்க்காதீர்கள், துண்டு அல்லது கண் சொட்டு மருந்தை பகிராதீர்கள். மங்கலான பார்வை அல்லது கண்புரை பரிசோதனைக்கு அருகிலுள்ள PHC கண் மையத்திற்குச் செல்லவும்.",
            ),
            "te-IN": (
                "కంటి సంరక్షణ, కళ్లకలక మరియు శుక్లాల పరీక్ష",
                "ఎర్రబడిన కళ్లను రుద్దకండి, టవల్స్ లేదా ఐ-డ్రాప్స్ పంచుకోకండి. మసక చూపు లేదా కంటి శుక్లాల ఉచిత పరీక్ష కోసం సమీప PHC విజన్ సెంటర్‌కు వెళ్ళండి.",
            ),
            "ml-IN": (
                "കണ്ണിന്റെ പരിചരണം, ചെങ്കണ്ണ്, തിമിര പരിശോധന",
                "ചുവന്ന കണ്ണുകൾ തിരുമ്മാതിരിക്കുക, ടവലുകളോ തുള്ളിമരുന്നുകളോ പങ്കിടരുത്. മങ്ങിയ കാഴ്ചയ്ക്കും തിമിര പരിശോധനയ്ക്കുമായി അടുത്തുള്ള PHC വിഷൻ സെന്റർ സന്ദർശിക്കുക.",
            ),
        },
    },
    {
        "title": "Ear Pain and Safe Ear Hygiene",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/deafness-and-hearing-loss",
        "license_note": "Original summary of WHO ear & hearing care guidance.",
        "category": "ent",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Ear Pain and Safe Ear Hygiene",
                "Never insert cotton buds, hairpins, matchsticks, or unprescribed oils into the ear canal—these injure the eardrum and cause infection. Keep ears dry after bathing. Visit a PHC doctor promptly for ear pain, pus/fluid discharge, ringing, or reduced hearing.",
            ),
            "hi-IN": (
                "कान दर्द और कान की सुरक्षित देखभाल",
                "कान में कभी भी माचिस की तीली, कॉटन बड, पिन या घरेलू तेल न डालें—इससे कान का पर्दा फट सकता है। कान में दर्द, पानी/मवाद बहने या कम सुनाई देने पर तुरंत PHC डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಕಿವಿ ನೋವು ಮತ್ತು ಸುರಕ್ಷಿತ ಕಿವಿ ಸ್ವಚ್ಛತೆ",
                "ಕಿವಿಯೊಳಗೆ ಕಡ್ಡಿ, ಪಿನ್, ಕಾಟನ್ ಬಡ್ ಅಥವಾ ಎಣ್ಣೆ ಹಾಕಬೇಡಿ—ಇದು ಕಿವಿಪೊರೆಗೆ ಹಾನಿ ಮಾಡುತ್ತದೆ. ಕಿವಿ ನೋವು, ಕೀವು ಸೋರುವಿಕೆ ಅಥವಾ ಕಿವಿ ಕೇಳಿಸದಿದ್ದರೆ ತಕ್ಷಣ PHC ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            ),
            "ta-IN": (
                "காது வலி மற்றும் பாதுகாப்பான காது பராமரிப்பு",
                "காதில் குச்சி, பின், காட்டன் பட் அல்லது எண்ணெய் ஊற்ற வேண்டாம்—அது செவிப்பறையைப் பாதிக்கும். காது வலி, சீழ் வடிதல் அல்லது காது கேளாமை இருந்தால் உடனே PHC மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "చెవి నొప్పి మరియు సురక్షిత చెవి సంరక్షణ",
                "చెవిలో పుల్లలు, పిన్నులు, కాటన్ బడ్స్ లేదా నూనెలు వేయకండి—అవి కర్ణభేరిని దెబ్బతీస్తాయి. చెవి నొప్పి, చీము కారడం లేదా వినికిడి తగ్గితే వెంటనే PHC డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "ചെവിവേദനയും സുരക്ഷിത ചെവി പരിചരണവും",
                "ചെവിക്കുള്ളിൽ കോട്ടൺ ബഡ്ഡുകളോ പിന്നുകളോ എണ്ണയോ ഒഴിക്കരുത്—അത് കർണ്ണപടത്തിന് പരിക്കേൽപ്പിക്കും. ചെവിവേദന, പഴുപ്പ് വരൽ, അല്ലെങ്കിൽ കേൾവിക്കുറവ് എന്നിവയ്ക്ക് ഉടൻ PHC ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Dental, Toothache and Oral Hygiene",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/dental/oral-health",
        "license_note": "Original summary of NHP India National Oral Health Programme guidance.",
        "category": "dental",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Dental, Toothache and Oral Hygiene",
                "Brush twice daily with fluoride toothpaste, rinse mouth after sweet foods, and avoid chewing tobacco, gutka, or betel nut. For toothache, swelling, bleeding gums, or non-healing white/red patches inside the mouth, rinse gently with warm salt water and visit a dentist or CHC dental unit.",
            ),
            "hi-IN": (
                "दांत दर्द, मसूड़ों और मुंह की स्वच्छता",
                "रोज दो बार फ्लोराइड टूथपेस्ट से ब्रश करें, मीठा खाने के बाद कुल्ला करें और तंबाकू/गुटखा न खाएं। दांत दर्द, सूजन या मुंह के अंदर न भरने वाले छाले के लिए गुनगुने नमक पानी से कुल्ला करें और डेंटिस्ट को दिखाएं।",
            ),
            "kn-IN": (
                "ಹಲ್ಲು ನೋವು ಮತ್ತು ಬಾಯಿಯ ನೈರ್ಮಲ್ಯ",
                "ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ ಫ್ಲೋರೈಡ್ ಟೂತ್‌ಪೇಸ್ಟ್‌ನಿಂದ ಹಲ್ಲುಜ್ಜಿ, ಸಿಹಿ ತಿಂದ ನಂತರ ಬಾಯಿ ಮುಕ್ಕಳಿಸಿ ಮತ್ತು ತಂಬಾಕು/ಗುಟ್ಕಾ ತ್ಯಜಿಸಿ. ಹಲ್ಲು ನೋವು, ವಸಡು ಊತ ಅಥವಾ ಬಾಯಿ ಹುಣ್ಣಿಗೆ ದಂತ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "பல் வலி மற்றும் வாய் சுகாதாரம்",
                "தினமும் இருமுறை ஃப்ளோரைடு பற்பசையால் பல் துலக்கி, புகையிலை/குட்காவைத் தவிர்க்கவும். பல் வலி, ஈறு வீக்கம் அல்லது ஆறாத வாய் புண்களுக்கு பல் மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "దంత ఆరోగ్యం, పంటి నొప్పి మరియు నోటి పరిశుభ్రత",
                "రోజుకు రెండుసార్లు ఫ్లోరైడ్ టూత్‌పేస్ట్‌తో బ్రష్ చేయండి మరియు పొగాకు/గుట్కా మానండి. పంటి నొప్పి, చిగుళ్ల వాపు లేదా నోటి పుండ్ల కోసం దంత వైద్యుడిని సంప్రదించండి.",
            ),
            "ml-IN": (
                "പല്ലുവേദനയും വായയുടെ ശുചിത്വവും",
                "ദിവസവും രണ്ടുതവണ ഫ്ലൂറൈഡ് ടൂത്ത്പേസ്റ്റ് ഉപയോഗിച്ച് പല്ല് തേക്കുക, പുകയില/ഗുഡ്ക ഒഴിവാക്കുക. പല്ലുവേദനയ്ക്കും മോണവീക്കത്തിനും ദന്തഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Heatstroke and Summer Heatwave Protection",
        "publisher": "NCDC",
        "source_url": "https://ncdc.mohfw.gov.in/illness/heatwave-heatstroke",
        "license_note": "Original summary of NCDC / NDMA heat-related illness guidance.",
        "category": "seasonal",
        "season_tag": "summer",
        "translations": {
            "en-IN": (
                "Heatstroke and Summer Heatwave Protection",
                "Avoid outdoor field work during peak afternoon sun (12 pm–3 pm), wear light cotton clothes, cover head with a damp cloth, and drink water, ORS, or buttermilk frequently even when not thirsty. Move someone with dizziness, dry hot skin, or confusion to shade, cool with wet cloths, and rush to a hospital.",
            ),
            "hi-IN": (
                "लू (हीटस्ट्रोक) और गर्मी से बचाव",
                "दोपहर 12 से 3 बजे की तेज धूप में काम से बचें, सूती हल्के कपड़े पहनें, सिर ढकें और प्यास न होने पर भी पानी, ORS या छाछ पीते रहें। चक्कर, तेज गर्म त्वचा या बेहोशी पर तुरंत छाया में ठंडा करके अस्पताल ले जाएं।",
            ),
            "kn-IN": (
                "ಬಿಸಿಲಿನ ಆಘಾತ (ಹೀಟ್‌ಸ್ಟ್ರೋಕ್) ಮತ್ತು ಬೇಸಿಗೆ ರಕ್ಷಣೆ",
                "ಮಧ್ಯಾಹ್ನ 12 ರಿಂದ 3 ರ ತೀವ್ರ ಬಿಸಿಲಿನಲ್ಲಿ ಕೆಲಸ ತಪ್ಪಿಸಿ, ಹತ್ತಿ ಬಟ್ಟೆ ಧರಿಸಿ ಮತ್ತು ನೀರು, ORS ಅಥವಾ ಮಜ್ಜಿಗೆ ಕುಡಿಯಿರಿ. ತಲೆಸುತ್ತು ಅಥವಾ ಅತಿ ಬಿಸಿ ಚರ್ಮವಿದ್ದರೆ ತಕ್ಷಣ ನೆರಳಿಗೆ ತಂದು ಒದ್ದೆ ಬಟ್ಟೆಯಿಂದ ತಂಪಾಗಿಸಿ ಆಸ್ಪತ್ರೆಗೆ ಕರೆದೊಯ್ಯಿರಿ.",
            ),
            "ta-IN": (
                "வெயில் தாக்கம் (ஹீட்ஸ்ட்ரோக்) மற்றும் கோடை பாதுகாப்பு",
                "மதியம் 12 முதல் 3 மணி வரை வெயிலில் செல்வதைத் தவிர்த்து பருத்தி ஆடை அணிந்து அடிக்கடி நீர், ORS அல்லது மோர் குடிக்கவும். தலைச்சுற்றல் அல்லது மயக்கம் ஏற்பட்டால் நிழலில் வைத்து குளிர்வித்து மருத்துவமனைக்கு அழைத்துச் செல்லவும்.",
            ),
            "te-IN": (
                "వడదెబ్బ (హీట్‌స్ట్రోక్) మరియు వేసవి రక్షణ",
                "మధ్యాహ్నం 12 నుండి 3 గంటల ఎండలో పనిని తగ్గించండి, కాటన్ బట్టలు ధరించి నీరు, ORS లేదా మజ్జిగ తరచుగా త్రాగండి. తలతిరగడం లేదా స్పృహ తప్పడం జరిగితే వెంటనే నీడలోకి తెచ్చి చల్లబరిచి ఆసుపత్రికి తీసుకెళ్లండి.",
            ),
            "ml-IN": (
                "സൂര്യാഘാതവും (ഹീറ്റ്സ്ട്രോക്ക്) വേനൽക്കാല സുരക്ഷയും",
                "ഉച്ചയ്ക്ക് 12 മുതൽ 3 വരെയുള്ള വെയിൽ ഒഴിവാക്കുക, കോട്ടൺ വസ്ത്രങ്ങൾ ധരിക്കുക, വെള്ളം, ORS അല്ലെങ്കിൽ മോര് ഇടയ്ക്കിടെ കുടിക്കുക. തലകറക്കമോ തളർച്ചയോ ഉണ്ടായാൽ തണലത്തേക്ക് മാറ്റി തണുപ്പിച്ച് ആശുപത്രിയിൽ എത്തിക്കുക.",
            ),
        },
    },
    {
        "title": "Dog Bite (Rabies), Snakebite and Burn First Aid",
        "publisher": "NCDC",
        "source_url": "https://ncdc.mohfw.gov.in/illness/rabies-snakebite-firstaid",
        "license_note": "Original summary of NCDC National Rabies & Snakebite first-aid protocol.",
        "category": "first_aid",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Dog Bite (Rabies), Snakebite and Burn First Aid",
                "For any dog or animal bite, immediately wash the wound under running water and soap for 15 minutes and go to a PHC/hospital for anti-rabies vaccination—do not apply chilli powder or herbs. For snakebite, keep the person still and rush to hospital (never tie tight tourniquets or suck the wound). Cool minor burns with clean cool water, not toothpaste or ice.",
            ),
            "hi-IN": (
                "कुत्ते का काटना (रेबीज), सांप काटना और जलने पर प्राथमिक उपचार",
                "कुत्ते के काटने पर घाव को तुरंत बहते पानी और साबुन से 15 मिनट धोएं व एंटी-रेबीज टीके के लिए PHC जाएं—मिर्च या जड़ी न लगाएं। सांप काटने पर व्यक्ति को शांत रखकर तुरंत अस्पताल ले जाएं (कसकर पट्टी न बांधें)। जलने पर ठंडा पानी डालें, टूथपेस्ट न लगाएं।",
            ),
            "kn-IN": (
                "ನಾಯಿ ಕಡಿತ (ರೇಬೀಸ್), ಹಾವು ಕಡಿತ ಮತ್ತು ಸುಟ್ಟ ಗಾಯದ ಪ್ರಥಮ ಚಿಕಿತ್ಸೆ",
                "ನಾಯಿ ಕಡಿತವಾದರೆ ಗಾಯವನ್ನು ತಕ್ಷಣ 15 ನಿಮಿಷ ಸಾಬೂನು ಮತ್ತು ಹರಿಯುವ ನೀರಿನಿಂದ ತೊಳೆದು ರೇಬೀಸ್ ಲಸಿಕೆಗೆ PHCಗೆ ಹೋಗಿ. ಹಾವು ಕಡಿತವಾದರೆ ವ್ಯಕ್ತಿಯನ್ನು ಅಲುಗಾಡಿಸದೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ಕರೆದೊಯ್ಯಿರಿ. ಸುಟ್ಟ ಗಾಯಕ್ಕೆ ಟೂತ್‌ಪೇಸ್ಟ್ ಅಲ್ಲ, ತಂಪಾದ ಶುದ್ಧ ನೀರು ಹಾಕಿ.",
            ),
            "ta-IN": (
                "நாய் கடி (ரேபிஸ்), பாம்பு கடி மற்றும் தீக்காய முதலுதவி",
                "நாய் கடித்தால் காயத்தை 15 நிமிடம் சோப்பு மற்றும் ஓடும் நீரில் கழுவி ரேபிஸ் தடுப்பூசிக்கு PHC செல்லவும். பாம்பு கடித்தால் நபரை அசைக்காமல் உடனே மருத்துவமனைக்கு அழைத்துச் செல்லவும். தீக்காயத்திற்கு குளிர்ந்த நீரை ஊற்றுங்கள், பற்பசை தடவ வேண்டாம்.",
            ),
            "te-IN": (
                "కుక్క కాటు (రేబిస్), పాము కాటు మరియు కాలిన గాయాల ప్రథమ చికిత్స",
                "కుక్క కరిస్తే గాయాన్ని 15 నిమిషాలు సబ్బు మరియు నీటితో కడిగి రేబిస్ టీకా కోసం PHC కి వెళ్ళండి. పాము కరిస్తే కదలకుండా ఉంచి వెంటనే ఆసుపత్రికి తీసుకెళ్లండి. కాలిన గాయాలపై చల్లని నీరు పోయండి, టూత్‌పేస్ట్ రాయకండి.",
            ),
            "ml-IN": (
                "നായ കടി (റേബീസ്), പാമ്പുകടി, പൊള്ളൽ പ്രഥമശുശ്രൂഷ",
                "നായ കടിച്ചാൽ മുറിവ് 15 മിനിറ്റ് സോപ്പും വെള്ളവും ഉപയോഗിച്ച് കഴുകി റേബീസ് വാക്സിനായി PHC-യിൽ പോകുക. പാമ്പുകടിയേറ്റാൽ അനക്കാതെ ഉടൻ ആശുപത്രിയിൽ എത്തിക്കുക. പൊള്ളലേറ്റാൽ തണുത്ത ശുദ്ധജലം ഒഴിക്കുക, ടൂത്ത്പേസ്റ്റ് പുരട്ടരുത്.",
            ),
        },
    },
    {
        "title": "Mental Wellness, Stress, Sleep and Tele-MANAS",
        "publisher": "MoHFW",
        "source_url": "https://www.mohfw.gov.in/illness/mental-health-telemanas",
        "license_note": "Original summary of MoHFW Tele-MANAS (14416) mental health guidance.",
        "category": "mental_health",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Mental Wellness, Stress, Sleep and Tele-MANAS",
                "Mental stress, prolonged sadness, anxiety, or sleeplessness are common health issues that respond well to support. Maintain regular sleep hours, talk with trusted family, exercise lightly, and avoid alcohol. Free, confidential 24x7 mental health counselling from Government of India Tele-MANAS is available on toll-free 14416.",
            ),
            "hi-IN": (
                "मानसिक स्वास्थ्य, तनाव, नींद और टेली-मानस (14416)",
                "मानसिक तनाव, उदासी, चिंता या नींद न आना आम स्वास्थ्य समस्याएं हैं जिनका समाधान संभव है। नियमित नींद लें, परिवार से बात करें और नशे से बचें। भारत सरकार की मुफ्त 24x7 टेली-मानस हेल्पलाइन 14416 पर गोपनीय परामर्श उपलब्ध है।",
            ),
            "kn-IN": (
                "ಮಾನಸಿಕ ಆರೋಗ್ಯ, ಒತ್ತಡ, ನಿದ್ರೆ ಮತ್ತು ಟೆಲಿ-ಮನಸ್ (14416)",
                "ಮಾನಸಿಕ ಒತ್ತಡ, ಆತಂಕ ಅಥವಾ ನಿದ್ರಾಹೀನತೆ ಚಿಕಿತ್ಸೆ ಪಡೆಯಬಹುದಾದ ಆರೋಗ್ಯ ಸಮಸ್ಯೆಗಳಾಗಿವೆ. ನಿಯಮಿತ ನಿದ್ರೆ ಮತ್ತು ಕುಟುಂಬದ ಬೆಂಬಲ ಪಡೆಯಿರಿ. ಸರ್ಕಾರದ ಉಚಿತ 24x7 ಟೆಲಿ-ಮನಸ್ ಸಹಾಯವಾಣಿ 14416ಕ್ಕೆ ಕರೆ ಮಾಡಿ ಗೌಪ್ಯ ಸಲಹೆ ಪಡೆಯಬಹುದು.",
            ),
            "ta-IN": (
                "மன நலம், மன அழுத்தம், தூக்கம் மற்றும் டெலி-மனஸ் (14416)",
                "மன அழுத்தம், கவலை அல்லது தூக்கமின்மை என்பது உதவி மூலம் சரிசெய்யக்கூடிய பொதுவான பிரச்சனைகளாகும். இலவச 24x7 அரசு மனநல ஆலோசனைக்கு டெலி-மனஸ் எண் 14416-ஐ அழைக்கலாம்.",
            ),
            "te-IN": (
                "మానసిక ఆరోగ్యం, ఒత్తిడి, నిద్ర మరియు టెలీ-మనస్ (14416)",
                "మానసిక ఒత్తిడి, ఆందోళన లేదా నిద్రలేమి తగిన సహాయంతో తగ్గించుకోగలిగే ఆరోగ్య సమస్యలు. ప్రభుత్వ ఉచిత 24x7 టెలీ-మనస్ హెల్ప్‌లైన్ 14416 ద్వారా రహస్య కౌన్సెలింగ్ పొందవచ్చు.",
            ),
            "ml-IN": (
                "മാനസികാരോഗ്യം, സമ്മർദ്ദം, ഉറക്കം, ടെലി-മനസ് (14416)",
                "മാനസിക സമ്മർദ്ദവും ഉറക്കക്കുറവും ശരിയായ പിന്തുണയിലൂടെ പരിഹരിക്കാവുന്ന ആരോഗ്യ പ്രശ്നങ്ങളാണ്. സൗജന്യ 24x7 ടെലി-മനസ് കൗൺസിലിംഗിനായി 14416 എന്ന ടോൾ-ഫ്രീ നമ്പറിൽ വിളിക്കാം.",
            ),
        },
    },
    {
        "title": "Child Immunization and Vaccination Schedule",
        "publisher": "NHM",
        "source_url": "https://nhm.gov.in/illness/universal-immunization",
        "license_note": "Original summary of NHM Universal Immunization Programme (UIP) guidance.",
        "category": "child_family",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Child Immunization and Vaccination Schedule",
                "Vaccines protect infants and children against polio, tuberculosis (BCG), diphtheria, pertussis, tetanus, hepatitis B, measles, rubella, and rotavirus diarrhea. Keep your MCP card updated and visit your ASHA/ANM on Village Health and Nutrition Day (VHND) or your PHC for free government vaccinations on schedule.",
            ),
            "hi-IN": (
                "बच्चों का टीकाकरण (यूनिवर्सल इम्यूनाइजेशन)",
                "टीके बच्चों को पोलियो, टीबी, खसरा, टिटनेस, डिप्थीरिया और हेपेटाइटिस B जैसी गंभीर बीमारियों से बचाते हैं। अपने MCP कार्ड को संभाल कर रखें और समय पर PHC या आशा/ANM के पास मुफ्त सरकारी टीके लगवाएं।",
            ),
            "kn-IN": (
                "ಮಕ್ಕಳ ಲಸಿಕಾಕರಣ ವೇಳಾಪಟ್ಟಿ (UIP)",
                "ಲಸಿಕೆಗಳು ಮಕ್ಕಳನ್ನು ಪೋಲಿಯೋ, ಕ್ಷಯ, ದಡಾರ ಮತ್ತು ಹೆಪಟೈಟಿಸ್ B ನಿಂದ ರಕ್ಷಿಸುತ್ತವೆ. ನಿಮ್ಮ MCP ಕಾರ್ಡ್ ಇಟ್ಟುಕೊಂಡು PHC ಅಥವಾ ಆಶಾ/ANM ಬಳಿ ಸಮಯಕ್ಕೆ ಸರಿಯಾಗಿ ಉಚಿತ ಸರ್ಕಾರಿ ಲಸಿಕೆ ಹಾಕಿಸಿ.",
            ),
            "ta-IN": (
                "குழந்தைகள் தடுப்பூசி அட்டவணை",
                "தடுப்பூசிகள் குழந்தைகளை போலியோ, காசநோய், தட்டம்மை மற்றும் ஹெபடைடிஸ் B ஆகியவற்றிலிருந்து பாதுகாக்கின்றன. சரியான நேரத்தில் PHC அல்லது ஆஷா/ANM மூலம் இலவச அரசு தடுப்பூசிகளைப் போடுங்கள்.",
            ),
            "te-IN": (
                "పిల్లల టీకాల షెడ్యూల్ (వ్యాక్సినేషన్)",
                "టీకాలు పిల్లలను పోలియో, క్షయ, మీజిల్స్ మరియు హెపటైటిస్ B నుండి రక్షిస్తాయి. మీ MCP కార్డుతో సమయానికి PHC లేదా ఆశా/ANM వద్ద ఉచిత ప్రభుత్వ టీకాలు వేయించండి.",
            ),
            "ml-IN": (
                "കുട്ടികളുടെ പ്രതിരോധ കുത്തിവയ്പ്പ് പട്ടിക",
                "പോളിയോ, ക്ഷയം, മീസിൽസ്, ഹെപ്പറ്റൈറ്റിസ് B എന്നിവയിൽ നിന്ന് വാക്സിനുകൾ കുട്ടികളെ സംരക്ഷിക്കുന്നു. കൃത്യസമയത്ത് PHC-യിലോ ആശാ/ANM വഴിയോ സൗജന്യ സർക്കാർ വാക്സിനുകൾ എടുക്കുക.",
            ),
        },
    },
    {
        "title": "Menstrual Hygiene and Women's Wellness (PCOS)",
        "publisher": "MoHFW",
        "source_url": "https://www.mohfw.gov.in/illness/menstrual-hygiene-pcos",
        "license_note": "Original summary of MoHFW / RKSK adolescent & women's health guidance.",
        "category": "maternal_health",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Menstrual Hygiene and Women's Wellness (PCOS)",
                "Change clean sanitary pads every 4 to 6 hours during menstruation, wash with clean water, and eat iron-rich foods. Irregular cycles, severe period pain, heavy bleeding, or symptoms of PCOS (weight changes, excess hair growth) should be evaluated by a doctor at your PHC or CHC.",
            ),
            "hi-IN": (
                "माहवारी स्वच्छता और महिला स्वास्थ्य (PCOS)",
                "माहवारी के दौरान हर 4 से 6 घंटे में साफ सैनिटरी पैड बदलें और आयरन युक्त आहार लें। अनियमित माहवारी, बहुत ज्यादा दर्द या PCOS के लक्षण होने पर PHC/CHC में महिला डॉक्टर से सलाह लें।",
            ),
            "kn-IN": (
                "ಋತುಸ್ರಾವ ನೈರ್ಮಲ್ಯ ಮತ್ತು ಮಹಿಳಾ ಆರೋಗ್ಯ (PCOS)",
                "ಋತುಸ್ರಾವದ ಸಮಯದಲ್ಲಿ ಪ್ರತಿ 4-6 ಗಂಟೆಗೊಮ್ಮೆ ಸ್ವಚ್ಛ ಸ್ಯಾನಿಟರಿ ಪ್ಯಾಡ್ ಬದಲಾಯಿಸಿ. ಅನಿಯಮಿತ ಋತುಚಕ್ರ, ತೀವ್ರ ನೋವು ಅಥವಾ PCOS ಲಕ್ಷಣಗಳಿದ್ದರೆ PHC ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            ),
            "ta-IN": (
                "மாதவிடாய் சுகாதாரம் மற்றும் பெண்கள் நலம் (PCOS)",
                "மாதவிடாயின் போது 4 முதல் 6 மணி நேரத்திற்கு ஒருமுறை சுத்தமான சானிட்டரி பேட் மாற்றவும். ஒழுங்கற்ற மாதவிடாய் அல்லது PCOS அறிகுறிகள் இருந்தால் PHC மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "రుతుక్రమ పరిశుభ్రత మరియు మహిళా ఆరోగ్యం (PCOS)",
                "రుతుక్రమ సమయంలో ప్రతి 4-6 గంటలకు ఒకసారి శుభ్రమైన శానిటరీ ప్యాడ్ మార్చండి. క్రమరహిత రుతుచక్రం లేదా PCOS లక్షణాలు ఉంటే PHC డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "ആർത്തവ ശുചിത്വവും സ്ത്രീ ആരോഗ്യവും (PCOS)",
                "ആർത്തവസമയത്ത് ഓരോ 4-6 മണിക്കൂറിലും വൃത്തിയുള്ള സാനിറ്ററി പാഡ് മാറ്റുക. ക്രമരഹിതമായ ആർത്തവമോ PCOS ലക്ഷണങ്ങളോ ഉണ്ടെങ്കിൽ PHC ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Heart Health, Cholesterol and Stroke Prevention",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)",
        "license_note": "Original summary of WHO cardiovascular disease prevention guidance.",
        "category": "chronic_care",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Heart Health, Cholesterol and Stroke Prevention",
                "Protect your heart and prevent heart attacks or strokes by quitting tobacco, limiting fried/trans-fat foods and salt, managing blood pressure and blood sugar, and walking at least 30 minutes daily. Call 112/108 immediately for chest pain, sweating, arm numbness, face drooping, or slurred speech.",
            ),
            "hi-IN": (
                "हृदय स्वास्थ्य, कोलेस्ट्रॉल और स्ट्रोक से बचाव",
                "हार्ट अटैक और स्ट्रोक से बचने के लिए तंबाकू छोड़ें, तला-भुना व अधिक नमक कम करें, बीपी-शुगर नियंत्रित रखें और रोज 30 मिनट चलें। सीने में दर्द या चेहरा टेढ़ा होने पर तुरंत 112/108 पर कॉल करें।",
            ),
            "kn-IN": (
                "ಹೃದಯ ಆರೋಗ್ಯ, ಕೊಲೆಸ್ಟ್ರಾಲ್ ಮತ್ತು ಸ್ಟ್ರೋಕ್ ತಡೆಗಟ್ಟುವಿಕೆ",
                "ತಂಬಾಕು ತ್ಯಜಿಸಿ, ಕರಿದ ಆಹಾರ ಮತ್ತು ಉಪ್ಪು ಕಡಿಮೆ ಮಾಡಿ, ಬಿಪಿ-ಶುಗರ್ ನಿಯಂತ್ರಿಸಿ ಮತ್ತು ಪ್ರತಿದಿನ 30 ನಿಮಿಷ ನಡೆಯಿರಿ. ಎದೆ ನೋವು ಅಥವಾ ಮುಖ ವಕ್ರವಾದರೆ ತಕ್ಷಣ 112/108ಕ್ಕೆ ಕರೆ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "இதய ஆரோக்கியம், கொலஸ்ட்ரால் மற்றும் பக்கவாத தடுப்பு",
                "புகையிலையைத் தவிர்த்து எண்ணெய், உப்பைக் குறைத்து பிபி-சர்க்கரையை கட்டுப்படுத்தி தினமும் 30 நிமிடம் நடக்கவும். நெஞ்சு வலி அல்லது முகம் கோணினால் உடனடியாக 112/108-ஐ அழைக்கவும்.",
            ),
            "te-IN": (
                "గుండె ఆరోగ్యం, కొలెస్ట్రాల్ మరియు పక్షవాతం నివారణ",
                "పొగాకు మానడం, వేపుళ్లు-ఉప్పు తగ్గించడం, బీపీ-షుగర్ నియంత్రణ మరియు రోజూ 30 నిమిషాల నడక ద్వారా గుండెను కాపాడుకోండి. ఛాతీ నొప్పి వస్తే వెంటనే 112/108 కు కాల్ చేయండి.",
            ),
            "ml-IN": (
                "ഹൃദയാരോഗ്യം, കൊളസ്ട്രോൾ, സ്ട്രോക്ക് പ്രതിരോധം",
                "പുകയില ഉപേക്ഷിക്കുക, എണ്ണയും ഉപ്പും കുറയ്ക്കുക, ബിപിയും ഷുഗറും നിയന്ത്രിക്കുക, ദിവസവും 30 മിനിറ്റ് നടക്കുക. നെഞ്ചുവേദന ഉണ്ടായാൽ ഉടൻ 112/108 വിളിക്കുക.",
            ),
        },
    },
    {
        "title": "Cancer Early Detection Screening and Tobacco Cessation",
        "publisher": "ICMR",
        "source_url": "https://main.icmr.nic.in/illness/cancer-early-screening",
        "license_note": "Original summary of ICMR/MoHFW NP-NCD cancer screening guidance.",
        "category": "chronic_care",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Cancer Early Detection Screening and Tobacco Cessation",
                "Many common cancers (oral, breast, cervical) are treatable when detected early. Quit all smoking and smokeless tobacco (gutka, pan masala). Visit your Ayushman Arogya Mandir / PHC for free screening if you notice non-healing mouth ulcers, unexplained lumps, unusual bleeding, or persistent weight loss.",
            ),
            "hi-IN": (
                "कैंसर की प्रारंभिक जांच और तंबाकू छोड़ना",
                "मुंह, स्तन और सर्वाइकल कैंसर का समय पर जांच से बेहतर उपचार संभव है। बीड़ी, सिगरेट और गुटखा छोड़ें। मुंह में न भरने वाला छाला या गांठ होने पर आयुष्मान आरोग्य मंदिर / PHC में मुफ्त जांच कराएं।",
            ),
            "kn-IN": (
                "ಕ್ಯಾನ್ಸರ್ ಆರಂಭಿಕ ಪತ್ತೆ ಮತ್ತು ತಂಬಾಕು ತ್ಯಜಿಸುವಿಕೆ",
                "ಬಾಯಿ, ಸ್ತನ ಮತ್ತು ಗರ್ಭಕಂಠದ ಕ್ಯಾನ್ಸರ್ ಆರಂಭಿಕ ಪತ್ತೆಯಿಂದ ಗುಣಪಡಿಸಬಹುದು. ಎಲ್ಲಾ ತಂಬಾಕು ಮತ್ತು ಗುಟ್ಕಾ ತ್ಯಜಿಸಿ ಹಾಗೂ ಮಾಯದ ಬಾಯಿ ಹುಣ್ಣು ಅಥವಾ ಗಡ್ಡೆಗಳಿದ್ದರೆ PHCಯಲ್ಲಿ ಉಚಿತ ತಪಾಸಣೆ ಮಾಡಿಸಿ.",
            ),
            "ta-IN": (
                "புற்றுநோய் ஆரம்ப கால பரிசோதனை மற்றும் புகையிலை தவிர்ப்பு",
                "வாய், மார்பகம் மற்றும் கருப்பை வாய் புற்றுநோயை ஆரம்பத்திலேயே கண்டறிந்தால் குணப்படுத்த முடியும். புகையிலை/குட்காவைத் தவிர்த்து ஆறாத புண் அல்லது கட்டி இருந்தால் PHC-ல் இலவச பரிசோதனை செய்யுங்கள்.",
            ),
            "te-IN": (
                "క్యాన్సర్ ముందస్తు పరీక్షలు మరియు పొగాకు నివారణ",
                "నోటి, రొమ్ము మరియు గర్భాశయ ముఖద్వార క్యాన్సర్‌లను ముందే గుర్తిస్తే చికిత్స సులభం. పొగాకు/గుట్కా మాని మానని పుండ్లు లేదా గడ్డలు ఉంటే PHC లో ఉచిత పరీక్ష చేయించుకోండి.",
            ),
            "ml-IN": (
                "ക്യാൻസർ നേരത്തെയുള്ള പരിശോധനയും പുകയില ഉപേക്ഷിക്കലും",
                "വായ്, സ്തനം, ഗർഭാശയഗള ക്യാൻസറുകൾ നേരത്തെ കണ്ടെത്തിയാൽ ചികിത്സിച്ചു ഭേദമാക്കാം. പുകയിലയും ഗുഡ്കയും ഉപേക്ഷിച്ച് PHC-യിൽ സൗജന്യ പരിശോധന നടത്തുക.",
            ),
        },
    },
    {
        "title": "PCOS, PCOD and Irregular Menstrual Cycle Care",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/gynaecology-and-obstetrics/polycystic-ovary-syndrome-pcos",
        "license_note": "Original summary of NHP India PCOS & hormonal wellness guidance.",
        "category": "women_health",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "PCOS, PCOD and Irregular Menstrual Cycle Care",
                "Manage PCOS/PCOD and irregular periods through balanced home-cooked meals rich in fiber and protein, avoiding sugary drinks and refined junk food, brisk walking or yoga for 30-45 minutes daily, maintaining healthy weight, and sleeping 7-8 hours. Consult a doctor or gynecologist at CHC/PHC if periods are missed for 3+ months, bleeding is very heavy, or pregnancy planning is delayed.",
            ),
            "hi-IN": (
                "पीसीओएस (PCOS/PCOD) और अनियमित माहवारी की देखभाल",
                "PCOS/PCOD में फाइबर और प्रोटीन युक्त घर का भोजन करें, मीठे पेय व तला-भुना खाना कम करें, रोज 30-45 मिनट टहलें या योग करें और पूरी नींद लें। 3 महीने से अधिक माहवारी न आने या अत्यधिक रक्तस्राव पर डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಪಿಸಿಒಎಸ್ (PCOS/PCOD) ಮತ್ತು ಅನಿಯಮಿತ ಋತುಚಕ್ರದ ಆರೈಕೆ",
                "PCOS/PCOD ನಿಯಂತ್ರಣಕ್ಕೆ ನಾರು ಮತ್ತು ಪ್ರೋಟೀನ್ ಭರಿತ ಮನೆಯ ಆಹಾರ ಸೇವಿಸಿ, ಸಕ್ಕರೆ ಪಾನೀಯ ಹಾಗೂ ಜಂಕ್ ಫುಡ್ ತಪ್ಪಿಸಿ, ದಿನಕ್ಕೆ 30-45 ನಿಮಿಷ ವೇಗದ ನಡಿಗೆ ಅಥವಾ ಯೋಗ ಮಾಡಿ. 3 ತಿಂಗಳಿಗಿಂತ ಹೆಚ್ಚು ಮುಟ್ಟು ಬಾರದಿದ್ದರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "PCOS / PCOD மற்றும் ஒழுங்கற்ற மாதவிடாய் பராமரிப்பு",
                "PCOS/PCOD-க்கு நார்ச்சத்து, புரதம் நிறைந்த வீட்டு உணவு, தினமும் 30-45 நிமிட நடைப்பயிற்சி/யோகா மற்றும் சர்க்கரை உணவுகளைக் குறைப்பது அவசியம். 3 மாதங்களுக்கு மேல் மாதவிடாய் தள்ளிப்போனால் மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "PCOS / PCOD మరియు అనియత రుతుచక్రం సంరక్షణ",
                "PCOS/PCOD నియంత్రణకు ఫైబర్, ప్రోటీన్ గల ఇంటి ఆహారం తీసుకోండి, తీపి పానీయాలు తగ్గించి రోజూ 30-45 నిమిషాలు నడక లేదా యోగా చేయండి. 3 నెలలకు పైగా రుతుక్రమం రాకపోతే డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "PCOS / PCOD, ക്രമരഹിതമായ ആർത്തവ പരിചരണം",
                "PCOS/PCOD നിയന്ത്രിക്കാൻ നാരുകളും പ്രോട്ടീനും അടങ്ങിയ ഭക്ഷണം, മധുരപാനീയങ്ങൾ ഒഴിവാക്കൽ, ദിവസവും 30-45 മിനിറ്റ് നടത്തം അല്ലെങ്കിൽ യോഗ എന്നിവ സഹായിക്കും. 3 മാസത്തിലധികം ആർത്തവം മുടങ്ങിയാൽ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Piles (Hemorrhoids) and Anal Fissure Relief",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/digestive/piles-hemorrhoids",
        "license_note": "Original summary of NHP India hemorrhoids & bowel care guidance.",
        "category": "digestive",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Piles (Hemorrhoids) and Anal Fissure Relief",
                "Relieve mild piles and fissures by softening stools naturally: drink 8-10 glasses of water daily, eat high-fiber foods (papaya, leafy greens, oats, pulses), avoid straining on the toilet, and take a warm sitz bath for 10-15 minutes twice a day. Visit a doctor promptly for persistent rectal bleeding, severe pain, lumps, or dizziness/anemia.",
            ),
            "hi-IN": (
                "बवासीर (पाइल्स) और फिशर की देखभाल",
                "बवासीर और फिशर से राहत के लिए रोज 8-10 गिलास पानी पिएं, पपीता, हरी सब्जियां व दलिया खाएं, शौच के समय जोर न लगाएं और दिन में दो बार गुनगुने पानी में सिट्ज़ बाथ (10-15 मिनट) लें। लगातार खून आने या तेज दर्द होने पर डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಮೂಲವ್ಯಾಧಿ (ಪೈಲ್ಸ್) ಮತ್ತು ಫಿಶರ್ ಆರೈಕೆ",
                "ಮೂಲವ್ಯಾಧಿ ತೊಂದರೆಗೆ ದಿನಕ್ಕೆ 8-10 ಲೋಟ ನೀರು ಕುಡಿಯಿರಿ, ಪಪ್ಪಾಯ ಮತ್ತು ಹಸಿರು ತರಕಾರಿ ಸೇವಿಸಿ, ಮಲವಿಸರ್ಜನೆಯಲ್ಲಿ ಒತ್ತಡ ಹಾಕಬೇಡಿ ಮತ್ತು ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ ಉಗುರು ಬೆಚ್ಚಗಿನ ನೀರಿನಲ್ಲಿ ಸಿಟ್ಜ್ ಬಾತ್ ಮಾಡಿ. ನಿರಂತರ ರಕ್ತಸ್ರಾವ ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "மூலம் (பைல்ஸ்) மற்றும் ஆசனவாய் வெடிப்பு பராமரிப்பு",
                "மூல நோய்க்கு தினமும் 8-10 கிளாஸ் தண்ணீர், பப்பாளி, கீரைகள் போன்ற நார்ச்சத்து உணவுகளை எடுத்துக்கொள்ளவும்; மலம் கழிக்கும்போது முக்க வேண்டாம் மற்றும் வெதுவெதுப்பான நீரில் சிட்ஸ் குளியல் எடுக்கவும். தொடர்ந்து இரத்தப்போக்கு இருந்தால் மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "మొలలు (పైల్స్) మరియు ఫిషర్ సంరక్షణ",
                "మొలల నుండి ఉపశమనానికి రోజూ 8-10 గ్లాసుల నీరు, బొప్పాయి, ఆకుకూరలు వంటి ఫైబర్ ఆహారం తీసుకోండి; మలవిసర్జన సమయంలో ఒత్తిడి చేయకండి మరియు గోరువెచ్చని నీటి సిట్జ్ బాత్ చేయండి. నిరంతర రక్తస్రావం ఉంటే డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "മൂലക്കുരു (പൈൽസ്), ഫിഷർ പരിചരണം",
                "മൂലക്കുരുവിന് ദിവസവും 8-10 ഗ്ലാസ് വെള്ളം കുടിക്കുകയും പപ്പായ, ഇലക്കറികൾ എന്നിവ കഴിക്കുകയും ചെറുചൂടുള്ള വെള്ളത്തിൽ സിറ്റ്സ് ബാത്ത് ചെയ്യുകയും ചെയ്യുക. തുടർച്ചയായ രക്തസ്രാവം ഉണ്ടെങ്കിൽ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Mouth Ulcers and Gum Care",
        "publisher": "MoHFW",
        "source_url": "https://www.mohfw.gov.in/illness/mouth-ulcer-oral-care",
        "license_note": "Original summary of MoHFW oral mucosal health guidance.",
        "category": "dental",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Mouth Ulcers and Gum Care",
                "Common mouth ulcers usually heal within 1-2 weeks. Rinse gently with warm salt water, avoid very spicy, acidic, or sharp crunchy foods, stay hydrated, and eat foods rich in vitamin B12, folate, and iron (greens, milk, curd, pulses). Quit tobacco/gutka immediately and consult a doctor or dentist if any ulcer does not heal after 2 weeks.",
            ),
            "hi-IN": (
                "मुंह के छाले और मसूड़ों की देखभाल",
                "सामान्य मुंह के छाले 1-2 सप्ताह में ठीक हो जाते हैं। गुनगुने नमक-पानी से कुल्ला करें, बहुत मसालेदार व खट्टा भोजन न करें, और विटामिन B12 व आयरन युक्त आहार लें। तंबाकू-गुटखा छोड़ें और 2 सप्ताह से ज्यादा छाला रहने पर डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಬಾಯಿ ಹುಣ್ಣು ಮತ್ತು ವಸಡು ಆರೈಕೆ",
                "ಸಾಮಾನ್ಯ ಬಾಯಿ ಹುಣ್ಣುಗಳು 1-2 ವಾರಗಳಲ್ಲಿ ಗುಣವಾಗುತ್ತವೆ. ಬೆಚ್ಚಗಿನ ಉಪ್ಪುನೀರಿನಿಂದ ಬಾಯಿ ಮುಕ್ಕಳಿಸಿ, ಹೆಚ್ಚು ಖಾರ-ಹುಳಿ ಆಹಾರ ತಪ್ಪಿಸಿ ಮತ್ತು ವಿಟಮಿನ್ ಬಿ12, ಕಬ್ಬಿಣಾಂಶದ ಆಹಾರ ಸೇವಿಸಿ. 2 ವಾರದ ನಂತರವೂ ಹುಣ್ಣು ವಾಸಿಯಾಗದಿದ್ದರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "வாய் புண் மற்றும் ஈறு பராமரிப்பு",
                "சாதாரண வாய் புண்கள் 1-2 வாரங்களில் ஆறும். வெதுவெதுப்பான உப்பு நீரில் வாய் கொப்பளித்து காரம், புளிப்பு உணவுகளைக் குறைக்கவும்; வைட்டமின் B12 மற்றும் இரும்புச்சத்து உணவு எடுத்துக்கொள்ளவும். 2 வாரங்களுக்கு மேல் புண் ஆறாவிட்டால் மருத்துவரைப் பார்க்கவும்.",
            ),
            "te-IN": (
                "నోటి పుండ్లు మరియు చిగుళ్ళ సంరక్షణ",
                "సాధారణ నోటి పుండ్లు 1-2 వారాల్లో తగ్గుతాయి. గోరువెచ్చని ఉప్పునీటితో పుక్కిలించండి, కారం-పులుపు తగ్గించి విటమిన్ B12, ఐరన్ ఆహారం తీసుకోండి. 2 వారాలకు పైగా పుండు మానకపోతే డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "വായ്പുണ്ണും മോണ പരിചരണവും",
                "സാധാരണ വായ്പുണ്ണുകൾ 1-2 ആഴ്ചയിൽ ഭേദമാകും. ചെറുചൂടുള്ള ഉപ്പുവെള്ളത്തിൽ വായ് കഴുകുക, എരിവും പുളിയും കുറയ്ക്കുക, വിറ്റാമിൻ B12 അടങ്ങിയ ഭക്ഷണം കഴിക്കുക. രണ്ടാഴ്ച കഴിഞ്ഞിട്ടും ഉണങ്ങാത്ത പുണ്ണിന് ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Hair Fall, Dandruff and Scalp Nutrition Care",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/skin/hair-fall-scalp-care",
        "license_note": "Original summary of NHP India hair & scalp wellness guidance.",
        "category": "skin",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Hair Fall, Dandruff and Scalp Nutrition Care",
                "Frequent causes of hair fall include iron deficiency, thyroid imbalance, stress, recent fever/typhoid recovery, and scalp dandruff. Eat protein, iron, and vitamin-rich foods (eggs, pulses, spinach, nuts, milk), use a gentle anti-dandruff wash 2-3 times weekly, avoid tight hairstyles or harsh heat/chemicals, and ask your PHC doctor to test hemoglobin and TSH if hair loss is heavy or patchy.",
            ),
            "hi-IN": (
                "बाल झड़ना, डैंड्रफ और स्कैल्प की देखभाल",
                "बाल झड़ने के मुख्य कारण आयरन की कमी, थायराइड, तनाव, हाल के बुखार और डैंड्रफ हो सकते हैं। प्रोटीन व आयरन युक्त आहार (दाल, पालक, दूध, मेवे) लें, हल्के एंटी-डैंड्रफ शैम्पू का प्रयोग करें और बहुत ज्यादा या चकत्तों में बाल झड़ने पर खून व थायराइड जांच कराएं।",
            ),
            "kn-IN": (
                "ಕೂದಲು ಉದುರುವಿಕೆ, ತಲೆಹೊಟ್ಟು ಮತ್ತು ಪೋಷಣಾ ಆರೈಕೆ",
                "ಕಬ್ಬಿಣದ ಕೊರತೆ, ಥೈರಾಯ್ಡ್, ಒತ್ತಡ ಮತ್ತು ತಲೆಹೊಟ್ಟು ಕೂದಲು ಉದುರಲು ಪ್ರಮುಖ ಕಾರಣಗಳಾಗಿವೆ. ಪ್ರೋಟೀನ್ ಮತ್ತು ಕಬ್ಬಿಣಾಂಶದ ಆಹಾರ ಸೇವಿಸಿ, ಸೌಮ್ಯ ಆಂಟಿ-ಡ್ಯಾಂಡ್ರಫ್ ಶಾಂಪೂ ಬಳಸಿ ಮತ್ತು ತೀವ್ರ ಕೂದಲು ಉದುರುವಿಕೆಗೆ ರಕ್ತ ಹಾಗೂ TSH ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.",
            ),
            "ta-IN": (
                "முடி உதிர்தல், பொடுகு மற்றும் தலைத்தோல் பராமரிப்பு",
                "இரும்புச்சத்து குறைபாடு, தைராய்டு, மன அழுத்தம் மற்றும் பொடுகு முடி உதிர்தலுக்கு காரணங்களாகும். புரதம், இரும்புச்சத்து உணவுகளைச் சாப்பிட்டு மென்மையான ஷாம்பு பயன்படுத்தவும்; அதிக முடி உதிர்தலுக்கு மருத்துவர் ஆலோசனை பெறவும்.",
            ),
            "te-IN": (
                "జుట్టు రాలడం, చుండ్రు మరియు పోషణ సంరక్షణ",
                "ఐరన్ లోపం, థైరాయిడ్, ఒత్తిడి మరియు చుండ్రు జుట్టు రాలడానికి కారణమవుతాయి. ప్రోటీన్, ఐరన్ గల ఆహారం తీసుకోండి మరియు అధికంగా జుట్టు రాలుతుంటే డాక్టర్‌ను కలిసి రక్త, TSH పరీక్షలు చేయించుకోండి.",
            ),
            "ml-IN": (
                "മുടി കൊഴിച്ചിൽ, താരൻ, തലയോട്ടി പരിചരണം",
                "ഇരുമ്പിന്റെ കുറവ്, തൈറോയ്ഡ്, സമ്മർദ്ദം, താരൻ എന്നിവ മുടി കൊഴിച്ചിലിന് കാരണമാകാം. പ്രോട്ടീനും ഇരുമ്പും അടങ്ങിയ ഭക്ഷണം കഴിക്കുകയും അമിത കൊഴിച്ചിലിന് ഡോക്ടറെ കണ്ട് രക്തപരിശോധന നടത്തുകയും ചെയ്യുക.",
            ),
        },
    },
    {
        "title": "Acne, Pimples and Facial Skin Care",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/skin/acne-care",
        "license_note": "Original summary of NHP India acne self-care guidance.",
        "category": "skin",
        "season_tag": "summer",
        "translations": {
            "en-IN": (
                "Acne, Pimples and Facial Skin Care",
                "Manage mild acne and pimples by washing the face gently twice daily with plain water or mild cleanser, never squeezing or picking pimples (prevents scars and infection), choosing non-greasy moisturizers, keeping pillowcases clean, and limiting sugary/deep-fried snacks. See a doctor or PHC if pimples are painful, deep, cystic, or leave scarring.",
            ),
            "hi-IN": (
                "मुंहासे (पिंपल्स) और त्वचा की देखभाल",
                "हल्के मुंहासों के लिए दिन में दो बार सादे पानी या सौम्य फेसवॉश से चेहरा धोएं, मुंहासों को फोड़ें या दबाएं नहीं, तकिए का कवर साफ रखें और तला-भुना व अधिक मीठा खाना कम करें। गहरे या दर्दनाक मुंहासों के लिए डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಮೊಡವೆ (ಪಿಂಪಲ್ಸ್) ಮತ್ತು ಚರ್ಮದ ಆರೈಕೆ",
                "ಮೊಡವೆಗಳಿಗೆ ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ ಸೌಮ್ಯ ಕ್ಲೆನ್ಸರ್‌ನಿಂದ ಮುಖ ತೊಳೆಯಿರಿ, ಮೊಡವೆಗಳನ್ನು ಒತ್ತಬೇಡಿ ಅಥವಾ ಚಿವುಟಬೇಡಿ, ತಲೆದಿಂಬಿನ ಕವರ್ ಸ್ವಚ್ಛವಾಗಿಡಿ ಹಾಗೂ ಎಣ್ಣೆಯುಕ್ತ ಆಹಾರ ಕಡಿಮೆ ಮಾಡಿ. ನೋವಿನ ಮೊಡವೆಗಳಿಗೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "முகப்பரு மற்றும் முகச் சருமப் பராமரிப்பு",
                "தினமும் இருமுறை முகத்தை மென்மையாகக் கழுவவும், முகப்பருக்களை கிள்ள வேண்டாம், தலையணை உறைகளை சுத்தமாக வைத்துக்கொண்டு அதிக சர்க்கரை-எண்ணெய் உணவுகளைக் குறைக்கவும். ஆழமான வலிமிகுந்த பருக்களுக்கு மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "మొటిమలు మరియు ముఖ చర్మ సంరక్షణ",
                "రోజుకు రెండుసార్లు సున్నితంగా ముఖం కడగండి, మొటిమలను గిల్లకండి, దిండు కవర్లు శుభ్రంగా ఉంచండి మరియు వేయించిన ఆహారం తగ్గించండి. తీవ్రమైన మొటిమలకు డాక్టర్‌ను సంప్రదించండి.",
            ),
            "ml-IN": (
                "മുഖക്കുരുവും ചർമ്മ സംരക്ഷണവും",
                "ദിവസവും രണ്ടുതവണ മുഖം മൃദുവായി കഴുകുക, മുഖക്കുരു പൊട്ടിക്കരുത്, എണ്ണയും മധുരവും കുറയ്ക്കുക. വേദനയുള്ള വലിയ മുഖക്കുരുവിന് ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Sinusitis, Blocked Nose and Allergic Rhinitis",
        "publisher": "MoHFW",
        "source_url": "https://www.mohfw.gov.in/illness/sinusitis-allergic-rhinitis",
        "license_note": "Original summary of MoHFW nasal & sinus relief guidance.",
        "category": "respiratory",
        "season_tag": "winter",
        "translations": {
            "en-IN": (
                "Sinusitis, Blocked Nose and Allergic Rhinitis",
                "Ease sinus pressure, blocked nose, and allergy sneezing with warm steam inhalation, saline nasal rinses or drops, drinking warm fluids, keeping bedrooms free from dust and smoke, and resting with the head slightly elevated. Visit a PHC doctor if facial pain, thick coloured nasal discharge, or fever lasts more than 7-10 days.",
            ),
            "hi-IN": (
                "साइनस, बंद नाक और एलर्जी राइनाइटिस",
                "साइनस और बंद नाक में भाप लें, सेलाइन नेज़ल स्प्रे/नमक-पानी से नाक साफ करें, गर्म तरल पिएं और धूल-धुएं से बचें। 7-10 दिन से अधिक चेहरे में दर्द या बुखार रहे तो PHC डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಸೈನಸ್, ಮೂಗು ಕಟ್ಟುವುದು ಮತ್ತು ಅಲರ್ಜಿ",
                "ಸೈನಸ್ ಮತ್ತು ಮೂಗು ಕಟ್ಟುವಿಕೆಗೆ ಆವಿ ತೆಗೆದುಕೊಳ್ಳಿ, ಸೆಲೈನ್ ನೇಸಲ್ ಡ್ರಾಪ್ಸ್ ಬಳಸಿ, ಬೆಚ್ಚಗಿನ ದ್ರವ ಕುಡಿಯಿರಿ ಮತ್ತು ಧೂಳು-ಹೊಗೆಯಿಂದ ದೂರವಿರಿ. 7-10 ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು ತೊಂದರೆ ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "சைனஸ், மூக்கடைப்பு மற்றும் ஒவ்வாமை சளி",
                "சைனஸ் மற்றும் மூக்கடைப்புக்கு நீராவி பிடிக்கவும், உப்பு நீர் மூக்கு சொட்டு மருந்து பயன்படுத்தவும், தூசி-புகையைத் தவிர்க்கவும். 7-10 நாட்களுக்கு மேல் முக வலி அல்லது காய்ச்சல் நீடித்தால் மருத்துவரைப் பார்க்கவும்.",
            ),
            "te-IN": (
                "సైనస్, ముక్కు దిబ్బడ మరియు అలర్జీ",
                "సైనస్ ఒత్తిడికి ఆవిరి పట్టండి, సెలైన్ నాసల్ డ్రాప్స్ వాడండి, వెచ్చని ద్రావణాలు త్రాగండి మరియు దుమ్ము-పొగకు దూరంగా ఉండండి. 7-10 రోజులకు పైగా నొప్పి ఉంటే డాక్టర్‌ను కలవండి.",
            ),
            "ml-IN": (
                "സൈനസൈറ്റിസ്, മൂക്കടപ്പ്, അലർജി",
                "സൈനസ് വേദനയ്ക്കും മൂക്കടപ്പിനും ആവി പിടിക്കുകയും സലൈൻ നേസൽ ഡ്രോപ്പ് ഉപയോഗിക്കുകയും പൊടിയിൽ നിന്ന് വിട്ടുനിൽക്കുകയും ചെയ്യുക. ഒരാഴ്ചയിൽ കൂടുതൽ വേദന തുടർന്നാൽ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Tonsillitis and Swollen Throat Glands",
        "publisher": "NHP_India",
        "source_url": "https://www.nhp.gov.in/disease/ent/tonsillitis",
        "license_note": "Original summary of NHP India tonsillitis & throat infection guidance.",
        "category": "respiratory",
        "season_tag": "winter",
        "translations": {
            "en-IN": (
                "Tonsillitis and Swollen Throat Glands",
                "For sore swallowing and swollen tonsils: rest, drink warm liquids, eat soft soothing foods, and gargle with warm salt water 3-4 times daily. Do not buy over-the-counter antibiotics without medical examination; visit a doctor if there is high fever, white patches on tonsils, severe swallowing pain, or neck swelling.",
            ),
            "hi-IN": (
                "टॉन्सिलाइटिस और गले की सूजन",
                "गले में सूजन और निगलने में दर्द होने पर आराम करें, गुनगुना पानी व नरम भोजन लें और दिन में 3-4 बार नमक-पानी से गरारे करें। बिना जांच एंटीबायोटिक न लें; तेज बुखार या टॉन्सिल पर सफेद धब्बे होने पर डॉक्टर को दिखाएं।",
            ),
            "kn-IN": (
                "ಟಾನ್ಸಿಲೈಟಿಸ್ ಮತ್ತು ಗಂಟಲು ಊತ",
                "ನುಂಗಲು ನೋವು ಮತ್ತು ಟಾನ್ಸಿಲ್ ಊತಕ್ಕೆ ವಿಶ್ರಾಂತಿ, ಬೆಚ್ಚಗಿನ ದ್ರವ ಮತ್ತು ಮೃದು ಆಹಾರ ಸೇವಿಸಿ ಹಾಗೂ ದಿನಕ್ಕೆ 3-4 ಬಾರಿ ಉಪ್ಪುನೀರಿನ ಗಾರ್ಗಲ್ ಮಾಡಿ. ತೀವ್ರ ಜ್ವರ ಅಥವಾ ಬಿಳಿ ಚುಕ್ಕೆಗಳಿದ್ದರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.",
            ),
            "ta-IN": (
                "டான்சில் வீக்கம் மற்றும் தொண்டை வலி",
                "விழுங்குவதில் வலிக்கு ஓய்வு, வெதுவெதுப்பான பானங்கள், மென்மையான உணவு மற்றும் உப்பு நீர் கொப்பளித்தல் உதவும். அதிக காய்ச்சல் அல்லது டான்சிலில் வெள்ளை புள்ளிகள் இருந்தால் மருத்துவரை அணுகவும்.",
            ),
            "te-IN": (
                "టాన్సిల్స్ వాపు మరియు గొంతు నొప్పి",
                "మింగడంలో నొప్పికి విశ్రాంతి, గోరువెచ్చని ద్రావణాలు, మృదువైన ఆహారం తీసుకొని ఉప్పునీటితో గార్గ్లింగ్ చేయండి. అధిక జ్వరం లేదా తెల్లటి మచ్చలు ఉంటే డాక్టర్‌ను సంప్రదించండి.",
            ),
            "ml-IN": (
                "ടോൺസിലൈറ്റിസും തൊണ്ടയിലെ നീരും",
                "വിഴുങ്ങാൻ വേദനയുണ്ടെങ്കിൽ വിശ്രമം, ചൂടുള്ള പാനീയങ്ങൾ, ഉപ്പുവെള്ളം കവിൾക്കൊള്ളൽ എന്നിവ ചെയ്യുക. കടുത്ത പനിയോ വെള്ള പാടുകളോ ഉണ്ടെങ്കിൽ ഡോക്ടറെ കാണുക.",
            ),
        },
    },
    {
        "title": "Chest Infection, Bronchitis and Pneumonia Awareness",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/pneumonia",
        "license_note": "Original summary of WHO respiratory infection & child danger-sign guidance.",
        "category": "respiratory",
        "season_tag": "winter",
        "translations": {
            "en-IN": (
                "Chest Infection, Bronchitis and Pneumonia Awareness",
                "Deep chest cough with thick mucus, wheezing, or fever may be acute bronchitis or pneumonia. Keep warm, drink plenty of fluids, avoid cooking smoke and tobacco smoke completely, and seek immediate medical assessment at a PHC/hospital—especially for young children or elderly adults showing fast breathing, chest indrawing, or high fever.",
            ),
            "hi-IN": (
                "छाती में संक्रमण, ब्रोंकाइटिस और निमोनिया की पहचान",
                "गाढ़े बलगम वाली खांसी, घरघराहट और बुखार ब्रोंकाइटिस या निमोनिया हो सकते हैं। तरल पदार्थ लें, धुएं से बचें और बच्चों या बुजुर्गों में तेज सांस या पसली चलने पर तुरंत PHC/अस्पताल जाएं।",
            ),
            "kn-IN": (
                "ಎದೆ ಸೋಂಕು, ಬ್ರಾಂಕೈಟಿಸ್ ಮತ್ತು ನ್ಯುಮೋನಿಯಾ ಜಾಗೃತಿ",
                "ಗಟ್ಟಿಯಾದ ಕಫ, ಉಬ್ಬಸ ಮತ್ತು ಜ್ವರ ಇದ್ದರೆ ಬ್ರಾಂಕೈಟಿಸ್ ಅಥವಾ ನ್ಯುಮೋನಿಯಾ ಆಗಿರಬಹುದು. ಸಾಕಷ್ಟು ನೀರು ಕುಡಿಯಿರಿ, ಹೊಗೆಯಿಂದ ದೂರವಿರಿ ಮತ್ತು ಮಕ್ಕಳು ಅಥವಾ ಹಿರಿಯರಲ್ಲಿ ವೇಗದ ಉಸಿರಾಟ ಕಂಡರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.",
            ),
            "ta-IN": (
                "மார்பு சளி, மூச்சுக்குழாய் அழற்சி மற்றும் நிமோனியா",
                "அடர்ந்த சளி, இளைப்பு, காய்ச்சல் இருந்தால் மருத்துவர் பரிசோதனை அவசியம். புகையிலிருந்து விலகி நிற்கவும்; குழந்தைகளுக்கு வேகமான மூச்சு இருந்தால் உடனடியாக மருத்துவமனைக்குச் செல்லவும்.",
            ),
            "te-IN": (
                "ఛాతీ ఇన్ఫెక్షన్, బ్రాంకైటిస్ మరియు న్యుమోనియా",
                "మందపాటి కఫం, గురక, జ్వరం ఉంటే బ్రాంకైటిస్ లేదా న్యుమోనియా కావచ్చు. ద్రావణాలు త్రాగండి, పొగకు దూరంగా ఉండండి మరియు పిల్లల్లో వేగవంతమైన శ్వాస ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.",
            ),
            "ml-IN": (
                "നെഞ്ചിലെ അണുബാധ, ബ്രോങ്കൈറ്റിസ്, ന്യുമോണിയ",
                "കട്ടിയായ കഫം, ശ്വാസംമുട്ടൽ, പനി എന്നിവയുണ്ടെങ്കിൽ ഡോക്ടറെ കാണണം. പുക ഒഴിവാക്കുക; കുട്ടികളിൽ വേഗത്തിലുള്ള ശ്വാസോച്ഛ്വാസം കണ്ടാൽ ഉടൻ ആശുപത്രിയിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Vertigo, Spinning Dizziness and Balance Care",
        "publisher": "WHO",
        "source_url": "https://www.who.int/health-topics/deafness-and-hearing-loss",
        "license_note": "Original public-health safety summary for vertigo & fall prevention.",
        "category": "neurology",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Vertigo, Spinning Dizziness and Balance Care",
                "If the room feels like it is spinning (vertigo): sit or lie down immediately to avoid falls, keep eyes still on a fixed point, stay hydrated, and stand up slowly from bed. Avoid driving or climbing ladders during dizziness. Seek urgent hospital care if vertigo comes with sudden weakness, slurred speech, double vision, chest pain, or hearing loss.",
            ),
            "hi-IN": (
                "वर्टिगो (चक्कर आना) और संतुलन की देखभाल",
                "अगर सिर घूमने (वर्टिगो) जैसा लगे तो गिरने से बचने के लिए तुरंत बैठ या लेट जाएं, पानी पिएं और बिस्तर से धीरे उठें। चक्कर में गाड़ी न चलाएं। कमजोरी, बोलने में दिक्कत या दोहरी दृष्टि हो तो तुरंत अस्पताल जाएं।",
            ),
            "kn-IN": (
                "ತಲೆ ಸುತ್ತು (ವರ್ಟಿಗೋ) ಮತ್ತು ಸಮತೋಲನ ಆರೈಕೆ",
                "ಸುತ್ತಲೂ ತಿರುಗುತ್ತಿರುವಂತೆ ಅನಿಸಿದರೆ ಬೀಳದಂತೆ ತಕ್ಷಣ ಕುಳಿತುಕೊಳ್ಳಿ ಅಥವಾ ಮಲಗಿ, ಸಾಕಷ್ಟು ನೀರು ಕುಡಿಯಿರಿ ಮತ್ತು ಹಾಸಿಗೆಯಿಂದ ನಿಧಾನವಾಗಿ ಎದ್ದೇಳಿ. ವಾಹನ ಚಾಲನೆ ಮಾಡಬೇಡಿ; ಮಾತು ತೊದಲುವುದು ಅಥವಾ ದೌರ್ಬಲ್ಯ ಇದ್ದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.",
            ),
            "ta-IN": (
                "தலைசுற்றல் (வெர்டிகோ) மற்றும் சமநிலை பராமரிப்பு",
                "சுற்றுவது போன்ற தலைசுற்றல் ஏற்பட்டால் உடனடியாக உட்காரவும் அல்லது படுக்கவும், தண்ணீர் குடிக்கவும், படுக்கையில் இருந்து மெதுவாக எழவும். பேச்சு குளறல் அல்லது ஒரு பக்க பலவீனம் இருந்தால் உடனே மருத்துவமனை செல்லவும்.",
            ),
            "te-IN": (
                "తలతిరగడం (వెర్టిగో) మరియు సమతుల్యత సంరక్షణ",
                "చుట్టూ తిరుగుతున్నట్లు అనిపిస్తే పడిపోకుండా వెంటనే కూర్చోండి లేదా పడుకోండి, నీరు త్రాగండి మరియు మంచం నుండి నెమ్మదిగా లేవండి. బలహీనత లేదా మాట తడబాటు ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.",
            ),
            "ml-IN": (
                "വെർട്ടിഗോ (തലകറക്കം) പരിചരണവും സുരക്ഷയും",
                "ചുറ്റും കറങ്ങുന്നതുപോലെ തോന്നിയാൽ വീഴാതിരിക്കാൻ ഉടൻ ഇരിക്കുകയോ കിടക്കുകയോ ചെയ്യുക, വെള്ളം കുടിക്കുക, പതുക്കെ എഴുന്നേൽക്കുക. സംസാരത്തിൽ അവ്യക്തതയോ ബലഹീനതയോ ഉണ്ടെങ്കിൽ ഉടൻ ആശുപത്രിയിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Chickenpox, Measles and Viral Blister Isolation Care",
        "publisher": "NCDC",
        "source_url": "https://ncdc.mohfw.gov.in/viral-rash-isolation",
        "license_note": "Original summary of NCDC home isolation & hygiene care for viral rash.",
        "category": "seasonal",
        "season_tag": "summer",
        "translations": {
            "en-IN": (
                "Chickenpox, Measles and Viral Blister Isolation Care",
                "For chickenpox or measles: keep the patient in a clean ventilated room away from pregnant women, newborns, and weak adults until all blisters crust over. Keep nails trimmed, avoid scratching blisters, maintain hydration and soft nutritious food, and sponge gently with lukewarm water. Never give aspirin to children with viral fever. Visit PHC if fever stays high, breathing speeds up, or blisters ooze pus.",
            ),
            "hi-IN": (
                "चिकनपॉक्स, खसरा और वायरल दानों की देखभाल",
                "चिकनपॉक्स या खसरे में मरीज को हवादार अलग कमरे में रखें और गर्भवती महिलाओं व शिशुओं से दूर रखें। नाखून छोटे रखें, दाने न खुजाएं, पानी व हल्का पौष्टिक भोजन दें। बच्चों को कभी एस्पिरिन न दें; तेज बुखार या सांस की समस्या पर PHC जाएं।",
            ),
            "kn-IN": (
                "ಚಿಕನ್ ಪಾಕ್ಸ್, ದಡಾರ ಮತ್ತು ವೈರಲ್ ಗುಳ್ಳೆಗಳ ಆರೈಕೆ",
                "ಚಿಕನ್ ಪಾಕ್ಸ್ ಅಥವಾ ದಡಾರದಲ್ಲಿ ಗರ್ಭಿಣಿಯರು ಮತ್ತು ಶಿಶುಗಳಿಂದ ಪ್ರತ್ಯೇಕಿಸಿ ಗಾಳಿಯಾಡುವ ಕೋಣೆಯಲ್ಲಿ ಇಡಿ. ಉಗುರು ಕತ್ತರಿಸಿ, ಗುಳ್ಳೆಗಳನ್ನು ಕೆರೆಯಬೇಡಿ, ಸಾಕಷ್ಟು ದ್ರವ ಆಹಾರ ನೀಡಿ. ತೀವ್ರ ಜ್ವರ ಅಥವಾ ಕೀವು ಕಂಡರೆ PHCಗೆ ಭೇಟಿ ನೀಡಿ.",
            ),
            "ta-IN": (
                "சின்னம்மை, தட்டம்மை மற்றும் வைரஸ் கொப்புளப் பராமரிப்பு",
                "சின்னம்மை அல்லது தட்டம்மைக்கு கர்ப்பிணிகள், கைக்குழந்தைகளிடமிருந்து தனிமைப்படுத்தி காற்றோட்டமான அறையில் ஓய்வெடுக்கச் செய்யவும். கொப்புளங்களை சொறிய வேண்டாம், நீர்ச்சத்து அதிகம் கொடுக்கவும். அதிக காய்ச்சல் இருந்தால் PHC செல்லவும்.",
            ),
            "te-IN": (
                "ఆటలమ్మ (చికెన్‌పాక్స్), తట్టు మరియు బొబ్బల సంరక్షణ",
                "ఆటలమ్మ లేదా తట్టు వచ్చినప్పుడు గర్భిణీలు, పసిపిల్లలకు దూరంగా గాలి వచ్చే గదిలో ఉంచండి. బొబ్బలను గోకవద్దు, ద్రావణాలు మరియు తేలికపాటి ఆహారం ఇవ్వండి. అధిక జ్వరం ఉంటే PHC కి వెళ్ళండి.",
            ),
            "ml-IN": (
                "ചിക്കൻപോക്സ്, അഞ്ചാംപനി പരിചരണവും ഐസൊലേഷനും",
                "ചിക്കൻപോക്സ് അല്ലെങ്കിൽ അഞ്ചാംപനി ബാധിച്ചവരെ ഗർഭിണികളിൽ നിന്നും കുഞ്ഞുങ്ങളിൽ നിന്നും അകറ്റി വായുസഞ്ചാരമുള്ള മുറിയിൽ പരിചരിക്കുക. കുമിളകൾ ചൊറിയരുത്, ധാരാളം വെള്ളം കുടിക്കുക. കടുത്ത പനിയുണ്ടെങ്കിൽ PHC-യിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "Sciatica, Nerve Tingling and Lower Back Care",
        "publisher": "WHO",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/low-back-pain",
        "license_note": "Original summary of WHO low back pain & sciatica self-care guidance.",
        "category": "musculoskeletal",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "Sciatica, Nerve Tingling and Lower Back Care",
                "Sciatica causes shooting pain, burning, or tingling from the lower back down one buttock or leg. Avoid prolonged bed rest; take short gentle walks, sleep on a firm supportive surface with a pillow under or between knees, avoid bending or lifting heavy weights, and use warm compresses. Seek urgent hospital care if there is sudden leg weakness, foot drop, numbness in the groin, or trouble controlling urine/stool.",
            ),
            "hi-IN": (
                "सियाटिका (नस का दर्द) और कमर दर्द की देखभाल",
                "सियाटिका में कमर से एक पैर तक झनझनाहट या चुभन जैसा दर्द जाता है। लगातार बिस्तर पर न लेटें, हल्की सैर करें, भारी वजन न उठाएं और सिकाई करें। पैर सुन्न होने या पेशाब-शौच पर नियंत्रण खोने पर तुरंत अस्पताल जाएं।",
            ),
            "kn-IN": (
                "ಸಯಾಟಿಕಾ (ನರ ನೋವು) ಮತ್ತು ಸೊಂಟ ನೋವು ಆರೈಕೆ",
                "ಸಯಾಟಿಕಾದಲ್ಲಿ ಬೆನ್ನಿನಿಂದ ಕಾಲಿನವರೆಗೆ ಜುಮ್ಮೆನಿಸುವ ಅಥವಾ ಚುಚ್ಚುವ ನೋವು ಬರುತ್ತದೆ. ಹೆಚ್ಚು ಭಾರ ಎತ್ತಬೇಡಿ, ಸಣ್ಣ ನಡಿಗೆ ಮಾಡಿ ಮತ್ತು ಬೆಚ್ಚಗಿನ ಶಾಖ ಕೊಡಿ. ಕಾಲು ಜೋಮು ಹಿಡಿಯುವುದು ಅಥವಾ ಮೂತ್ರ ನಿಯಂತ್ರಣ ತಪ್ಪಿದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.",
            ),
            "ta-IN": (
                "சயாட்டிகா (நரம்பு வலி) மற்றும் இடுப்பு வலி பராமரிப்பு",
                "சயாட்டிகா வலியில் முதுகில் இருந்து கால் வரை கூச்சம் அல்லது வலி பரவும். கனமான பொருட்களைத் தூக்காமல் மென்மையான நடைப்பயிற்சி மற்றும் வெப்ப ஒத்தடம் கொடுக்கவும். கால் மரத்துப்போதல் இருந்தால் உடனே மருத்துவமனை செல்லவும்.",
            ),
            "te-IN": (
                "సయాటికా (నరాల నొప్పి) మరియు నడుము సంరక్షణ",
                "సయాటికాలో నడుము నుండి కాలి వరకు తిమ్మిరి లేదా నొప్పి వస్తుంది. బరువులు ఎత్తకండి, తేలికపాటి నడక మరియు వెచ్చని కాపడం పెట్టండి. కాలు బలహీనత లేదా మొద్దుబారడం ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.",
            ),
            "ml-IN": (
                "സയാറ്റിക്ക (നാഡീവേദന), നടുവേദന പരിചരണം",
                "സയാറ്റിക്കയിൽ നടുവിൽ നിന്ന് കാലിലേക്ക് വേദനയോ തരിപ്പോ ഉണ്ടാകാം. ഭാരം ഉയർത്താതെ ചെറിയ നടത്തവും ചൂടുവെള്ളം പിടിക്കലും ചെയ്യുക. കാലിന് ബലഹീനതയോ മരവിപ്പോ ഉണ്ടെങ്കിൽ ഉടൻ ആശുപത്രിയിൽ പോകുക.",
            ),
        },
    },
    {
        "title": "High Uric Acid, Gout and Vitamin D/B12 Care",
        "publisher": "ICMR",
        "source_url": "https://main.icmr.nic.in/uric-acid-vitamin-care",
        "license_note": "Original summary of ICMR metabolic & micronutrient bone/nerve wellness.",
        "category": "musculoskeletal",
        "season_tag": "all_year",
        "translations": {
            "en-IN": (
                "High Uric Acid, Gout and Vitamin D/B12 Care",
                "To reduce uric acid flares and painful swollen toes/joints: drink plenty of water daily, avoid alcohol, sugary colas, organ meats, and excess red meat; eat low-fat dairy, vegetables, and whole grains. For frequent bone aches, tingling feet, or fatigue, ask your PHC doctor about Vitamin D (safe morning sunlight + dietary sources) and Vitamin B12 blood testing before starting supplements.",
            ),
            "hi-IN": (
                "हाई यूरिक एसिड, गठिया और विटामिन D / B12 की देखभाल",
                "यूरिक एसिड व जोड़ों की सूजन कम करने के लिए खूब पानी पिएं, शराब, मीठे कोल्ड ड्रिंक और लाल मांस से बचें। हड्डियों में दर्द या पैरों में झनझनाहट होने पर सप्लीमेंट शुरू करने से पहले डॉक्टर से विटामिन D व B12 जांच कराएं।",
            ),
            "kn-IN": (
                "ಅಧಿಕ ಯೂರಿಕ್ ಆಸಿಡ್, ಗೌಟ್ ಮತ್ತು ವಿಟಮಿನ್ D / B12 ಆರೈಕೆ",
                "ಯೂರಿಕ್ ಆಸಿಡ್ ಮತ್ತು ಕೀಲು ಊತ ಕಡಿಮೆ ಮಾಡಲು ಸಾಕಷ್ಟು ನೀರು ಕುಡಿಯಿರಿ, ಮದ್ಯ ಮತ್ತು ಸಿಹಿ ಪಾನೀಯ ತಪ್ಪಿಸಿ. ಮೂಳೆ ನೋವು ಅಥವಾ ಕಾಲು ಜೋಮು ಹಿಡಿಯುವಿಕೆಗೆ ವೈದ್ಯರ ಸಲಹೆಯಂತೆ ವಿಟಮಿನ್ D ಮತ್ತು B12 ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.",
            ),
            "ta-IN": (
                "அதிக யூரிக் அமிலம், கவுட் மற்றும் வைட்டமின் D/B12 பராமரிப்பு",
                "யூரிக் அமிலத்தைக் குறைக்க தண்ணீர் அதிகம் குடித்து மது, சர்க்கரை பானங்களைத் தவிர்க்கவும். எலும்பு வலி அல்லது கால் மரத்துப்போதலுக்கு மருத்துவர் ஆலோசனையுடன் வைட்டமின் D மற்றும் B12 பரிசோதனை செய்யவும்.",
            ),
            "te-IN": (
                "అధిక యూరిక్ యాసిడ్, గౌట్ మరియు విటమిన్ D/B12 సంరక్షణ",
                "యూరిక్ యాసిడ్ మరియు కీళ్ళ వాపు తగ్గించడానికి ఎక్కువ నీరు త్రాగండి, మద్యం మరియు తీపి పానీయాలు మానండి. ఎముకల నొప్పి లేదా తిమ్మిరి ఉంటే డాక్టర్ సలహాతో విటమిన్ D, B12 పరీక్షలు చేయించుకోండి.",
            ),
            "ml-IN": (
                "ഉയർന്ന യൂറിക് ആസിഡും വിറ്റാമിൻ D/B12 പരിചരണവും",
                "യൂറിക് ആസിഡ് കുറയ്ക്കാൻ ധാരാളം വെള്ളം കുടിക്കുകയും മദ്യവും മധുരപാനീയങ്ങളും ഒഴിവാക്കുകയും ചെയ്യുക. അസ്ഥി വേദനയ്ക്കും തരിപ്പിനും ഡോക്ടറുടെ നിർദ്ദേശപ്രകാരം വിറ്റാമിൻ D, B12 പരിശോധന നടത്തുക.",
            ),
        },
    },
]


def expand_illness_seed_docs() -> list[dict]:
    """Expand each illness guide into 6 KnowledgeDocument records (1 per supported language)."""
    docs: list[dict] = []
    reviewed = date(2026, 11, 15)
    for item in ILLNESS_GUIDES:
        for lang_code, (title, summary_body) in item["translations"].items():
            docs.append(
                {
                    "title": title,
                    "publisher": item["publisher"],
                    "source_url": item["source_url"],
                    "license_note": item["license_note"],
                    "language": lang_code,
                    "category": item["category"],
                    "season_tag": item["season_tag"],
                    "region_tag": "all_india",
                    "version": "2026.1",
                    "summary_body": summary_body,
                    "status": "approved",
                    "last_reviewed_at": reviewed,
                }
            )
    return docs
