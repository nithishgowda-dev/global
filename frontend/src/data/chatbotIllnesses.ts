import type { SupportedLangCode } from '../i18n';

export interface LocalizedIllnessTopic {
  keywords: string[];
  publisher: string;
  source_url: string;
  answers: Record<SupportedLangCode, { title: string; text: string }>;
}

export const EXTRA_ILLNESS_TOPICS: LocalizedIllnessTopic[] = [
  {
    keywords: ['cold', 'cough', 'dry cough', 'wet cough', 'coughing', 'throat', 'sore throat', 'hoarse', 'flu', 'sneez', 'phlegm', 'khansi', 'sookhi khansi', 'zukam', 'sardi', 'kemmu', 'onagu kemmu', 'negadi', 'irumal', 'varattu irumal', 'daggu', 'podi daggu', 'chuma', 'varanda chuma', 'जुकाम', 'खांसी', 'सूखी खांसी', 'सर्दी', 'ಶೀತ', 'ಕೆಮ್ಮು', 'ಒಣ ಕೆಮ್ಮು', 'சளி', 'இருமல்', 'வறட்டு இருமல்', 'దగ్గు', 'పొడి దగ్గు', 'జలుబు', 'ജലദോഷം', 'ചുമ', 'വരണ്ട ചുമ'],
    publisher: 'MoHFW',
    source_url: 'https://www.mohfw.gov.in/illness/cold-cough-flu',
    answers: {
      'en-IN': {
        title: 'Dry Cough, Cold, Sore Throat and Seasonal Flu',
        text: 'Verified MoHFW guidance: For dry cough, sore throat, or viral colds: rest, sip warm water, inhale steam, gargle with warm salt water, and avoid smoke/dust (honey in warm water soothes dry cough for age >1 yr). Avoid unprescribed antibiotics. Visit a PHC if cough lasts >2 weeks (free TB test) or fever >3 days.',
      },
      'hi-IN': {
        title: 'सूखी खांसी, सामान्य सर्दी, गले में खराश और फ्लू',
        text: 'सत्यापित MoHFW मार्गदर्शन: सूखी खांसी व सर्दी में आराम, गुनगुना पानी, भाप और नमक-पानी के गरारे करें तथा धुएं/धूल से बचें। बिना सलाह के एंटीबायोटिक न लें; 2 सप्ताह से अधिक खांसी पर PHC जाएं।',
      },
      'kn-IN': {
        title: 'ಒಣ ಕೆಮ್ಮು, ಶೀತ, ಗಂಟಲು ನೋವು ಮತ್ತು ಫ್ಲೂ',
        text: 'ಪರಿಶೀಲಿಸಿದ MoHFW ಮಾರ್ಗದರ್ಶನ: ಒಣ ಕೆಮ್ಮು ಮತ್ತು ಶೀತಕ್ಕೆ ವಿಶ್ರಾಂತಿ, ಬೆಚ್ಚಗಿನ ನೀರು, ಆವಿ ಮತ್ತು ಉಪ್ಪುನೀರಿನ ಗಾರ್ಗಲ್ ಮಾಡಿ; ಧೂಳು/ಹೊಗೆಯಿಂದ ದೂರವಿರಿ. 2 ವಾರಕ್ಕಿಂತ ಹೆಚ್ಚು ಕೆಮ್ಮು ಇದ್ದರೆ PHCಗೆ ಭೇಟಿ ನೀಡಿ.',
      },
      'ta-IN': {
        title: 'வறட்டு இருமல், சளி, தொண்டை வலி மற்றும் காய்ச்சல்',
        text: 'சரிபார்க்கப்பட்ட MoHFW வழிகாட்டுதல்: வறட்டு இருமல் மற்றும் சளிக்கு ஓய்வு, வெதுவெதுப்பான நீர், நீராவி, உப்பு நீர் கொப்பளித்தல் உதவும்; புகை-தூசியைத் தவிர்க்கவும். 2 வாரங்களுக்கு மேல் இருமல் இருந்தால் PHC செல்லவும்.',
      },
      'te-IN': {
        title: 'పొడి దగ్గు, జలుబు, గొంతు నొప్పి మరియు ఫ్లూ',
        text: 'ధృవీకరించబడిన MoHFW మార్గదర్శకం: పొడి దగ్గు మరియు జలుబుకు విశ్రాంతి, గోరువెచ్చని నీరు, ఆవిరి పట్టడం మరియు ఉప్పునీటి గార్గ్లింగ్ సహాయపడతాయి. 2 వారాలకు పైగా దగ్గు ఉంటే PHC కి వెళ్ళండి.',
      },
      'ml-IN': {
        title: 'വരണ്ട ചുമ, ജലദോഷം, തൊണ്ടവേദന, പനി',
        text: 'പരിശോധിച്ച MoHFW മാർഗ്ഗനിർദ്ദേശം: വരണ്ട ചുമയ്ക്കും ജലദോഷത്തിനും വിശ്രമം, ചൂടുവെള്ളം, ആവി പിടിക്കൽ, ഉപ്പുവെള്ളം കവിൾക്കൊള്ളൽ എന്നിവ ചെയ്യുക. രണ്ടാഴ്ചയിൽ കൂടുതൽ ചുമ ഉണ്ടെങ്കിൽ PHC സന്ദർശിക്കുക.',
      },
    },
  },
  {
    keywords: ['headache', 'migraine', 'head pain', 'sir dard', 'sar dard', 'tala novu', 'thalai vali', 'tala noppi', 'thalavedana', 'सिरदर्द', 'ತಲೆನೋವು', 'தலைவலி', 'తలనొప్పి', 'തലവേദന'],
    publisher: 'WHO',
    source_url: 'https://www.who.int/news-room/fact-sheets/detail/headache-disorders',
    answers: {
      'en-IN': {
        title: 'Headache and Migraine Self-Care',
        text: 'Verified WHO guidance: Drink water, eat on time, rest in a quiet dark room, and limit screen glare. Avoid daily painkillers. Seek urgent hospital care for sudden severe headache with fever, stiff neck, or blurred vision.',
      },
      'hi-IN': {
        title: 'सिरदर्द और माइग्रेन की देखभाल',
        text: 'सत्यापित WHO मार्गदर्शन: पर्याप्त पानी पिएं, समय पर भोजन करें और शांत अंधेरे कमरे में आराम करें। रोजाना दर्द निवारक न खाएं; अचानक तेज सिरदर्द, गर्दन अकड़ने या धुंधली दृष्टि पर अस्पताल जाएं।',
      },
      'kn-IN': {
        title: 'ತಲೆನೋವು ಮತ್ತು ಮೈಗ್ರೇನ್ ಆರೈಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ WHO ಮಾರ್ಗದರ್ಶನ: ನೀರು ಕುಡಿಯಿರಿ, ಸಮಯಕ್ಕೆ ಆಹಾರ ಸೇವಿಸಿ ಮತ್ತು ಶಾಂತ ಕೋಣೆಯಲ್ಲಿ ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ. ಹಠಾತ್ ತೀವ್ರ ತಲೆನೋವು, ಜ್ವರ ಅಥವಾ ಕತ್ತು ಬಿಗಿತ ಇದ್ದರೆ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.',
      },
      'ta-IN': {
        title: 'தலைவலி மற்றும் மைக்ரேன் பராமரிப்பு',
        text: 'சரிபார்க்கப்பட்ட WHO வழிகாட்டுதல்: தண்ணீர் குடித்து அமைதியான அறையில் ஓய்வெடுக்கவும். திடீர் கடுமையான தலைவலி, காய்ச்சல் அல்லது கழுத்து விறைப்பு ஏற்பட்டால் மருத்துவமனை செல்லவும்.',
      },
      'te-IN': {
        title: 'తలనొప్పి మరియు మైగ్రేన్ సంరక్షణ',
        text: 'ధృవీకరించబడిన WHO మార్గదర్శకం: నీరు త్రాగి ప్రశాంతమైన చీకటి గదిలో విశ్రాంతి తీసుకోండి. అకస్మాత్తుగా తీవ్ర తలనొప్పి లేదా జ్వరం ఉంటే ఆసుపత్రికి వెళ్ళండి.',
      },
      'ml-IN': {
        title: 'തലവേദനയും മൈഗ്രെയ്ൻ പരിചരണവും',
        text: 'പരിശോധിച്ച WHO മാർഗ്ഗനിർദ്ദേശം: വെള്ളം കുടിച്ച് ശാന്തമായ ഇരുണ്ട മുറിയിൽ വിശ്രമിക്കുക. പെട്ടെന്നുള്ള കടുത്ത തലവേദനയോ പനിയോ ഉണ്ടെങ്കിൽ ആശുപത്രിയിൽ പോകുക.',
      },
    },
  },
  {
    keywords: ['stomach', 'abdomen', 'acidity', 'gas', 'gastritis', 'indigestion', 'ulcer', 'heartburn', 'pet dard', 'hotte novu', 'vayiru vali', 'kadupu noppi', 'vayaru vedana', 'पेट दर्द', 'एसिडिटी', 'गैस', 'ಹೊಟ್ಟೆ ನೋವು', 'ವಾಯು', 'வயிற்று வலி', 'கடுப்பு', 'కడుపు నొప్పి', 'గ్యాస్', 'വയറുവേദന', 'ഗ്യാസ്'],
    publisher: 'NHP_India',
    source_url: 'https://www.nhp.gov.in/disease/digestive/gastritis-acidity',
    answers: {
      'en-IN': {
        title: 'Stomach Pain, Acidity, Gastritis and Indigestion',
        text: 'Verified NHP India guidance: Eat smaller meals on time, reduce spicy/fried foods and empty-stomach tea/coffee, and wait before lying down after meals. See a doctor for persistent pain, black stools, or repeated vomiting.',
      },
      'hi-IN': {
        title: 'पेट दर्द, एसिडिटी, गैस और अपच',
        text: 'सत्यापित NHP India मार्गदर्शन: समय पर थोड़ा भोजन करें, बहुत मसालेदार/तला खाना और खाली पेट चाय-कॉफी कम करें। लगातार दर्द, काला मल या बार-बार उल्टी पर डॉक्टर को दिखाएं।',
      },
      'kn-IN': {
        title: 'ಹೊಟ್ಟೆ ನೋವು, ಆಮ್ಲೀಯತೆ (ಗ್ಯಾಸ್) ಮತ್ತು ಅಜೀರ್ಣ',
        text: 'ಪರಿಶೀಲಿಸಿದ NHP India ಮಾರ್ಗದರ್ಶನ: ಸಮಯಕ್ಕೆ ಕಡಿಮೆ ಆಹಾರ ಸೇವಿಸಿ, ಖಾರ ಮತ್ತು ಎಣ್ಣೆಯುಕ್ತ ಆಹಾರ ತಪ್ಪಿಸಿ. ನಿರಂತರ ಹೊಟ್ಟೆ ನೋವು ಅಥವಾ ಕಪ್ಪು ಮಲ ಕಂಡರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.',
      },
      'ta-IN': {
        title: 'வயிற்று வலி, அமிலத்தன்மை மற்றும் அஜீரணம்',
        text: 'சரிபார்க்கப்பட்ட NHP India வழிகாட்டுதல்: சிறிய அளவில் சரியான நேரத்தில் உணவருந்தி காரம்-எண்ணெய் உணவுகளைக் குறைக்கவும். தொடர் வலி அல்லது வாந்தி இருந்தால் மருத்துவரை அணுகவும்.',
      },
      'te-IN': {
        title: 'కడుపు నొప్పి, ఎసిడిటీ మరియు అజీర్ణం',
        text: 'ధృవీకరించబడిన NHP India మార్గదర్శకం: సమయానికి కొద్దిగా భోజనం చేసి కారం, నూనె పదార్థాలు తగ్గించండి. నిరంతర నొప్పి లేదా నల్లటి మలం ఉంటే డాక్టర్‌ను కలవండి.',
      },
      'ml-IN': {
        title: 'വയറുവേദന, അസിഡിറ്റി, ഗ്യാസ്',
        text: 'പരിശോധിച്ച NHP India മാർഗ്ഗനിർദ്ദേശം: സമയത്തിന് ചെറിയ അളവിൽ ഭക്ഷണം കഴിച്ച് എരിവും എണ്ണയും കുറയ്ക്കുക. തുടർച്ചയായ വേദനയോ കറുത്ത മലമോ ഉണ്ടെങ്കിൽ ഡോക്ടറെ കാണുക.',
      },
    },
  },
  {
    keywords: ['vomit', 'nausea', 'food poisoning', 'ulti', 'vaanti', 'omanti', 'chhardi', 'उल्टी', 'ವಾಂತಿ', 'வாந்தி', 'వాంతులు', 'ഛർദ്ദി'],
    publisher: 'WHO',
    source_url: 'https://www.who.int/news-room/fact-sheets/detail/food-safety',
    answers: {
      'en-IN': {
        title: 'Nausea, Vomiting and Food Poisoning Care',
        text: 'Verified WHO guidance: Take frequent small sips of WHO-ORS or clean water, eat freshly cooked hot meals, and wash hands with soap. Visit a PHC urgently for blood in vomit, high fever, or inability to keep fluids down.',
      },
      'hi-IN': {
        title: 'उल्टी, मतली और फूड पॉइजनिंग की देखभाल',
        text: 'सत्यापित WHO मार्गदर्शन: थोड़ी-थोड़ी देर में साफ पानी या WHO-ORS पिलाएं और ताजा पका गर्म खाना लें। खून की उल्टी या पानी न पचने पर तुरंत PHC जाएं।',
      },
      'kn-IN': {
        title: 'ವಾಕರಿಕೆ, ವಾಂತಿ ಮತ್ತು ಫುಡ್ ಪಾಯ್ಸನಿಂಗ್ ಆರೈಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ WHO ಮಾರ್ಗದರ್ಶನ: ಸ್ವಲ್ಪ ಸ್ವಲ್ಪವಾಗಿ WHO-ORS ಅಥವಾ ಶುದ್ಧ ನೀರು ಕುಡಿಸಿ. ರಕ್ತದ ವಾಂತಿ, ತೀವ್ರ ಜ್ವರ ಅಥವಾ ನೀರು ಉಳಿಯದಿದ್ದರೆ ತಕ್ಷಣ PHCಗೆ ಭೇಟಿ ನೀಡಿ.',
      },
      'ta-IN': {
        title: 'வாந்தி மற்றும் உணவு நச்சு பராமரிப்பு',
        text: 'சரிபார்க்கப்பட்ட WHO வழிகாட்டுதல்: சிறிது சிறிதாக சுத்தமான நீர் அல்லது WHO-ORS கொடுக்கவும். இரத்த வாந்தி அல்லது அதிக காய்ச்சல் இருந்தால் உடனடியாக PHC செல்லவும்.',
      },
      'te-IN': {
        title: 'వాంతులు మరియు ఫుడ్ పాయిజనింగ్ సంరక్షణ',
        text: 'ధృవీకరించబడిన WHO మార్గదర్శకం: కొద్దికొద్దిగా శుభ్రమైన నీరు లేదా WHO-ORS త్రాగించండి. రక్తపు వాంతులు లేదా తీవ్ర జ్వరం ఉంటే వెంటనే PHC కి వెళ్ళండి.',
      },
      'ml-IN': {
        title: 'ഛർദ്ദിയും ഭക്ഷ്യവിഷബാധ പരിചരണവും',
        text: 'പരിശോധിച്ച WHO മാർഗ്ഗനിർദ്ദേശം: ചെറിയ അളവിൽ ശുദ്ധജലമോ WHO-ORS-ഓ നൽകുക. രക്തം ഛർദ്ദിക്കുകയോ കടുത്ത പനിയോ ഉണ്ടെങ്കിൽ ഉടൻ PHC-യിൽ പോകുക.',
      },
    },
  },
  {
    keywords: ['constipat', 'worm', 'deworm', 'kabz', 'malabaddha', 'कब्ज', 'ಮಲಬದ್ಧತೆ', 'மலச்சிக்கல்', 'మలబద్ధకం', 'മലബന്ധം'],
    publisher: 'NHM',
    source_url: 'https://nhm.gov.in/illness/constipation-deworming',
    answers: {
      'en-IN': {
        title: 'Constipation and Intestinal Worm Prevention',
        text: 'Verified NHM guidance: Drink safe water, eat high-fibre fruits, leafy vegetables, and millets, and walk daily. Wash hands with soap, wear footwear outdoors, and take scheduled ASHA/school deworming.',
      },
      'hi-IN': {
        title: 'कब्ज और पेट के कीड़ों से बचाव',
        text: 'सत्यापित NHM मार्गदर्शन: पर्याप्त साफ पानी, फल, हरी सब्जियां व मोटे अनाज लें और रोज टहलें। कीड़ों से बचने के लिए हाथ धोएं, बाहर चप्पल पहनें और कृमि की गोली लें।',
      },
      'kn-IN': {
        title: 'ಮಲಬದ್ಧತೆ ಮತ್ತು ಜಂತುಹುಳು ತಡೆಗಟ್ಟುವಿಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ NHM ಮಾರ್ಗದರ್ಶನ: ಸಾಕಷ್ಟು ನೀರು, ಹಣ್ಣು, ಸೊಪ್ಪು ಮತ್ತು ಸಿರಿಧಾನ್ಯ ಸೇವಿಸಿ. ಸಾಬೂನಿನಿಂದ ಕೈ ತೊಳೆಯಿರಿ ಮತ್ತು ಪಾದರಕ್ಷೆ ಧರಿಸಿ.',
      },
      'ta-IN': {
        title: 'மலச்சிக்கல் மற்றும் குடற்புழு தடுப்பு',
        text: 'சரிபார்க்கப்பட்ட NHM வழிகாட்டுதல்: நிறைய நீர் குடித்து நார்ச்சத்து உணவு உண்டு தினமும் நடக்கவும். சோப்பு போட்டு கை கழுவி வெளியில் செருப்பு அணியவும்.',
      },
      'te-IN': {
        title: 'మలబద్ధకం మరియు నులిపురుగుల నివారణ',
        text: 'ధృవీకరించబడిన NHM మార్గదర్శకం: తగినంత నీరు, ఆకుకూరలు, పండ్లు తీసుకోండి. సబ్బుతో చేతులు కడుక్కోండి మరియు బయట చెప్పులు ధరించండి.',
      },
      'ml-IN': {
        title: 'മലബന്ധവും വിരബാധ പ്രതിരോധവും',
        text: 'പരിശോധിച്ച NHM മാർഗ്ഗനിർദ്ദേശം: ധാരാളം വെള്ളവും പഴങ്ങളും ഇലക്കറികളും കഴിച്ച് ദിവസവും നടക്കുക. സോപ്പ് ഉപയോഗിച്ച് കൈ കഴുകുകയും പുറത്ത് ചെരിപ്പ് ധരിക്കുകയും ചെയ്യുക.',
      },
    },
  },
  {
    keywords: ['skin', 'rash', 'itch', 'fungal', 'ringworm', 'scabies', 'eczema', 'allergy', 'khujli', 'daad', 'चर्म', 'खुजली', 'दाद', 'ಚರ್ಮ', 'ತುರಿಕೆ', 'தோல்', 'அரிப்பு', 'చర్మం', 'దురద', 'ചർമ്മം', 'ചൊറിച്ചിൽ'],
    publisher: 'NHP_India',
    source_url: 'https://www.nhp.gov.in/disease/skin/skin-infections-hygiene',
    answers: {
      'en-IN': {
        title: 'Skin Rashes, Fungal Infections and Scabies Hygiene',
        text: 'Verified NHP India guidance: Keep skin dry and clean, wear loose cotton clothes, and never share towels or bedding. Avoid random steroid creams (they worsen fungal infections) and consult a PHC doctor.',
      },
      'hi-IN': {
        title: 'चर्म रोग, दाद और खुजली की देखभाल',
        text: 'सत्यापित NHP India मार्गदर्शन: त्वचा सूखी व साफ रखें, सूती कपड़े पहनें और तौलिया साझा न करें। दाद पर बिना सलाह के स्टेरॉयड क्रीम न लगाएं; PHC डॉक्टर से इलाज कराएं।',
      },
      'kn-IN': {
        title: 'ಚರ್ಮದ ದದ್ದು, ಹುಳುಕಡ್ಡಿ ಮತ್ತು ತುರಿಕೆ ಆರೈಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ NHP India ಮಾರ್ಗದರ್ಶನ: ಚರ್ಮವನ್ನು ಒಣಗಿಸಿ ಸ್ವಚ್ಛವಾಗಿಡಿ ಮತ್ತು ಟವೆಲ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ವೈದ್ಯರ ಸಲಹೆಯಿಲ್ಲದೆ ಸ್ಟೀರಾಯ್ಡ್ ಕ್ರೀಮ್ ಹಚ್ಚಬೇಡಿ; PHC ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.',
      },
      'ta-IN': {
        title: 'தோல் தடிப்பு, பூஞ்சை மற்றும் சிரங்கு பராமரிப்பு',
        text: 'சரிபார்க்கப்பட்ட NHP India வழிகாட்டுதல்: தோலை உலர்வாக வைத்திருங்கள். மருத்துவர் ஆலோசனையின்றி ஸ்டீராய்டு க்ரீம் தடவாமல் PHC மருத்துவரை அணுகவும்.',
      },
      'te-IN': {
        title: 'చర్మపు దద్దుర్లు, ఫంగల్ మరియు గజ్జి సంరక్షణ',
        text: 'ధృవీకరించబడిన NHP India మార్గదర్శకం: చర్మాన్ని పొడిగా ఉంచి కాటన్ బట్టలు ధరించండి. డాక్టర్ సలహా లేకుండా స్టెరాయిడ్ క్రీమ్‌లు వాడకండి.',
      },
      'ml-IN': {
        title: 'ചർമ്മരോഗങ്ങൾ, ഫംഗസ്, ചൊറിച്ചിൽ പരിചരണം',
        text: 'പരിശോധിച്ച NHP India മാർഗ്ഗനിർദ്ദേശം: ചർമ്മം വൃത്തിയായി സൂക്ഷിക്കുക. ഡോക്ടറുടെ നിർദ്ദേശമില്ലാതെ സ്റ്റിറോയിഡ് ക്രീമുകൾ പുരട്ടാതെ PHC ഡോക്ടറെ കാണുക.',
      },
    },
  },
  {
    keywords: ['leg pain', 'leg', 'legs', 'calf', 'ankle', 'foot', 'heel', 'thigh', 'shin', 'knee', 'joint', 'back pain', 'backache', 'neck pain', 'neck', 'shoulder', 'arm pain', 'arthritis', 'body ache', 'body pain', 'muscle', 'cramp', 'cramps', 'sprain', 'pair dard', 'pao dard', 'kaalu novu', 'kaal vali', 'kaalu noppi', 'kaal vedana', 'jodon', 'kamar', 'keelu', 'पैर दर्द', 'जोड़ों', 'कमर', 'ಕಾಲು ನೋವು', 'ಕೀಲು', 'ಬೆನ್ನು', 'கால் வலி', 'மூட்டு', 'முதுகு', 'కాలు నొప్పి', 'కీళ్ల', 'నడుము', 'കാൽ വേദന', 'സന്ധി', 'നടുവേദന'],
    publisher: 'WHO',
    source_url: 'https://www.who.int/news-room/fact-sheets/detail/musculoskeletal-conditions',
    answers: {
      'en-IN': {
        title: 'Leg Pain, Muscle Cramps, Joint and Back Pain Care',
        text: 'Verified WHO guidance: Rest the painful leg/limb, elevate legs while resting, stay hydrated, use gentle warm compresses/stretching for cramps (or wrapped ice for acute sprain), and avoid daily unsupervised painkillers. See a doctor urgently for sudden one-sided leg swelling/redness, numbness, or inability to walk.',
      },
      'hi-IN': {
        title: 'पैर दर्द, मांसपेशियों में ऐंठन, जोड़ों और कमर दर्द',
        text: 'सत्यापित WHO मार्गदर्शन: पैर दर्द या ऐंठन में आराम करें, पैर थोड़ा ऊंचा रखें, पर्याप्त पानी पिएं और हल्की सिकाई व स्ट्रेचिंग करें। बिना सलाह के रोज दर्द की गोलियां न खाएं; पैर में अचानक सूजन, लालिमा या सुन्नपन होने पर तुरंत डॉक्टर को दिखाएं।',
      },
      'kn-IN': {
        title: 'ಕಾಲು ನೋವು, ಸ್ನಾಯು ಸೆಳೆತ, ಕೀಲು ಮತ್ತು ಬೆನ್ನು ನೋವು',
        text: 'ಪರಿಶೀಲಿಸಿದ WHO ಮಾರ್ಗದರ್ಶನ: ಕಾಲು ನೋವು ಅಥವಾ ಸೆಳೆತಕ್ಕೆ ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ, ಕಾಲುಗಳನ್ನು ಸ್ವಲ್ಪ ಎತ್ತರದಲ್ಲಿಡಿ, ನೀರು ಕುಡಿಯಿರಿ ಮತ್ತು ಸೌಮ್ಯ ಶಾಖ/ವ್ಯಾಯಾಮ ಮಾಡಿ. ಹಠಾತ್ ಕಾಲು ಊತ, ಕೆಂಪಾಗುವಿಕೆ ಅಥವಾ ಮರಗಟ್ಟುವಿಕೆ ಇದ್ದರೆ ತಕ್ಷಣ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.',
      },
      'ta-IN': {
        title: 'கால் வலி, தசைப்பிடிப்பு, மூட்டு மற்றும் முதுகு வலி',
        text: 'சரிபார்க்கப்பட்ட WHO வழிகாட்டுதல்: கால் வலிக்கு ஓய்வெடுத்து காலை உயர்த்தி வைக்கவும், போதுமான நீர் குடித்து மென்மையான ஒத்தடம்/நீட்சி செய்யவும். திடீர் கால் வீக்கம், சிவப்பு அல்லது நடக்க முடியாவிட்டால் உடனே மருத்துவரை அணுகவும்.',
      },
      'te-IN': {
        title: 'కాలు నొప్పి, కండరాల నొప్పులు, కీళ్ల మరియు నడుము నొప్పి',
        text: 'ధృవీకరించబడిన WHO మార్గదర్శకం: కాలు నొప్పికి విశ్రాంతి తీసుకోండి, కాలును ఎత్తులో ఉంచండి, తగినంత నీరు త్రాగండి మరియు కాపడం పెట్టండి. కాలులో అకస్మాత్తుగా వాపు లేదా తిమ్మిరి ఉంటే వెంటనే డాక్టర్‌ను కలవండి.',
      },
      'ml-IN': {
        title: 'കാൽ വേദന, പേശീവലിവ്, സന്ധി, നടുവേദന',
        text: 'പരിശോധിച്ച WHO മാർഗ്ഗനിർദ്ദേശം: കാൽ വേദനയ്ക്ക് വിശ്രമം എടുക്കുക, കാൽ അല്പം ഉയർത്തി വയ്ക്കുക, ധാരാളം വെള്ളം കുടിക്കുക. കാലിൽ പെട്ടെന്നുള്ള നീരോ മരവിപ്പോ ഉണ്ടെങ്കിൽ ഉടൻ ഡോക്ടറെ കാണുക.',
      },
    },
  },
  {
    keywords: ['asthma', 'wheez', 'inhaler', 'copd', 'dama', 'ubbasam', 'दमा', 'अस्थमा', 'ಅಸ್ತಮಾ', 'ஆஸ்துமா', 'ఆస్తమా', 'ആസ്ത്മ'],
    publisher: 'WHO',
    source_url: 'https://www.who.int/news-room/fact-sheets/detail/asthma',
    answers: {
      'en-IN': {
        title: 'Asthma and Chronic Respiratory Care',
        text: 'Verified WHO guidance: Avoid chulha/tobacco smoke and heavy dust, ventilate rooms, and use prescribed inhalers regularly. Seek emergency care immediately for severe breathlessness or bluish lips.',
      },
      'hi-IN': {
        title: 'दमा (अस्थमा) और सांस की देखभाल',
        text: 'सत्यापित WHO मार्गदर्शन: चूल्हे व तंबाकू के धुएं और धूल से बचें, तथा डॉक्टर द्वारा बताए गए इनहेलर का नियमित उपयोग करें। गंभीर सांस फूलने पर तुरंत अस्पताल जाएं।',
      },
      'kn-IN': {
        title: 'ಅಸ್ತಮಾ ಮತ್ತು ಉಸಿರಾಟದ ಆರೈಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ WHO ಮಾರ್ಗದರ್ಶನ: ಒಲೆ ಹೊಗೆ, ತಂಬಾಕು ಹೊಗೆ ಮತ್ತು ಧೂಳಿನಿಂದ ದೂರವಿರಿ; ವೈದ್ಯರು ನೀಡಿದ ಇನ್‌ಹೇಲರ್ ನಿಯಮಿತವಾಗಿ ಬಳಸಿ.',
      },
      'ta-IN': {
        title: 'ஆஸ்துமா மற்றும் சுவாசப் பராமரிப்பு',
        text: 'சரிபார்க்கப்பட்ட WHO வழிகாட்டுதல்: புகை மற்றும் தூசியைத் தவிர்த்து மருத்துவர் பரிந்துரைத்த இன்ஹேலரைத் தொடர்ந்து பயன்படுத்தவும்.',
      },
      'te-IN': {
        title: 'ఆస్తమా మరియు శ్వాసకోశ సంరక్షణ',
        text: 'ధృవీకరించబడిన WHO మార్గదర్శకం: పొగ మరియు దుమ్ముకు దూరంగా ఉండి డాక్టర్ సూచించిన ఇన్హేలర్‌ను క్రమంగా వాడండి.',
      },
      'ml-IN': {
        title: 'ആസ്ത്മയും ശ്വാസകോശ പരിചരണവും',
        text: 'പരിശോധിച്ച WHO മാർഗ്ഗനിർദ്ദേശം: പുകയും പൊടിയും ഒഴിവാക്കി ഡോക്ടർ നിർദ്ദേശിച്ച ഇൻഹേലർ കൃത്യമായി ഉപയോഗിക്കുക.',
      },
    },
  },
  {
    keywords: ['tb', 'tuberculosis', 'dots', 'ntep', 'kshaya', 'tapedik', 'टीबी', 'क्षय', 'ಕ್ಷಯ', 'காசநோய்', 'క్షయ', 'ക്ഷയം'],
    publisher: 'MoHFW',
    source_url: 'https://www.mohfw.gov.in/illness/tuberculosis-ntep',
    answers: {
      'en-IN': {
        title: 'Tuberculosis (TB) Screening and Free NTEP Care',
        text: 'Verified MoHFW guidance: For cough >2 weeks, evening fever, night sweats, or weight loss, get free sputum testing at a PHC / Nikshay center. TB is completely curable when the full free course is finished.',
      },
      'hi-IN': {
        title: 'टीबी (क्षय रोग) जांच और मुफ्त उपचार',
        text: 'सत्यापित MoHFW मार्गदर्शन: 2 सप्ताह से अधिक खांसी, शाम को बुखार या वजन घटने पर PHC में मुफ्त बलगम जांच कराएं। पूरा मुफ्त कोर्स लेने पर टीबी पूरी तरह ठीक हो जाती है।',
      },
      'kn-IN': {
        title: 'ಕ್ಷಯರೋಗ (TB) ಪರೀಕ್ಷೆ ಮತ್ತು ಉಚಿತ ಚಿಕಿತ್ಸೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ MoHFW ಮಾರ್ಗದರ್ಶನ: 2 ವಾರಕ್ಕಿಂತ ಹೆಚ್ಚು ಕೆಮ್ಮು ಅಥವಾ ತೂಕ ಇಳಿಕೆ ಇದ್ದರೆ PHCಯಲ್ಲಿ ಉಚಿತ ಕಫ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ. ಪೂರ್ಣ ಕೋರ್ಸ್‌ನಿಂದ TB ಸಂಪೂರ್ಣ ಗುಣವಾಗುತ್ತದೆ.',
      },
      'ta-IN': {
        title: 'காசநோய் (TB) பரிசோதனை மற்றும் இலவச சிகிச்சை',
        text: 'சரிபார்க்கப்பட்ட MoHFW வழிகாட்டுதல்: 2 வாரங்களுக்கு மேல் இருமல் இருந்தால் PHC-ல் இலவச சளி பரிசோதனை செய்யுங்கள். முழு அரசு சிகிச்சையால் காசநோய் குணமாகும்.',
      },
      'te-IN': {
        title: 'క్షయవ్యాధి (TB) పరీక్ష మరియు ఉచిత చికిత్స',
        text: 'ధృవీకరించబడిన MoHFW మార్గదర్శకం: 2 వారాలకు పైగా దగ్గు ఉంటే PHC లో ఉచిత కఫ పరీక్ష చేయించుకోండి. పూర్తి చికిత్సతో TB నయమవుతుంది.',
      },
      'ml-IN': {
        title: 'ക്ഷയരോഗ (TB) പരിശോധനയും സൗജന്യ ചികിത്സയും',
        text: 'പരിശോധിച്ച MoHFW മാർഗ്ഗനിർദ്ദേശം: രണ്ടാഴ്ചയിൽ കൂടുതൽ ചുമ ഉണ്ടെങ്കിൽ PHC-യിൽ സൗജന്യ കഫപരിശോധന നടത്തുക. മുഴുവൻ ചികിത്സയിലൂടെ TB പൂർണ്ണമായും ഭേദമാകും.',
      },
    },
  },
  {
    keywords: ['anemia', 'anaemia', 'hemoglobin', 'haemoglobin', 'fatigue', 'weak', 'weakness', 'tired', 'pale', 'dizzy', 'dizz', 'chakkar', 'kamzori', 'khoon ki kami', 'रक्तहीनता', 'एनीमिया', 'कमजोरी', 'चक्कर', 'ರಕ್ತಹೀನತೆ', 'ನಿತ್ರಾಣ', 'ತಲೆಸುತ್ತು', 'இரத்த சோகை', 'தலைச்சுற்றல்', 'రక్తహీనత', 'నీరసం', 'తలతిరగడం', 'വിളർച്ച', 'ക്ഷീണം', 'തലകറക്കം'],
    publisher: 'NHM',
    source_url: 'https://nhm.gov.in/illness/anemia-mukt-bharat',
    answers: {
      'en-IN': {
        title: 'Anemia, Weakness and Iron-Rich Nutrition',
        text: 'Verified NHM guidance: Anemia causes fatigue, dizziness, and pale eyes/palms. Eat leafy greens, ragi, pulses, and vitamin C (amla, lemon), avoid tea right after meals, and get hemoglobin tested at your PHC.',
      },
      'hi-IN': {
        title: 'एनीमिया (खून की कमी) और आयरन युक्त आहार',
        text: 'सत्यापित NHM मार्गदर्शन: हरी सब्जियां, रागी, गुड़, दालें और आंवला/नींबू खाएं, भोजन के तुरंत बाद चाय न पिएं और PHC में हीमोग्लोबिन जांच कराएं।',
      },
      'kn-IN': {
        title: 'ರಕ್ತಹೀನತೆ ಮತ್ತು ಕಬ್ಬಿಣಯುಕ್ತ ಆಹಾರ',
        text: 'ಪರಿಶೀಲಿಸಿದ NHM ಮಾರ್ಗದರ್ಶನ: ಹಸಿರು ಸೊಪ್ಪು, ರಾಗಿ, ಬೆಲ್ಲ, ಬೇಳೆಕಾಳು ಮತ್ತು ನಿಂಬೆ/ನೆಲ್ಲಿಕಾಯಿ ಸೇವಿಸಿ; ಊಟದ ತಕ್ಷಣ ಚಹಾ ಕುಡಿಯಬೇಡಿ ಹಾಗೂ PHCಯಲ್ಲಿ ಹಿಮೋಗ್ಲೋಬಿನ್ ಪರೀಕ್ಷಿಸಿ.',
      },
      'ta-IN': {
        title: 'இரத்த சோகை மற்றும் இரும்புச்சத்து உணவு',
        text: 'சரிபார்க்கப்பட்ட NHM வழிகாட்டுதல்: கீரைகள், ராகி, வெல்லம், பருப்பு மற்றும் நெல்லிக்காய் உண்டு, PHC-ல் ஹீமோகுளோபின் பரிசோதனை செய்யுங்கள்.',
      },
      'te-IN': {
        title: 'రక్తహీనత మరియు ఐరన్ ఆహారం',
        text: 'ధృవీకరించబడిన NHM మార్గదర్శకం: ఆకుకూరలు, రాగులు, బెల్లం, పప్పులు మరియు ఉసిరి తీసుకొని PHC లో హిమోగ్లోబిన్ పరీక్ష చేయించుకోండి.',
      },
      'ml-IN': {
        title: 'വിളർച്ചയും അയൺ സമ്പുഷ്ടമായ ഭക്ഷണവും',
        text: 'പരിശോധിച്ച NHM മാർഗ്ഗനിർദ്ദേശം: ഇലക്കറികൾ, റാഗി, പയർവർഗ്ഗങ്ങൾ, നെല്ലിക്ക എന്നിവ കഴിക്കുക, ഭക്ഷണത്തിന് ഉടൻ ചായ കുടിക്കാതെ PHC-യിൽ ഹീമോഗ്ലോബിൻ പരിശോധിക്കുക.',
      },
    },
  },
  {
    keywords: ['uti', 'urine', 'urinary', 'kidney', 'stone', 'peshab', 'mootra', 'siruneer', 'पेशाब', 'किडनी', 'ಮೂತ್ರ', 'ಕಿಡ್ನಿ', 'சிறுநீர்', 'சிறுநீரகம்', 'మూత్ర', 'కిడ్నీ', 'മൂത്ര', 'വൃക്ക'],
    publisher: 'NHP_India',
    source_url: 'https://www.nhp.gov.in/disease/urology/uti-kidney-health',
    answers: {
      'en-IN': {
        title: 'Urinary Tract Infection (UTI) and Kidney Stone Prevention',
        text: 'Verified NHP India guidance: Drink sufficient clean water daily, do not hold urine long, keep good hygiene, and reduce excess salt. See a doctor promptly for burning urination, flank pain, bloody urine, or fever.',
      },
      'hi-IN': {
        title: 'पेशाब में संक्रमण (UTI) और किडनी स्टोन',
        text: 'सत्यापित NHP India मार्गदर्शन: पर्याप्त साफ पानी पिएं, पेशाब न रोकें और अधिक नमक कम करें। पेशाब में जलन, कमर दर्द या बुखार पर डॉक्टर को दिखाएं।',
      },
      'kn-IN': {
        title: 'ಮೂತ್ರನಾಳದ ಸೋಂಕು (UTI) ಮತ್ತು ಕಿಡ್ನಿ ಕಲ್ಲು',
        text: 'ಪರಿಶೀಲಿಸಿದ NHP India ಮಾರ್ಗದರ್ಶನ: ಪ್ರತಿದಿನ ಸಾಕಷ್ಟು ಶುದ್ಧ ನೀರು ಕುಡಿಯಿರಿ ಮತ್ತು ಮೂತ್ರ ತಡೆಹಿಡಿಯಬೇಡಿ. ಉರಿ, ಸೊಂಟ ನೋವು ಅಥವಾ ಜ್ವರ ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಭೇಟಿ ಮಾಡಿ.',
      },
      'ta-IN': {
        title: 'சிறுநீர் பாதை தொற்று (UTI) மற்றும் சிறுநீரக கல்',
        text: 'சரிபார்க்கப்பட்ட NHP India வழிகாட்டுதல்: போதிய சுத்தமான நீர் குடித்து சிறுநீரை அடக்காதிருங்கள். எரிச்சல் அல்லது காய்ச்சல் இருந்தால் மருத்துவரை அணுகவும்.',
      },
      'te-IN': {
        title: 'మూత్ర నాళ ఇన్ఫెక్షన్ (UTI) మరియు కిడ్నీ స్టోన్స్',
        text: 'ధృవీకరించబడిన NHP India మార్గదర్శకం: తగినంత శుభ్రమైన నీరు త్రాగండి మరియు మూత్రాన్ని ఆపకండి. మంట లేదా జ్వరం ఉంటే డాక్టర్‌ను సంప్రదించండి.',
      },
      'ml-IN': {
        title: 'മൂത്രാശയ അണുബാധയും (UTI) വൃക്കയിലെ കല്ലും',
        text: 'പരിശോധിച്ച NHP India മാർഗ്ഗനിർദ്ദേശം: ധാരാളം ശുദ്ധജലം കുടിക്കുക, മൂത്രം പിടിച്ചുവയ്ക്കാതിരിക്കുക. എരിച്ചിലോ പനിയോ ഉണ്ടെങ്കിൽ ഡോക്ടറെ കാണുക.',
      },
    },
  },
  {
    keywords: ['thyroid', 'hypothyroid', 'hyperthyroid', 'goitr', 'goiter', 'iodine', 'tsh', 'थायराइड', 'ಥೈರಾಯ್ಡ್', 'தைராய்டு', 'థైరాయిడ్', 'തൈറോയ്ഡ്'],
    publisher: 'ICMR',
    source_url: 'https://main.icmr.nic.in/illness/thyroid-iodine',
    answers: {
      'en-IN': {
        title: 'Thyroid Awareness and Iodized Salt',
        text: 'Verified ICMR guidance: Use stored iodized salt in daily cooking. Persistent tiredness, unexpected weight change, neck swelling, or irregular cycles should be checked with a TSH blood test at your PHC.',
      },
      'hi-IN': {
        title: 'थायराइड जागरूकता और आयोडीन युक्त नमक',
        text: 'सत्यापित ICMR मार्गदर्शन: हमेशा आयोडीन युक्त नमक इस्तेमाल करें। लगातार थकान, अचानक वजन बदलना या गले में सूजन होने पर TSH जांच कराएं।',
      },
      'kn-IN': {
        title: 'ಥೈರಾಯ್ಡ್ ಅರಿವು ಮತ್ತು ಅಯೋಡಿನ್‌ಯುಕ್ತ ಉಪ್ಪು',
        text: 'ಪರಿಶೀಲಿಸಿದ ICMR ಮಾರ್ಗದರ್ಶನ: ಅಯೋಡಿನ್‌ಯುಕ್ತ ಉಪ್ಪು ಬಳಸಿ. ನಿರಂತರ ಆಯಾಸ, ತೂಕದ ಬದಲಾವಣೆ ಅಥವಾ ಕತ್ತಿನ ಊತ ಇದ್ದರೆ TSH ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.',
      },
      'ta-IN': {
        title: 'தைராய்டு விழிப்புணர்வு மற்றும் அயோடின் உப்பு',
        text: 'சரிபார்க்கப்பட்ட ICMR வழிகாட்டுதல்: அயோடின் உப்பு பயன்படுத்துங்கள். தொடர் சோர்வு அல்லது கழுத்து வீக்கம் இருந்தால் TSH பரிசோதனை செய்யுங்கள்.',
      },
      'te-IN': {
        title: 'థైరాయిడ్ అవగాహన మరియు అయోడైజ్డ్ ఉప్పు',
        text: 'ధృవీకరించబడిన ICMR మార్గదర్శకం: అయోడైజ్డ్ ఉప్పు వాడండి. నిరంతర అలసట, బరువు మార్పులు లేదా గొంతు వాపు ఉంటే TSH పరీక్ష చేయించుకోండి.',
      },
      'ml-IN': {
        title: 'തൈറോയ്ഡ് അവബോധവും അയഡൈസ്ഡ് ഉപ്പും',
        text: 'പരിശോധിച്ച ICMR മാർഗ്ഗനിർദ്ദേശം: അയഡൈസ്ഡ് ഉപ്പ് ഉപയോഗിക്കുക. തുടർച്ചയായ ക്ഷീണമോ കഴുത്തിലെ വീക്കമോ ഉണ്ടെങ്കിൽ TSH രക്തപരിശോധന നടത്തുക.',
      },
    },
  },
  {
    keywords: ['typhoid', 'cholera', 'waterborne', 'jaundice', 'hepatitis', 'liver', 'yellow eyes', 'piliya', 'kamale', 'टाइफाइड', 'हैजा', 'पीलिया', 'ಟೈಫಾಯಿಡ್', 'ಕಾಮಾಲೆ', 'டைபாய்டு', 'மஞ்சள் காமாலை', 'టైఫాయిడ్', 'కామెర్లు', 'ടൈഫോയ്ഡ്', 'മഞ്ഞപ്പിത്തം'],
    publisher: 'NCDC',
    source_url: 'https://ncdc.mohfw.gov.in/illness/typhoid-cholera-water',
    answers: {
      'en-IN': {
        title: 'Typhoid, Cholera, Jaundice and Safe Water Hygiene',
        text: 'Verified NCDC / WHO guidance: Boil or chlorinate drinking water, wash hands with soap, eat freshly cooked hot food, and get Hepatitis B vaccination. Visit a PHC promptly for prolonged fever, yellow eyes, or dark urine.',
      },
      'hi-IN': {
        title: 'टाइफाइड, हैजा, पीलिया और सुरक्षित पेयजल',
        text: 'सत्यापित NCDC / WHO मार्गदर्शन: उबला/क्लोरीन युक्त साफ पानी पिएं, ताजा गर्म भोजन करें और हेपेटाइटिस B टीका लगवाएं। लगातार बुखार या आंखें पीली होने पर PHC जाएं।',
      },
      'kn-IN': {
        title: 'ಟೈಫಾಯಿಡ್, ಕಾಲರಾ, ಕಾಮಾಲೆ ಮತ್ತು ಸುರಕ್ಷಿತ ನೀರು',
        text: 'ಪರಿಶೀಲಿಸಿದ NCDC / WHO ಮಾರ್ಗದರ್ಶನ: ನೀರನ್ನು ಕುದಿಸಿ ಕುಡಿಯಿರಿ, ತಾಜಾ ಬಿಸಿ ಆಹಾರ ಸೇವಿಸಿ ಮತ್ತು ಹೆಪಟೈಟಿಸ್ B ಲಸಿಕೆ ಪಡೆಯಿರಿ. ನಿರಂತರ ಜ್ವರ ಅಥವಾ ಕಣ್ಣು ಹಳದಿಯಾದರೆ PHCಗೆ ಭೇಟಿ ನೀಡಿ.',
      },
      'ta-IN': {
        title: 'டைபாய்டு, காலரா, மஞ்சள் காமாலை மற்றும் பாதுகாப்பான நீர்',
        text: 'சரிபார்க்கப்பட்ட NCDC / WHO வழிகாட்டுதல்: நீரைக் கொதிக்க வைத்து குடித்து ஹெபடைடிஸ் B தடுப்பூசி போடுங்கள். தொடர் காய்ச்சல் அல்லது மஞ்சள் கண்கள் இருந்தால் PHC செல்லவும்.',
      },
      'te-IN': {
        title: 'టైఫాయిడ్, కలరా, కామెర్లు మరియు సురక్షిత నీరు',
        text: 'ధృవీకరించబడిన NCDC / WHO మార్గదర్శకం: కాచి చల్లార్చిన నీరు త్రాగండి, వేడి ఆహారం తీసుకోండి మరియు హెపటైటిస్ B టీకా వేయించుకోండి.',
      },
      'ml-IN': {
        title: 'ടൈഫോയ്ഡ്, കോളറ, മഞ്ഞപ്പിത്തം പ്രതിരോധം',
        text: 'പരിശോധിച്ച NCDC / WHO മാർഗ്ഗനിർദ്ദേശം: വെള്ളം തിളപ്പിച്ച് കുടിക്കുക, ചൂടുള്ള ഭക്ഷണം കഴിക്കുക, ഹെപ്പറ്റൈറ്റിസ് B വാക്സിൻ എടുക്കുക. നീണ്ടുനിൽക്കുന്ന പനിയോ മഞ്ഞനിറമോ കണ്ടാൽ PHC-യിൽ പോകുക.',
      },
    },
  },
  {
    keywords: ['eye', 'eyes', 'conjunctivitis', 'cataract', 'ear', 'earache', 'tooth', 'toothache', 'dental', 'gum', 'aankh', 'kannu', 'kaan', 'kivi', 'daant', 'आंख', 'कान', 'दांत', 'ಕಣ್ಣು', 'ಕಿವಿ', 'ಹಲ್ಲು', 'கண்', 'காது', 'பல்', 'కన్ను', 'చెవి', 'దంత', 'കണ്ണ്', 'ചെവി', 'പല്ല്'],
    publisher: 'NHM',
    source_url: 'https://nhm.gov.in/illness/npcbvi-eye-care',
    answers: {
      'en-IN': {
        title: 'Eye, Ear and Dental Care Guidance',
        text: 'Verified NHM / WHO guidance: Never put unprescribed drops, home oils, buds, or pins into eyes or ears; brush twice daily with fluoride toothpaste and avoid tobacco. Visit a PHC/Vision or Dental clinic for red eye, ear discharge, blurry vision, or toothache.',
      },
      'hi-IN': {
        title: 'आंख, कान और दांतों की सुरक्षित देखभाल',
        text: 'सत्यापित NHM / WHO मार्गदर्शन: आंखों या कान में घरेलू तेल, पिन या बिना सलाह के ड्रॉप न डालें; रोज दो बार ब्रश करें। लाल आंख, कान से मवाद या दांत दर्द पर PHC जाएं।',
      },
      'kn-IN': {
        title: 'ಕಣ್ಣು, ಕಿವಿ ಮತ್ತು ಹಲ್ಲಿನ ಸುರಕ್ಷಿತ ಆರೈಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ NHM / WHO ಮಾರ್ಗದರ್ಶನ: ಕಣ್ಣು ಅಥವಾ ಕಿವಿಗೆ ಎಣ್ಣೆ, ಕಡ್ಡಿ ಅಥವಾ ಅನಧಿಕೃತ ಡ್ರಾಪ್ ಹಾಕಬೇಡಿ; ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ ಹಲ್ಲುಜ್ಜಿ. ತೊಂದರೆ ಇದ್ದರೆ PHCಗೆ ಭೇಟಿ ನೀಡಿ.',
      },
      'ta-IN': {
        title: 'கண், காது மற்றும் பல் பராமரிப்பு',
        text: 'சரிபார்க்கப்பட்ட NHM / WHO வழிகாட்டுதல்: கண் அல்லது காதில் எண்ணெய், குச்சி போடாதீர்கள்; தினமும் இருமுறை பல் துலக்குங்கள். வலி அல்லது பார்வை மங்கினால் PHC செல்லவும்.',
      },
      'te-IN': {
        title: 'కన్ను, చెవి మరియు దంత సంరక్షణ',
        text: 'ధృవీకరించబడిన NHM / WHO మార్గదర్శకం: కళ్ళు లేదా చెవిలో నూనెలు, పుల్లలు వేయకండి; రోజుకు రెండుసార్లు బ్రష్ చేయండి. నొప్పి లేదా చూపు మసకబారితే PHC కి వెళ్ళండి.',
      },
      'ml-IN': {
        title: 'കണ്ണ്, ചെവി, പല്ല് പരിചരണം',
        text: 'പരിശോധിച്ച NHM / WHO മാർഗ്ഗനിർദ്ദേശം: കണ്ണിലോ ചെവിയിലോ എണ്ണയോ പിന്നുകളോ ഇടരുത്; ദിവസവും രണ്ടുതവണ പല്ല് തേക്കുക. വേദനയോ കാഴ്ചക്കുറവോ ഉണ്ടെങ്കിൽ PHC-യിൽ പോകുക.',
      },
    },
  },
  {
    keywords: ['heatstroke', 'sunstroke', 'heat wave', 'loo', 'dog bite', 'rabies', 'snake', 'burn', 'first aid', 'wound', 'कुत्ते', 'सांप', 'जलने', 'लू', 'ನಾಯಿ', 'ಹಾವು', 'ಬಿಸಿಲು', 'நாய்', 'பாம்பு', 'వெயில்', 'కుక్క', 'పాము', 'നായ', 'പാമ്പ്'],
    publisher: 'NCDC',
    source_url: 'https://ncdc.mohfw.gov.in/illness/rabies-snakebite-firstaid',
    answers: {
      'en-IN': {
        title: 'Heatstroke, Bites (Rabies / Snakebite) and Burn First Aid',
        text: 'Verified NCDC guidance: Wash animal/dog bites 15 min with soap + water and get anti-rabies vaccine at a PHC; keep snakebite patients still and rush to hospital (no tight ties). Cool burns with clean cool water (no toothpaste). Avoid midday sun and hydrate with ORS/water.',
      },
      'hi-IN': {
        title: 'लू, कुत्ते/सांप काटने और जलने पर प्राथमिक उपचार',
        text: 'सत्यापित NCDC मार्गदर्शन: कुत्ते के काटने पर 15 मिनट साबुन-पानी से धोकर रेबीज टीका लगवाएं; सांप काटने पर तुरंत अस्पताल जाएं। जलने पर ठंडा पानी डालें (टूथपेस्ट नहीं) और दोपहर की लू से बचें।',
      },
      'kn-IN': {
        title: 'ಬಿಸಿಲಿನ ಆಘಾತ, ನಾಯಿ/ಹಾವು ಕಡಿತ ಮತ್ತು ಸುಟ್ಟ ಗಾಯ',
        text: 'ಪರಿಶೀಲಿಸಿದ NCDC ಮಾರ್ಗದರ್ಶನ: ನಾಯಿ ಕಡಿತವನ್ನು 15 ನಿಮಿಷ ಸಾಬೂನು-ನೀರಿನಿಂದ ತೊಳೆದು ರೇಬೀಸ್ ಲಸಿಕೆ ಪಡೆಯಿರಿ; ಹಾವು ಕಡಿತಕ್ಕೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ. ಸುಟ್ಟ ಗಾಯಕ್ಕೆ ತಂಪಾದ ನೀರು ಹಾಕಿ.',
      },
      'ta-IN': {
        title: 'வெயில் தாக்கம், நாய்/பாம்பு கடி மற்றும் தீக்காய முதலுதவி',
        text: 'சரிபார்க்கப்பட்ட NCDC வழிகாட்டுதல்: நாய் கடியை 15 நிமிடம் சோப்பு-நீரில் கழுவி ரேபிஸ் தடுப்பூசி போடுங்கள்; பாம்பு கடிக்கு உடனே மருத்துவமனை செல்லுங்கள். தீக்காயத்திற்கு குளிர்ந்த நீர் ஊற்றுங்கள்.',
      },
      'te-IN': {
        title: 'వడదెబ్బ, కుక్క/పాము కాటు మరియు కాలిన గాయాలు',
        text: 'ధృవీకరించబడిన NCDC మార్గదర్శకం: కుక్క కాటును 15 నిమిషాలు సబ్బు-నీటితో కడిగి రేబిస్ టీకా వేయించండి; పాము కాటుకు వెంటనే ఆసుపత్రికి వెళ్ళండి. కాలిన గాయాలపై చల్లని నీరు పోయండి.',
      },
      'ml-IN': {
        title: 'സൂര്യാഘാതം, നായ/പാമ്പുകടി, പൊള്ളൽ പ്രഥമശുശ്രൂഷ',
        text: 'പരിശോധിച്ച NCDC മാർഗ്ഗനിർദ്ദേശം: നായ കടിച്ചാൽ 15 മിനിറ്റ് സോപ്പും വെള്ളവും ഉപയോഗിച്ച് കഴുകി റേബീസ് വാക്സിൻ എടുക്കുക; പാമ്പുകടിക്ക് ഉടൻ ആശുപത്രിയിൽ പോകുക. പൊള്ളലിന് തണുത്ത വെള്ളം ഒഴിക്കുക.',
      },
    },
  },
  {
    keywords: ['stress', 'anxiety', 'depression', 'mental', 'sleep', 'insomnia', 'tele-manas', 'vaccine', 'immunization', 'period', 'menstrual', 'pcos', 'heart', 'cholesterol', 'cancer', 'तनाव', 'टीका', 'कैंसर', 'ಒತ್ತಡ', 'ಲಸಿಕೆ', 'ಕ್ಯಾನ್ಸರ್', 'மன அழுத்தம்', 'தடுப்பூசி', 'புற்றுநோய்', 'ఒత్తిడి', 'టీకా', 'క్యాన్సర్', 'സമ്മർദ്ദം', 'വാക്സിൻ', 'ക്യാൻസർ'],
    publisher: 'MoHFW',
    source_url: 'https://www.mohfw.gov.in/illness/mental-health-telemanas',
    answers: {
      'en-IN': {
        title: 'Preventive Care, Mental Wellness (14416), Vaccines and Screening',
        text: 'Verified MoHFW / WHO / ICMR guidance: Maintain daily walking, balanced diet, regular sleep, and tobacco-free living; get scheduled childhood vaccines and cancer screenings at your PHC; and call 14416 (Tele-MANAS) anytime for free confidential mental health support.',
      },
      'hi-IN': {
        title: 'मानसिक स्वास्थ्य (14416), टीकाकरण और निवारक जांच',
        text: 'सत्यापित MoHFW / WHO / ICMR मार्गदर्शन: नियमित नींद, संतुलित आहार, रोज चलना और तंबाकू से दूरी रखें; समय पर टीकाकरण व कैंसर जांच कराएं, और मानसिक सहायता के लिए 14416 (टेली-मानस) पर कॉल करें।',
      },
      'kn-IN': {
        title: 'ಮಾನಸಿಕ ಆರೋಗ್ಯ (14416), ಲಸಿಕೆ ಮತ್ತು ತಪಾಸಣೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ MoHFW / WHO / ICMR ಮಾರ್ಗದರ್ಶನ: ನಿಯಮಿತ ನಿದ್ರೆ, ಸಮತೋಲಿತ ಆಹಾರ ಮತ್ತು ತಂಬಾಕು ರಹಿತ ಜೀವನ ಪಾಲಿಸಿ; ಮಕ್ಕಳ ಲಸಿಕೆ ಮತ್ತು PHC ತಪಾಸಣೆ ಮಾಡಿಸಿ; ಮಾನಸಿಕ ನೆರವಿಗೆ 14416ಕ್ಕೆ ಕರೆ ಮಾಡಿ.',
      },
      'ta-IN': {
        title: 'மன நலம் (14416), தடுப்பூசி மற்றும் முன்கூட்டிய பரிசோதனை',
        text: 'சரிபார்க்கப்பட்ட MoHFW / WHO / ICMR வழிகாட்டுதல்: தினசரி நடைப்பயிற்சி, நல்ல தூக்கம், புகையிலை தவிர்ப்பு மற்றும் தடுப்பூசி அட்டவணையைப் பின்பற்றுங்கள்; மனநல ஆலோசனைக்கு 14416-ஐ அழைக்கவும்.',
      },
      'te-IN': {
        title: 'మానసిక ఆరోగ్యం (14416), టీకాలు మరియు స్క్రీనింగ్',
        text: 'ధృవీకరించబడిన MoHFW / WHO / ICMR మార్గదర్శకం: క్రమమైన నిద్ర, సమతుల్య ఆహారం, పొగాకు నివారణ మరియు పిల్లల టీకాలు పాటించండి; మానసిక సహాయానికి 14416 కు కాల్ చేయండి.',
      },
      'ml-IN': {
        title: 'മാനസികാരോഗ്യം (14416), വാക്സിൻ, സ്ക്രീനിംഗ്',
        text: 'പരിശോധിച്ച MoHFW / WHO / ICMR മാർഗ്ഗനിർദ്ദേശം: കൃത്യമായ ഉറക്കം, സമീകൃതാഹാരം, പുകയില വർജ്ജനം, കുട്ടികളുടെ വാക്സിൻ എന്നിവ പാലിക്കുക; മാനസിക സഹായത്തിന് 14416 വിളിക്കുക.',
      },
    },
  },
];
