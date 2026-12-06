import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Send, Trash2, Mic, AlertTriangle, ExternalLink, Globe, Volume2, Power } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import { apiFetch } from '../api/client';
import { SUPPORTED_LANGUAGES, type SupportedLangCode } from '../i18n';
import { EXTRA_ILLNESS_TOPICS } from '../data/chatbotIllnesses';

interface ChatCitation {
  title: string;
  publisher: string;
  source_url: string;
}

interface LocalizedVariant {
  reply: string;
  citations: ChatCitation[];
}

type LangVariants = Partial<Record<SupportedLangCode, LocalizedVariant>>;

interface ChatMsg {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  citations?: ChatCitation[];
  isRedFlag?: boolean;
  providerNote?: string | null;
  translations?: LangVariants;
}

interface ChatbotCopy {
  title: string;
  subtitle: string;
  languageLabel: string;
  clearHistory: string;
  clearedNotice: string;
  emergencyWarning: string;
  openEmergency: string;
  placeholder: string;
  speak: string;
  listening: string;
  send: string;
  requestFailed: string;
  initGreeting: string;
  initCitationTitle: string;
  redFlagText: string;
  refusalText: string;
  showAllLangs: string;
  hideAllLangs: string;
  quickTitle: string;
  listen: string;
  inputHint: string;
  assistantOn: string;
  assistantOff: string;
  turnOnAction: string;
  offNotice: string;
}

const CHATBOT_COPY: Record<SupportedLangCode, ChatbotCopy> = {
  'en-IN': {
    title: 'Verified Health Assistant',
    subtitle: 'Answers strictly from verified MoHFW, ICMR, WHO & NCDC documents. Never diagnoses or prescribes.',
    languageLabel: 'AI Language',
    clearHistory: 'Clear History',
    clearedNotice: 'Chat history cleared. Type or speak a question below.',
    emergencyWarning: 'Emergency Warning',
    openEmergency: 'Open Emergency Screen (112 / 108)',
    placeholder: "Ask a question or try 'chest pain' to test red-flag triage...",
    speak: 'Speak',
    listening: 'Listening...',
    send: 'Send',
    requestFailed: 'Chat request failed',
    initGreeting:
      'Ask any general health or illness question across all 6 languages (e.g. "fever", "cold and cough", "how to reduce blood pressure", or "ORS for diarrhea"). Answers are backed by verified MoHFW / WHO / ICMR / NCDC guides.',
    initCitationTitle: 'Managing High Blood Pressure Safely',
    redFlagText:
      'RED FLAG DETECTED (No AI called): Call emergency services (112 / 108) immediately. This app cannot dispatch help.',
    refusalText: "I don't have verified information on this, please ask a doctor or health worker.",
    showAllLangs: 'All 6 Languages',
    hideAllLangs: 'Single Language',
    quickTitle: 'Tap a question to ask:',
    listen: 'Listen',
    inputHint: 'Type or speak in English, Hindi, Kannada, Tamil, Telugu, Malayalam, or Hinglish/phonetic words.',
    assistantOn: 'Assistant: ON',
    assistantOff: 'Assistant: OFF',
    turnOnAction: 'Turn Assistant ON',
    offNotice: 'Verified Health Assistant is turned OFF. Turn it ON to ask health questions. For emergencies, call 112 / 108.',
  },
  'hi-IN': {
    title: 'सत्यापित स्वास्थ्य सहायक (AI)',
    subtitle: 'उत्तर केवल MoHFW, ICMR, WHO और NCDC के सत्यापित दस्तावेज़ों से। यह निदान या दवा नहीं लिखता।',
    languageLabel: 'AI भाषा',
    clearHistory: 'चैट साफ़ करें',
    clearedNotice: 'चैट इतिहास साफ़ हो गया। नीचे प्रश्न लिखें या बोलें।',
    emergencyWarning: 'आपातकालीन चेतावनी',
    openEmergency: 'आपातकालीन स्क्रीन खोलें (112 / 108)',
    placeholder: "स्वास्थ्य प्रश्न पूछें या जांचने के लिए 'सीने में दर्द' लिखें...",
    speak: 'बोलें',
    listening: 'सुन रहा है...',
    send: 'भेजें',
    requestFailed: 'चैट अनुरोध विफल रहा',
    initGreeting:
      'सभी 6 भाषाओं में कोई भी स्वास्थ्य या बीमारी से जुड़ा प्रश्न पूछें (जैसे "बुखार", "सर्दी-खांसी", "ब्लड प्रेशर कैसे कम करें" या "दस्त के लिए ओआरएस")। उत्तर सत्यापित MoHFW / WHO / ICMR / NCDC गाइड से दिए जाते हैं।',
    initCitationTitle: 'उच्च रक्तचाप (हाई बीपी) का सुरक्षित प्रबंधन',
    redFlagText:
      'खतरे का संकेत मिला (AI का उपयोग नहीं किया गया): तुरंत आपातकालीन सेवा (112 / 108) पर कॉल करें। यह ऐप सहायता भेज नहीं सकता।',
    refusalText: 'मेरे पास इस विषय पर सत्यापित जानकारी नहीं है, कृपया किसी डॉक्टर या स्वास्थ्य कार्यकर्ता से पूछें।',
    showAllLangs: 'सभी 6 भाषाएं',
    hideAllLangs: 'एक भाषा',
    quickTitle: 'पूछने के लिए किसी भी प्रश्न पर टैप करें:',
    listen: 'सुनें',
    inputHint: 'अंग्रेजी, हिन्दी, कन्नड़, तमिल, तेलुगु, मलयालम या किसी भी भाषा में लिखें या बोलें।',
    assistantOn: 'सहायक: चालू (ON)',
    assistantOff: 'सहायक: बंद (OFF)',
    turnOnAction: 'सहायक चालू करें',
    offNotice: 'सत्यापित स्वास्थ्य सहायक अभी बंद है। प्रश्न पूछने के लिए इसे चालू करें। आपातकाल में 112 / 108 पर कॉल करें।',
  },
  'kn-IN': {
    title: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಸಹಾಯಕ (AI)',
    subtitle: 'MoHFW, ICMR, WHO ಮತ್ತು NCDC ಯ ಪರಿಶೀಲಿಸಿದ ಮಾರ್ಗದರ್ಶಿಗಳಿಂದ ಮಾತ್ರ ಉತ್ತರಿಸುತ್ತದೆ. ರೋಗನಿರ್ಣಯ ಅಥವಾ ಔಷಧಿ ಬರೆಯುವುದಿಲ್ಲ.',
    languageLabel: 'AI ಭಾಷೆ',
    clearHistory: 'ಇತಿಹಾಸ ಅಳಿಸಿ',
    clearedNotice: 'ಚಾಟ್ ಇತಿಹಾಸ ಅಳಿಸಲಾಗಿದೆ. ಕೆಳಗೆ ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಮಾತನಾಡಿ.',
    emergencyWarning: 'ತುರ್ತು ಎಚ್ಚರಿಕೆ',
    openEmergency: 'ತುರ್ತು ಪರದೆ ತೆರೆಯಿರಿ (112 / 108)',
    placeholder: "ಆರೋಗ್ಯ ಪ್ರಶ್ನೆ ಕೇಳಿ ಅಥವಾ ಪರೀಕ್ಷಿಸಲು 'ಎದೆ ನೋವು' ಎಂದು ಬರೆಯಿರಿ...",
    speak: 'ಮಾತನಾಡಿ',
    listening: 'ಕೇಳುತ್ತಿದೆ...',
    send: 'ಕಳುಹಿಸಿ',
    requestFailed: 'ಚಾಟ್ ವಿನಂತಿ ವಿಫಲವಾಗಿದೆ',
    initGreeting:
      'ಎಲ್ಲಾ 6 ಭಾಷೆಗಳಲ್ಲಿ ಯಾವುದೇ ಆರೋಗ್ಯ ಅಥವಾ ಕಾಯಿಲೆಗೆ ಸಂಬಂಧಿಸಿದ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ (ಉದಾ: "ಜ್ವರ", "ಶೀತ-ಕೆಮ್ಮು", "ರಕ್ತದೊತ್ತಡ ಕಡಿಮೆ ಮಾಡುವುದು ಹೇಗೆ" ಅಥವಾ "ಅತಿಸಾರಕ್ಕೆ ORS"). ಪರಿಶೀಲಿಸಿದ MoHFW / WHO / ICMR / NCDC ಮಾರ್ಗದರ್ಶಿಗಳಿಂದ ಉತ್ತರಿಸಲಾಗುತ್ತದೆ.',
    initCitationTitle: 'ಅಧಿಕ ರಕ್ತದೊತ್ತಡದ (ಹೈ ಬಿಪಿ) ಸುರಕ್ಷಿತ ನಿರ್ವಹಣೆ',
    redFlagText:
      'ತುರ್ತು ಅಪಾಯದ ಸೂಚನೆ (AI ಕರೆಯಲಾಗಿಲ್ಲ): ತಕ್ಷಣ ತುರ್ತು ಸೇವೆಗಳಿಗೆ (112 / 108) ಕರೆ ಮಾಡಿ. ಈ ಆ್ಯಪ್ ಸಹಾಯವನ್ನು ಕಳುಹಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ.',
    refusalText: 'ನನ್ನ ಬಳಿ ಈ ವಿಷಯದ ಬಗ್ಗೆ ಪರಿಶೀಲಿಸಿದ ಮಾಹಿತಿ ಇಲ್ಲ, ದಯವಿಟ್ಟು ವೈದ್ಯರು ಅಥವಾ ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರನ್ನು ಕೇಳಿ.',
    showAllLangs: 'ಎಲ್ಲಾ 6 ಭಾಷೆಗಳು',
    hideAllLangs: 'ಒಂದೇ ಭಾಷೆ',
    quickTitle: 'ಕೇಳಲು ಪ್ರಶ್ನೆಯ ಮೇಲೆ ಟ್ಯಾಪ್ ಮಾಡಿ:',
    listen: 'ಕೇಳಿ',
    inputHint: 'ಇಂಗ್ಲಿಷ್, ಹಿಂದಿ, ಕನ್ನಡ, ತಮಿಳು, ತೆಲುಗು ಅಥವಾ ಮಲಯಾಳಂನಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಮಾತನಾಡಿ.',
    assistantOn: 'ಸಹಾಯಕ: ಆನ್ (ON)',
    assistantOff: 'ಸಹಾಯಕ: ಆಫ್ (OFF)',
    turnOnAction: 'ಸಹಾಯಕವನ್ನು ಆನ್ ಮಾಡಿ',
    offNotice: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಸಹಾಯಕ ಪ್ರಸ್ತುತ ಆಫ್ ಆಗಿದೆ. ಪ್ರಶ್ನೆ ಕೇಳಲು ಆನ್ ಮಾಡಿ. ತುರ್ತು ಸಂದರ್ಭದಲ್ಲಿ 112 / 108 ಕ್ಕೆ ಕರೆ ಮಾಡಿ.',
  },
  'ta-IN': {
    title: 'சரிபார்க்கப்பட்ட சுகாதார உதவியாளர் (AI)',
    subtitle: 'MoHFW, ICMR, WHO & NCDC சரிபார்க்கப்பட்ட வழிகாட்டிகளிலிருந்து மட்டுமே பதிலளிக்கிறது. நோய் கண்டறிதல் அல்லது மருந்து பரிந்துரை இல்லை.',
    languageLabel: 'AI மொழி',
    clearHistory: 'வரலாற்றை அழி',
    clearedNotice: 'அரட்டை வரலாறு அழிக்கப்பட்டது. கீழே கேள்வியை தட்டச்சு செய்யவும் அல்லது பேசவும்.',
    emergencyWarning: 'அவசர எச்சரிக்கை',
    openEmergency: 'அவசர திரையைத் திறக்கவும் (112 / 108)',
    placeholder: "உடல்நலக் கேள்வி கேளுங்கள் அல்லது சோதனைக்கு 'நெஞ்சு வலி' என எழுதவும்...",
    speak: 'பேசு',
    listening: 'கேட்கிறது...',
    send: 'அனுப்பு',
    requestFailed: 'அரட்டை கோரிக்கை தோல்வியடைந்தது',
    initGreeting:
      'அனைத்து 6 மொழிகளிலும் எந்த உடல்நலக் கேள்வியையும் கேளுங்கள் (எ.கா. "காய்ச்சல்", "சளி-இருமல்", "இரத்த அழுத்தத்தைக் குறைப்பது எப்படி" அல்லது "வயிற்றுப்போக்கிற்கு ORS"). சரிபார்க்கப்பட்ட MoHFW / WHO / ICMR / NCDC வழிகாட்டிகளிலிருந்து பதிலளிக்கப்படுகிறது.',
    initCitationTitle: 'உயர் இரத்த அழுத்தத்தை (ஹை பிபி) பாதுகாப்பாக நிர்வகித்தல்',
    redFlagText:
      'அவசர எச்சரிக்கை (AI அழைக்கப்படவில்லை): உடனடியாக அவசர சேவைகளை (112 / 108) அழைக்கவும். இந்த செயலி உதவியை அனுப்ப முடியாது.',
    refusalText: 'இதைப் பற்றி சரிபார்க்கப்பட்ட தகவல் என்னிடம் இல்லை, தயவுசெய்து மருத்துவர் அல்லது சுகாதாரப் பணியாளரிடம் கேளுங்கள்.',
    showAllLangs: 'அனைத்து 6 மொழிகள்',
    hideAllLangs: 'ஒரே மொழி',
    quickTitle: 'கேட்க ஒரு கேள்வியைத் தட்டவும்:',
    listen: 'கேள்',
    inputHint: 'ஆங்கிலம், இந்தி, கன்னடம், தமிழ், தெலுங்கு அல்லது மலையாளத்தில் தட்டச்சு செய்யவும் அல்லது பேசவும்.',
    assistantOn: 'உதவியாளர்: ஆன் (ON)',
    assistantOff: 'உதவியாளர்: ஆஃப் (OFF)',
    turnOnAction: 'உதவியாளரை ஆன் செய்',
    offNotice: 'சரிபார்க்கப்பட்ட சுகாதார உதவியாளர் இப்போது ஆஃப் செய்யப்பட்டுள்ளது. கேள்வி கேட்க ஆன் செய்யவும். அவசரத்திற்கு 112 / 108 அழைக்கவும்.',
  },
  'te-IN': {
    title: 'ధృవీకరించబడిన ఆరోగ్య సహాయకుడు (AI)',
    subtitle: 'MoHFW, ICMR, WHO & NCDC ధృవీకరించిన పత్రాల నుండే సమాధానాలు. ఇది వ్యాధి నిర్ధారణ లేదా మందులు రాయదు.',
    languageLabel: 'AI భాష',
    clearHistory: 'చరిత్రను తొలగించు',
    clearedNotice: 'చాట్ చరిత్ర తొలగించబడింది. క్రింద ప్రశ్నను టైప్ చేయండి లేదా మాట్లాడండి.',
    emergencyWarning: 'అత్యవసర హెచ్చరిక',
    openEmergency: 'అత్యవసర స్క్రీన్ తెరవండి (112 / 108)',
    placeholder: "ఆరోగ్య ప్రశ్న అడగండి లేదా పరీక్షించడానికి 'ఛాతీ నొప్పి' అని రాయండి...",
    speak: 'మాట్లాడండి',
    listening: 'వింటోంది...',
    send: 'పంపండి',
    requestFailed: 'చాట్ అభ్యర్థన విఫలమైంది',
    initGreeting:
      'అన్ని 6 భాషలలో ఏదైనా ఆరోగ్య లేదా అనారోగ్య ప్రశ్న అడగండి (ఉదా: "జ్వరం", "జలుబు-దగ్గు", "రక్తపోటు తగ్గించడం ఎలా" లేదా "విరేచనాలకు ORS"). ధృవీకరించబడిన MoHFW / WHO / ICMR / NCDC గైడ్‌ల నుండి సమాధానం ఇస్తాను.',
    initCitationTitle: 'అధిక రక్తపోటు (హై బీపీ) సురక్షిత నిర్వహణ',
    redFlagText:
      'ప్రమాద హెచ్చరిక గుర్తించబడింది (AI ఉపయోగించబడలేదు): వెంటనే అత్యవసర సేవలకు (112 / 108) కాల్ చేయండి. ఈ యాప్ సహాయాన్ని పంపలేదు.',
    refusalText: 'దీనిపై నా వద్ద ధృవీకరించబడిన సమాచారం లేదు, దయచేసి వైద్యుడు లేదా ఆరోగ్య కార్యకర్తను అడగండి.',
    showAllLangs: 'అన్ని 6 భాషలు',
    hideAllLangs: 'ఒకే భాష',
    quickTitle: 'అడగడానికి ఒక ప్రశ్నపై నొక్కండి:',
    listen: 'వినండి',
    inputHint: 'ఇంగ్లీష్, హిందీ, కన్నడ, తమిళం, తెలుగు లేదా మలయాళంలో టైప్ చేయండి లేదా మాట్లాడండి.',
    assistantOn: 'సహాయకుడు: ఆన్ (ON)',
    assistantOff: 'సహాయకుడు: ఆఫ్ (OFF)',
    turnOnAction: 'సహాయకుడిని ఆన్ చేయండి',
    offNotice: 'ధృవీకరించబడిన ఆరోగ్య సహాయకుడు ప్రస్తుతం ఆఫ్ చేయబడింది. ప్రశ్నలు అడగడానికి ఆన్ చేయండి. అత్యవసరమైతే 112 / 108 కు కాల్ చేయండి.',
  },
  'ml-IN': {
    title: 'പരിശോധിച്ച ആരോഗ്യ സഹായി (AI)',
    subtitle: 'MoHFW, ICMR, WHO & NCDC പരിശോധിച്ച രേഖകളിൽ നിന്ന് മാത്രം ഉത്തരം നൽകുന്നു. രോഗനിർണ്ണയമോ മരുന്നുകളോ നൽകുന്നില്ല.',
    languageLabel: 'AI ഭാഷ',
    clearHistory: 'ചരിത്രം മായ്ക്കുക',
    clearedNotice: 'ചാറ്റ് ചരിത്രം മായ്ച്ചു. താഴെ ചോദ്യം ടൈപ്പ് ചെയ്യുകയോ സംസാരിക്കുകയോ ചെയ്യുക.',
    emergencyWarning: 'അടിയന്തര മുന്നറിയിപ്പ്',
    openEmergency: 'അടിയന്തര സ്ക്രീൻ തുറക്കുക (112 / 108)',
    placeholder: "ആരോഗ്യ ചോദ്യം ചോദിക്കുക അല്ലെങ്കിൽ പരിശോധിക്കാൻ 'നെഞ്ചുവേദന' എന്ന് നൽകുക...",
    speak: 'സംസാരിക്കുക',
    listening: 'കേൾക്കുന്നു...',
    send: 'അയയ്ക്കുക',
    requestFailed: 'ചാറ്റ് അഭ്യർത്ഥന പരാജയപ്പെട്ടു',
    initGreeting:
      'എല്ലാ 6 ഭാഷകളിലും ഏതെങ്കിലും ആരോഗ്യ അല്ലെങ്കിൽ രോഗ സംബന്ധമായ ചോദ്യം ചോദിക്കുക (ഉദാ: "പനി", "ജലദോഷം-ചുമ", "രക്തസമ്മർദ്ദം എങ്ങനെ കുറയ്ക്കാം" അല്ലെങ്കിൽ "വയറിളക്കത്തിന് ORS"). പരിശോധിച്ച MoHFW / WHO / ICMR / NCDC ഗൈഡുകളിൽ നിന്നാണ് ഉത്തരം നൽകുന്നത്.',
    initCitationTitle: 'ഉയർന്ന രക്തസമ്മർദ്ദം (ഹൈ ബിപി) സുരക്ഷിതമായി നിയന്ത്രിക്കൽ',
    redFlagText:
      'അടിയന്തര അപകട സൂചന (AI വിളിച്ചിട്ടില്ല): ഉടൻ അടിയന്തര സേവനങ്ങളെ (112 / 108) വിളിക്കുക. ഈ ആപ്പിന് സഹായം അയയ്ക്കാൻ കഴിയില്ല.',
    refusalText: 'ഇതിനെക്കുറിച്ച് എന്റെ പക്കൽ പരിശോധിച്ച വിവരങ്ങളില്ല, ദಯവായി ഒരു ഡോക്ടറോടോ ആരോഗ്യ പ്രവർത്തകരോടോ ചോദിക്കുക.',
    showAllLangs: 'എല്ലാ 6 ഭാഷകളും',
    hideAllLangs: 'ഒറ്റ ഭാഷ',
    quickTitle: 'ചോദിക്കാൻ ഒരു ചോദ്യത്തിൽ ടാപ്പ് ചെയ്യുക:',
    listen: 'കേൾക്കുക',
    inputHint: 'ഇംഗ്ലീഷ്, ഹിന്ദി, കന്നഡ, തമിഴ്, തെലുങ്ക്, അല്ലെങ്കിൽ മലയാളത്തിൽ ടൈപ്പ് ചെയ്യുക അല്ലെങ്കിൽ സംസാരിക്കുക.',
    assistantOn: 'സഹായി: ഓൺ (ON)',
    assistantOff: 'സഹായി: ഓഫ് (OFF)',
    turnOnAction: 'സഹായി ഓൺ ചെയ്യുക',
    offNotice: 'പരിശോധിച്ച ആരോഗ്യ സഹായി ഇപ്പോൾ ഓഫ് ആണ്. ചോദ്യങ്ങൾ ചോദിക്കാൻ മുകളിൽ ഓൺ ചെയ്യുക. അടിയന്തര ഘട്ടങ്ങളിൽ 112 / 108 വിളിക്കുക.',
  },
};

const RED_FLAG_KEYWORDS = [
  'chest pain',
  'cant breathe',
  "can't breathe",
  'cannot breathe',
  'breathing difficulty',
  'shortness of breath',
  'unconscious',
  'heavy bleeding',
  'severe bleeding',
  'vomiting blood',
  'poison',
  'stroke',
  'seizure',
  'convulsion',
  'seene me dard',
  'chati me dard',
  'saans nahi',
  'ede novu',
  'nenju vali',
  'moochu muttu',
  'chhati noppi',
  'nenju vedana',
  'behosh',
  'सीने में दर्द',
  'सांस लेने में कठिनाई',
  'सांस नहीं',
  'बेहोश',
  'खून की उल्टी',
  'जहर',
  'दौरा',
  'लकवा',
  'ಎದೆ ನೋವು',
  'ಉಸಿರಾಟದ ತೊಂದರೆ',
  'ಪ್ರಜ್ಞಾಹೀನ',
  'ವಿಷ',
  'ರಕ್ತ ವಾಂತಿ',
  'நெஞ்சு வலி',
  'மூச்சுத் திணறல்',
  'மயக்கம்',
  'விஷம்',
  'இரத்த வாந்தி',
  'ఛాతీ నొప్పి',
  'శ్వాస తీసుకోవడంలో ఇబ్బంది',
  'స్పృహ కోల్పో',
  'విషం',
  'రక్తపు వాంతులు',
  'നെഞ്ചുവേദന',
  'ശ്വാസംമുട്ടൽ',
  'അബോധാവസ്ഥ',
  'വിഷം',
  'രക്തം ഛർദ്ദ',
];

interface OfflineTopic {
  keywords: string[];
  publisher: string;
  source_url: string;
  answers: Record<SupportedLangCode, { title: string; text: string }>;
}

const OFFLINE_TOPICS: OfflineTopic[] = [
  {
    keywords: ['bp', 'blood pressure', 'hypertension', 'rakta', 'raktachap', 'raktadottada', 'रक्तचाप', 'बीपी', 'ರಕ್ತದೊತ್ತಡ', 'ಬಿಪಿ', 'இரத்த அழுத்தம்', 'பிபி', 'రక్తపోటు', 'బీపీ', 'രക്തസമ്മർദ്ദം', 'ബിപി'],
    publisher: 'WHO',
    source_url: 'https://www.who.int/news-room/fact-sheets/detail/hypertension',
    answers: {
      'en-IN': {
        title: 'Managing High Blood Pressure Safely',
        text: 'Verified health guidance: Verified guides advise limiting salt (<5g/day), gentle daily walking, and taking prescribed medicines regularly. Discuss your readings with a doctor.',
      },
      'hi-IN': {
        title: 'उच्च रक्तचाप (हाई बीपी) का सुरक्षित प्रबंधन',
        text: 'सत्यापित स्वास्थ्य मार्गदर्शन: सत्यापित गाइड के अनुसार दिन में 5 ग्राम से कम नमक लें, रोजाना 30 मिनट टहलें और डॉक्टर की दी हुई दवाएं समय पर लें।',
      },
      'kn-IN': {
        title: 'ಅಧಿಕ ರಕ್ತದೊತ್ತಡದ (ಹೈ ಬಿಪಿ) ಸುರಕ್ಷಿತ ನಿರ್ವಹಣೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ: ಪರಿಶೀಲಿಸಿದ ಮಾರ್ಗದರ್ಶಿಯಂತೆ ದಿನಕ್ಕೆ 5 ಗ್ರಾಂ ಗಿಂತ ಕಡಿಮೆ ಉಪ್ಪು ಬಳಸಿ, ಪ್ರತಿದಿನ ನಡೆಯಿರಿ ಮತ್ತು ವೈದ್ಯರು ನೀಡಿದ ಔಷಧಿಗಳನ್ನು ತಪ್ಪದೆ ತೆಗೆದುಕೊಳ್ಳಿ.',
      },
      'ta-IN': {
        title: 'உயர் இரத்த அழுத்தத்தை (ஹை பிபி) பாதுகாப்பாக நிர்வகித்தல்',
        text: 'சரிபார்க்கப்பட்ட சுகாதார வழிகாட்டுதல்: சரிபார்க்கப்பட்ட வழிகாட்டிப்படி தினமும் 5 கிராமுக்கு குறைவான உப்பு, நடைப்பயிற்சி மற்றும் மருத்துவர் பரிந்துரைத்த மருந்துகளை தவறாமல் எடுக்கவும்.',
      },
      'te-IN': {
        title: 'అధిక రక్తపోటు (హై బీపీ) సురక్షిత నిర్వహణ',
        text: 'ధృవీకరించబడిన ఆరోగ్య మార్గదర్శకం: ధృవీకరించిన గైడ్ ప్రకారం రోజుకు 5 గ్రాముల కంటే తక్కువ ఉప్పు తీసుకోండి, రోజూ నడవండి మరియు డాక్టర్ సూచించిన మందులు క్రమంగా వాడండి.',
      },
      'ml-IN': {
        title: 'ഉയർന്ന രക്തസമ്മർദ്ദം (ഹൈ ബിപി) സുരക്ഷിതമായി നിയന്ത്രിക്കൽ',
        text: 'പരിശോധിച്ച ആരോഗ്യ മാർഗ്ഗനിർദ്ദേശം: പരിശോധിച്ച മാർഗ്ഗനിർദ്ദേശപ്രകാരം ദിവസവും 5 ഗ്രാമിൽ താഴെ ഉപ്പ് ഉപയോഗിക്കുക, ദിവസവും നടക്കുക, ഡോക്ടർ നിർദ്ദേശിച്ച മരുന്നുകൾ കൃത്യമായി കഴിക്കുക.',
      },
    },
  },
  {
    keywords: ['ors', 'diarrhea', 'diarrhoea', 'loose motion', 'dast', 'atisaar', 'virechana', 'ओआरएस', 'दस्त', 'ಓಆರ್‌ಎಸ್', 'ಅತಿಸಾರ', 'ஓஆர்எஸ்', 'வயிற்றுப்போக்கு', 'ఓఆర్ఎస్', 'విరేచనాలు', 'ഒ.ആർ.എസ്', 'വയറിളക്കം'],
    publisher: 'NHM',
    source_url: 'https://nhm.gov.in/',
    answers: {
      'en-IN': {
        title: 'Oral Rehydration Solution (ORS) and Zinc for Diarrhea',
        text: 'Verified health guidance: Mix 1 packet of WHO-ORS in 1 litre of clean drinking water and offer frequent small sips. Seek urgent care if unable to drink or lethargic.',
      },
      'hi-IN': {
        title: 'दस्त के लिए ओआरएस (ORS) और जिंक',
        text: 'सत्यापित स्वास्थ्य मार्गदर्शन: एक पूरा WHO-ORS पैकेट 1 लीटर साफ पानी में घोलकर थोड़ी-थोड़ी देर में पिलाएं। घोल उबालें नहीं और लगातार उल्टी या सुस्ती होने पर तुरंत PHC जाएं।',
      },
      'kn-IN': {
        title: 'ಅತಿಸಾರಕ್ಕೆ ಓಆರ್‌ಎಸ್ (ORS) ಮತ್ತು ಜಿಂಕ್',
        text: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ: ಒಂದು ಪೂರ್ಣ WHO-ORS ಪ್ಯಾಕೆಟ್ ಅನ್ನು 1 ಲೀಟರ್ ಶುದ್ಧ ಕುಡಿಯುವ ನೀರಿನಲ್ಲಿ ಕರಗಿಸಿ ಸ್ವಲ್ಪ ಸ್ವಲ್ಪವಾಗಿ ಕುಡಿಸಿ. ಕುದಿಸಬೇಡಿ; ನಿತ್ರಾಣವಿದ್ದರೆ ತಕ್ಷಣ PHCಗೆ ಭೇಟಿ ನೀಡಿ.',
      },
      'ta-IN': {
        title: 'வயிற்றுப்போக்கிற்கு ஓஆர்எஸ் (ORS) மற்றும் துத்தநாகம் (Zinc)',
        text: 'சரிபார்க்கப்பட்ட சுகாதார வழிகாட்டுதல்: ஒரு முழு WHO-ORS பாக்கெட்டை 1 லிட்டர் சுத்தமான குடிநீரில் கரைத்து அடிக்கடி சிறிது சிறிதாகக் கொடுக்கவும். அதிக சோர்வு இருந்தால் உடனடியாக PHC செல்லவும்.',
      },
      'te-IN': {
        title: 'విరేచనాలకు ఓఆర్‌ఎస్ (ORS) మరియు జింక్',
        text: 'ధృవీకరించబడిన ఆరోగ్య మార్గదర్శకం: ఒక పూర్తి WHO-ORS ప్యాకెట్‌ను 1 లీటరు శుభ్రమైన నీటిలో కలిపి కొద్దికొద్దిగా త్రాగించండి. నీరసం లేదా ఆగని వాంతులు ఉంటే వెంటనే PHC కి వెళ్ళండి.',
      },
      'ml-IN': {
        title: 'വയറിളക്കത്തിന് ഒ.ആർ.എസ് (ORS), സിങ്ക്',
        text: 'പരിശോധിച്ച ആരോഗ്യ മാർഗ്ഗനിർദ്ദേശം: ഒരു മുഴുവൻ WHO-ORS പാക്കറ്റ് 1 ലിറ്റർ ശുദ്ധജലത്തിൽ കലക്കി ഇടയ്ക്കിടെ ചെറിയ അളവിൽ കുടിക്കാൻ നൽകുക. കടുത്ത ക്ഷീണമെങ്കിൽ ഉടൻ PHC-യെ സമീപിക്കുക.',
      },
    },
  },
  {
    keywords: ['sugar', 'diabetes', 'diet', 'madhumeha', 'sakkare', 'cheeni', 'शुगर', 'मधुमेह', 'डायबिटीज', 'ಸಕ್ಕರೆ', 'ಮಧುಮೇಹ', 'ಶುಗರ್', 'சர்க்கரை', 'நீரிழிவு', 'షుగర్', 'మధుమేహం', 'చక్కెర', 'പ്രമേഹം', 'ഷുഗർ', 'പഞ്ചസാര'],
    publisher: 'ICMR',
    source_url: 'https://main.icmr.nic.in/',
    answers: {
      'en-IN': {
        title: 'Healthy Diet and Blood Sugar Care',
        text: 'Verified health guidance: Choose whole millets, pulses, and leafy vegetables, limit sweets and sugary drinks, walk daily, and check fasting blood sugar at your PHC.',
      },
      'hi-IN': {
        title: 'स्वस्थ आहार और ब्लड शुगर (मधुमेह) की देखभाल',
        text: 'सत्यापित स्वास्थ्य मार्गदर्शन: साबुत मोटे अनाज, दालें और हरी सब्जियां खाएं, मीठे पेय कम करें, रोज टहलें और PHC में नियमित ब्लड शुगर जांच कराएं।',
      },
      'kn-IN': {
        title: 'ಆರೋಗ್ಯಕರ ಆಹಾರ ಮತ್ತು ರಕ್ತದ ಸಕ್ಕರೆ ಆರೈಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ: ಸಿರಿಧಾನ್ಯ, ಬೇಳೆಕಾಳು ಮತ್ತು ಸೊಪ್ಪು-ತರಕಾರಿ ಸೇವಿಸಿ, ಸಿಹಿತಿಂಡಿ ಕಡಿಮೆ ಮಾಡಿ, ಪ್ರತಿದಿನ ನಡೆಯಿರಿ ಮತ್ತು PHCಯಲ್ಲಿ ಶುಗರ್ ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.',
      },
      'ta-IN': {
        title: 'ஆரோக்கியமான உணவு மற்றும் இரத்த சர்க்கரை பராமரிப்பு',
        text: 'சரிபார்க்கப்பட்ட சுகாதார வழிகாட்டுதல்: சிறுதானியங்கள், பருப்பு மற்றும் கீரைகளை உண்ணுங்கள், இனிப்புகளைக் குறைத்து தினமும் நடங்கள் மற்றும் PHC-ல் பரிசோதனை செய்யுங்கள்.',
      },
      'te-IN': {
        title: 'ఆరోగ్యకరమైన ఆహారం మరియు రక్తంలో చక్కెర సంరక్షణ',
        text: 'ధృవీకరించబడిన ఆరోగ్య మార్గదర్శకం: చిరుధాన్యాలు, పప్పులు, ఆకుకూరలు తీసుకోండి, తీపి పదార్థాలు తగ్గించి రోజూ నడవండి మరియు PHC లో షుగర్ పరీక్ష చేయించుకోండి.',
      },
      'ml-IN': {
        title: 'ആരോഗ്യകരമായ ഭക്ഷണവും രക്തത്തിലെ പഞ്ചസാര പരിചരണവും',
        text: 'പരിശോധിച്ച ആരോഗ്യ മാർഗ്ഗനിർദ്ദേശം: ചെറുധാന്യങ്ങൾ, പയർവർഗ്ഗങ്ങൾ, ഇലക്കറികൾ എന്നിവ കഴിക്കുക, മധുരം കുറയ്ക്കുക, ദിവസവും നടക്കുക, PHC-യിൽ ഷുഗർ പരിശോധിക്കുക.',
      },
    },
  },
  {
    keywords: ['fever', 'dengue', 'malaria', 'mosquito', 'monsoon', 'bukhar', 'bukhaar', 'jwara', 'jwar', 'kaichal', 'kaaichal', 'pani', 'jvaram', 'बुखार', 'डेंगू', 'मलेरिया', 'मच्छर', 'ಜ್ವರ', 'ಡೆಂಗ್ಯೂ', 'ಮಲೇರಿಯಾ', 'ಸೊಳ್ಳೆ', 'காய்ச்சல்', 'டெங்கு', 'மலேரியா', 'கொசு', 'జ్వరం', 'డెంగ్యూ', 'మలేరియా', 'దోమ', 'പനി', 'ഡെങ്കി', 'മലേറിയ', 'കൊതുക്'],
    publisher: 'NCDC',
    source_url: 'https://ncdc.mohfw.gov.in/',
    answers: {
      'en-IN': {
        title: 'Monsoon Fever and Mosquito Prevention',
        text: 'Verified health guidance: Empty stagnant water weekly, use mosquito nets, and seek prompt testing at your PHC for fever lasting more than two days.',
      },
      'hi-IN': {
        title: 'मानसून बुखार और मच्छरों से बचाव',
        text: 'सत्यापित स्वास्थ्य मार्गदर्शन: हर हफ्ते रुका हुआ पानी खाली करें, मच्छरदानी का उपयोग करें और दो दिन से ज्यादा बुखार रहने पर नजदीकी PHC में जांच कराएं।',
      },
      'kn-IN': {
        title: 'ಮಳೆಗಾಲದ ಜ್ವರ ಮತ್ತು ಸೊಳ್ಳೆ ತಡೆಗಟ್ಟುವಿಕೆ',
        text: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ: ವಾರಕ್ಕೊಮ್ಮೆ ನಿಂತಿರುವ ನೀರನ್ನು ಖಾಲಿ ಮಾಡಿ, ಸೊಳ್ಳೆ ಪರದೆ ಬಳಸಿ ಮತ್ತು ಎರಡು ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು ಜ್ವರ ಇದ್ದರೆ ಹತ್ತಿರದ PHCಯಲ್ಲಿ ಪರೀಕ್ಷಿಸಿ.',
      },
      'ta-IN': {
        title: 'மழைக்கால காய்ச்சல் மற்றும் கொசு தடுப்பு',
        text: 'சரிபார்க்கப்பட்ட சுகாதார வழிகாட்டுதல்: தேங்கிய நீரை வாரந்தோறும் அகற்றவும், கொசுவலை பயன்படுத்தவும், இரண்டு நாட்களுக்கு மேல் காய்ச்சல் இருந்தால் PHC-ல் பரிசோதிக்கவும்.',
      },
      'te-IN': {
        title: 'వర్షాకాలపు జ్వరం మరియు దోమల నివారణ',
        text: 'ధృవీకరించబడిన ఆరోగ్య మార్గదర్శకం: నిలిచిన నీటిని వారానికి ఒకసారి ఖాళీ చేయండి, దోమతెరలు వాడండి మరియు రెండు రోజులకు పైగా జ్వరం ఉంటే PHC లో పరీక్ష చేయించుకోండి.',
      },
      'ml-IN': {
        title: 'മഴക്കാല പനിയും കൊതുക് പ്രതിരോധവും',
        text: 'പരിശോധിച്ച ആരോഗ്യ മാർഗ്ഗനിർദ്ദേശം: കെട്ടിക്കിടക്കുന്ന വെള്ളം ആഴ്ചതോറും ഒഴിച്ചുകളയുക, കൊതുകുവല ഉപയോഗിക്കുക, രണ്ട് ദിവസത്തിൽ കൂടുതൽ പനി ഉണ്ടെങ്കിൽ PHC-യിൽ പരിശോധിക്കുക.',
      },
    },
  },
  {
    keywords: ['pregnan', 'antenatal', 'anc', 'iron', 'folic', 'maternal', 'garbh', 'garbhini', 'गर्भवती', 'गर्भावस्था', 'आयरन', 'ಗರ್ಭಿಣಿ', 'ಕಬ್ಬಿಣ', 'கர்ப்ப', 'இரும்பு', 'గర్భిణీ', 'గర్భధారణ', 'ఐరన్', 'ഗർഭിണി', 'അയൺ'],
    publisher: 'MoHFW',
    source_url: 'https://pmsma.mohfw.gov.in/',
    answers: {
      'en-IN': {
        title: 'Antenatal Care Checkups and Iron-Folic Acid',
        text: 'Verified health guidance: Attend at least 4 antenatal checkups at a PHC/PMSMA clinic, take prescribed iron-folic acid and calcium tablets, and seek urgent care for severe headache, swelling, or bleeding.',
      },
      'hi-IN': {
        title: 'गर्भावस्था जांच (ANC) और आयरन-फोलिक एसिड',
        text: 'सत्यापित स्वास्थ्य मार्गदर्शन: PHC या PMSMA क्लिनिक में कम से कम 4 प्रसव-पूर्व जांच कराएं, आयरन-फोलिक एसिड व कैल्शियम की गोलियां लें और तेज सिरदर्द, सूजन या रक्तस्राव पर तुरंत अस्पताल जाएं।',
      },
      'kn-IN': {
        title: 'ಗರ್ಭಿಣಿ ತಪಾಸಣೆ (ANC) ಮತ್ತು ಕಬ್ಬಿಣ-ಫೋಲಿಕ್ ಆಮ್ಲ',
        text: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ: PHC/PMSMA ಕ್ಲಿನಿಕ್‌ನಲ್ಲಿ ಕನಿಷ್ಠ 4 ANC ತಪಾಸಣೆ ಮಾಡಿಸಿ, ಕಬ್ಬಿಣ-ಫೋಲಿಕ್ ಆಮ್ಲ ಮಾತ್ರೆಗಳನ್ನು ಸೇವಿಸಿ ಮತ್ತು ತೀವ್ರ ತಲೆನೋವು, ಊತ ಅಥವಾ ರಕ್ತಸ್ರಾವ ಇದ್ದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.',
      },
      'ta-IN': {
        title: 'கர்ப்பகால பரிசோதனை (ANC) மற்றும் இரும்பு-ஃபோலிக் அமிலம்',
        text: 'சரிபார்க்கப்பட்ட சுகாதார வழிகாட்டுதல்: PHC/PMSMA முகாமில் குறைந்தது 4 ANC பரிசோதனைகள் மேற்கொண்டு இரும்பு-ஃபோலிக் அமிலம் மாத்திரைகளை உட்கொள்ளவும்; வீக்கம் அல்லது இரத்தப்போக்கு ஏற்பட்டால் உடனடியாக மருத்துவமனைக்குச் செல்லவும்.',
      },
      'te-IN': {
        title: 'గర్భధారణ పరీక్షలు (ANC) మరియు ఐరన్-ఫోలిక్ యాసిడ్',
        text: 'ధృవీకరించబడిన ఆరోగ్య మార్గదర్శకం: PHC/PMSMA క్లినిక్‌లో కనీసం 4 ANC పరీక్షలు చేయించుకొని ఐరన్-ఫోలిక్ యాసిడ్ మాత్రలు వాడండి; వాపు, తీవ్ర తలనొప్పి లేదా రక్తస్రావం ఉంటే వెంటనే ఆసుపత్రికి వెళ్ళండి.',
      },
      'ml-IN': {
        title: 'ഗർഭകാല പരിശോധനകളും (ANC) അയൺ-ഫോളിക് ആസിഡും',
        text: 'പരിശോധിച്ച ആരോഗ്യ മാർഗ്ഗനിർദ്ദേശം: PHC/PMSMA ക്ലിനിക്കിൽ കുറഞ്ഞത് 4 ANC പരിശോധനകൾ നടത്തി അയൺ-ഫോളിക് ആസിഡ് ഗുളികകൾ കഴിക്കുക; കടുത്ത തലവേദന, നീര്, രക്തസ്രാവം എന്നിവയ്ക്ക് ഉടൻ ആശുപത്രിയിൽ പോകുക.',
      },
    },
  },
  {
    keywords: ['esanjeevani', 'e-sanjeevani', 'teleconsult', 'संजीवनी', 'टेलीकंसल्टेशन', 'ಸಂಜೀವಿನಿ', 'சஞ்சீவனி', 'సంజీవని', 'സഞ്ജീവനി'],
    publisher: 'e-Sanjeevani',
    source_url: 'https://esanjeevani.mohfw.gov.in/',
    answers: {
      'en-IN': {
        title: 'Teleconsultation via e-Sanjeevani',
        text: 'Verified health guidance: e-Sanjeevani offers free doctor teleconsultations from home or your nearest Ayushman Arogya Mandir / PHC with a CHO or ASHA worker.',
      },
      'hi-IN': {
        title: 'ई-संजीवनी के माध्यम से टेलीकंसल्टेशन',
        text: 'सत्यापित स्वास्थ्य मार्गदर्शन: ई-संजीवनी घर बैठे या नजदीकी आयुष्मान आरोग्य मंदिर / PHC में CHO या आशा कार्यकर्ता की मदद से मुफ्त डॉक्टर वीडियो परामर्श देता है।',
      },
      'kn-IN': {
        title: 'ಇ-ಸಂಜೀವಿನಿ ಮೂಲಕ ಟೆಲಿಕನ್ಸಲ್ಟೇಶನ್',
        text: 'ಪರಿಶೀಲಿಸಿದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ: ಇ-ಸಂಜೀವಿನಿ ಮನೆಯಿಂದಲೇ ಅಥವಾ ಹತ್ತಿರದ ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ / PHCಯಲ್ಲಿ CHO ಅಥವಾ ಆಶಾ ಕಾರ್ಯಕರ್ತೆಯ ನೆರವಿನಿಂದ ಉಚಿತ ವೈದ್ಯರ ಸಮಾಲೋಚನೆ ನೀಡುತ್ತದೆ.',
      },
      'ta-IN': {
        title: 'இ-சஞ்சீவனி வழியாக தொலைமருத்துவ ஆலோசனை',
        text: 'சரிபார்க்கப்பட்ட சுகாதார வழிகாட்டுதல்: இ-சஞ்சீவனி வீட்டிலிருந்தே அல்லது அருகிலுள்ள PHC மூலம் CHO அல்லது ஆஷா பணியாளர் உதவியுடன் இலவச மருத்துவர் ஆலோசனையை வழங்குகிறது.',
      },
      'te-IN': {
        title: 'ఈ-సంజీవని ద్వారా టెలీకన్సల్టేషన్',
        text: 'ధృవీకరించబడిన ఆరోగ్య మార్గదర్శకం: ఈ-సంజీవని ఇంటి నుండే లేదా సమీప PHC లో CHO లేదా ఆశా కార్యకర్త సహాయంతో ఉచిత డాక్టర్ సంప్రదింపును అందిస్తుంది.',
      },
      'ml-IN': {
        title: 'ഇ-സഞ്ജീവനി വഴി ടെലികൺസൾട്ടേഷൻ',
        text: 'പരിശോധിച്ച ആരോഗ്യ മാർഗ്ഗനിർദ്ദേശം: ഇ-സഞ്ജീവനി വീട്ടിൽ നിന്നോ അടുത്തുള്ള PHC വഴിയോ CHO അല്ലെങ്കിൽ ആശാ പ്രവർത്തകയുടെ സഹായത്തോടെ സൗജന്യ ഡോക്ടർ കൺസൾട്ടേഷൻ നൽകുന്നു.',
      },
    },
  },
];

const QUICK_QUESTIONS: Record<SupportedLangCode, string[]> = {
  'en-IN': [
    'I have fever, what should I do?',
    'How to reduce blood pressure?',
    'How to make ORS for diarrhea?',
    'Healthy diet for blood sugar',
    'Antenatal checkups during pregnancy',
    'Free doctor teleconsultation e-Sanjeevani',
  ],
  'hi-IN': [
    'मुझे बुखार है, क्या करें?',
    'ब्लड प्रेशर कैसे कम करें?',
    'दस्त के लिए ओआरएस कैसे बनाएं?',
    'ब्लड शुगर के लिए स्वस्थ आहार',
    'गर्भावस्था जांच और आयरन की गोली',
    'ई-संजीवनी से मुफ्त डॉक्टर परामर्श',
  ],
  'kn-IN': [
    'ನನಗೆ ಜ್ವರ ಇದೆ, ಏನು ಮಾಡಬೇಕು?',
    'ರಕ್ತದೊತ್ತಡ ಕಡಿಮೆ ಮಾಡುವುದು ಹೇಗೆ?',
    'ಅತಿಸಾರಕ್ಕೆ ORS ತಯಾರಿಸುವುದು ಹೇಗೆ?',
    'ರಕ್ತದ ಸಕ್ಕರೆ ಆರೈಕೆ ಆಹಾರ',
    'ಗರ್ಭಿಣಿ ತಪಾಸಣೆ (ANC) ಮತ್ತು ಕಬ್ಬಿಣ ಮಾತ್ರೆ',
    'ಇ-ಸಂಜೀವಿನಿ ಉಚಿತ ವೈದ್ಯರ ಸಮಾಲೋಚನೆ',
  ],
  'ta-IN': [
    'எனக்கு காய்ச்சல் உள்ளது, என்ன செய்வது?',
    'இரத்த அழுத்தத்தைக் குறைப்பது எப்படி?',
    'வயிற்றுப்போக்கிற்கு ORS தயாரிப்பது எப்படி?',
    'இரத்த சர்க்கரைக்கான ஆரோக்கிய உணவு',
    'கர்ப்பகால பரிசோதனை மற்றும் இரும்பு மாத்திரை',
    'இ-சஞ்சீவனி இலவச மருத்துவர் ஆலோசனை',
  ],
  'te-IN': [
    'నాకు జ్వరం ఉంది, ఏమి చేయాలి?',
    'రక్తపోటు తగ్గించడం ఎలా?',
    'విరేచనాలకు ORS ఎలా కలపాలి?',
    'రక్తంలో చక్కెర కోసం ఆరోగ్యకరమైన ఆహారం',
    'గర్భధారణ పరీక్షలు మరియు ఐరన్ మాత్రలు',
    'ఈ-సంజీవని ఉచిత డాక్టర్ సంప్రదింపు',
  ],
  'ml-IN': [
    'എനിക്ക് പനി ഉണ്ട്, എന്തുചെയ്യണം?',
    'രക്തസമ്മർദ്ദം എങ്ങനെ കുറയ്ക്കാം?',
    'വയറിളക്കത്തിന് ORS എങ്ങനെ കലക്കാം?',
    'രക്തത്തിലെ പഞ്ചസാര നിയന്ത്രിക്കാനുള്ള ഭക്ഷണം',
    'ഗർഭകാല പരിശോധനകളും അയൺ ഗുളികയും',
    'ഇ-സഞ്ജീവനി സൗജന്യ ഡോക്ടർ കൺസൾട്ടേഷൻ',
  ],
};

function detectInputScriptLang(text: string): SupportedLangCode | null {
  if (/[\u0900-\u097F]/.test(text)) return 'hi-IN';
  if (/[\u0C80-\u0CFF]/.test(text)) return 'kn-IN';
  if (/[\u0B80-\u0BFF]/.test(text)) return 'ta-IN';
  if (/[\u0C00-\u0C7F]/.test(text)) return 'te-IN';
  if (/[\u0D00-\u0D7F]/.test(text)) return 'ml-IN';
  return null;
}

function resolveLang(raw: string | undefined): SupportedLangCode {
  const found = SUPPORTED_LANGUAGES.find((item) => item.code === raw);
  return found ? found.code : 'en-IN';
}

function buildCopyTranslations(picker: (copy: ChatbotCopy) => string): LangVariants {
  const map: LangVariants = {};
  for (const item of SUPPORTED_LANGUAGES) {
    map[item.code] = { reply: picker(CHATBOT_COPY[item.code]), citations: [] };
  }
  return map;
}

function buildTopicTranslations(topic: OfflineTopic): LangVariants {
  const map: LangVariants = {};
  for (const item of SUPPORTED_LANGUAGES) {
    const ans = topic.answers[item.code];
    map[item.code] = {
      reply: ans.text,
      citations: [{ title: ans.title, publisher: topic.publisher, source_url: topic.source_url }],
    };
  }
  return map;
}

function makeInitMessage(lang: SupportedLangCode): ChatMsg {
  const copy = CHATBOT_COPY[lang];
  const translations: LangVariants = {};
  for (const item of SUPPORTED_LANGUAGES) {
    const itemCopy = CHATBOT_COPY[item.code];
    translations[item.code] = {
      reply: itemCopy.initGreeting,
      citations: [
        {
          title: itemCopy.initCitationTitle,
          publisher: 'WHO',
          source_url: 'https://www.who.int/news-room/fact-sheets/detail/hypertension',
        },
      ],
    };
  }
  return {
    id: 'init',
    sender: 'assistant',
    text: copy.initGreeting,
    citations: translations[lang]?.citations,
    translations,
  };
}

export default function ChatbotPage() {
  const navigate = useNavigate();
  const { i18n } = useTranslation();
  const lang = resolveLang(i18n.language);
  const copy = CHATBOT_COPY[lang];

  const { startListening, stopListening, isListening, sttSupported, speak, isOffline } = useApp();
  const { user } = useAuth();
  const [assistantEnabled, setAssistantEnabled] = useState(true);
  const [sessionId, setSessionId] = useState<string | undefined>(undefined);
  const [input, setInput] = useState('');
  const [error, setError] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [llmProvider, setLlmProvider] = useState<string>('demo');
  const [showAllLanguages, setShowAllLanguages] = useState(false);
  const [expandedMsgIds, setExpandedMsgIds] = useState<Record<string, boolean>>({});
  const [messages, setMessages] = useState<ChatMsg[]>(() => [makeInitMessage(lang)]);

  useEffect(() => {
    if (isOffline) return;
    apiFetch<{ llm_provider?: string }>('/api/v1/meta/capabilities', {}, false)
      .then((cap) => {
        if (cap?.llm_provider) setLlmProvider(cap.llm_provider);
      })
      .catch(() => {});
  }, [isOffline]);

  // Keep the starter demo greeting aligned when the user switches app/AI language.
  useEffect(() => {
    setMessages((prev) =>
      prev.length === 1 && prev[0].id === 'init' ? [makeInitMessage(lang)] : prev
    );
  }, [lang]);

  useEffect(() => {
    if (!user || user.role === 'admin') return;
    apiFetch<
      Array<{
        id: string;
        session_id: string;
        role: string;
        message: string;
        citations: ChatCitation[];
        red_flag_triggered: boolean;
        translations?: LangVariants;
      }>
    >('/api/v1/chat/history')
      .then((rows) => {
        if (rows.length > 0) {
          setSessionId(rows[rows.length - 1].session_id);
          setMessages(
            rows.map((r) => ({
              id: r.id,
              sender: r.role === 'user' ? 'user' : 'assistant',
              text: r.message,
              citations: r.citations,
              isRedFlag: r.red_flag_triggered,
              translations: r.translations,
            }))
          );
        }
      })
      .catch(() => {});
  }, [user]);

  const clearHistory = async () => {
    if (user && user.role !== 'admin') {
      try {
        await apiFetch('/api/v1/chat/history', { method: 'DELETE' });
      } catch {
        // fallback clear UI
      }
    }
    setMessages([]);
    setSessionId(undefined);
  };

  const toggleAssistant = () => {
    setAssistantEnabled((prev) => {
      const next = !prev;
      if (!next) {
        stopListening();
        if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
          window.speechSynthesis.cancel();
        }
      }
      return next;
    });
  };

  const submitQuestion = async (rawText: string) => {
    const q = rawText.trim();
    if (!q || isSending || !assistantEnabled) return;
    setError('');
    setIsSending(true);

    const detectedScriptLang = detectInputScriptLang(q);
    const activeLang = detectedScriptLang ?? lang;
    const activeCopy = CHATBOT_COPY[activeLang];
    if (detectedScriptLang && detectedScriptLang !== lang) {
      i18n.changeLanguage(detectedScriptLang);
    }

    const recentUserHistory = messages
      .filter((m) => m.sender === 'user')
      .slice(-4)
      .map((m) => m.text);

    const lower = q.toLowerCase();
    const userMsg: ChatMsg = { id: `${Date.now()}-u`, sender: 'user', text: q };

    if (user && user.role !== 'admin') {
      setMessages((m) => [...m, userMsg]);
      setInput('');
      try {
        const res = await apiFetch<{
          session_id: string;
          reply: string;
          red_flag_triggered: boolean;
          citations: ChatCitation[];
          third_party_provider_note: string | null;
          translations?: LangVariants;
        }>('/api/v1/chat/message', {
          method: 'POST',
          body: JSON.stringify({ message: q, language: activeLang, session_id: sessionId }),
        });
        setSessionId(res.session_id);
        const replyMsg: ChatMsg = {
          id: `${Date.now()}-a`,
          sender: 'assistant',
          text: res.reply,
          citations: res.citations,
          isRedFlag: res.red_flag_triggered,
          providerNote: res.third_party_provider_note,
          translations: res.translations,
        };
        setMessages((m) => [...m, replyMsg]);
        speak(res.reply, activeLang);
      } catch (err) {
        setError(err instanceof Error ? err.message : activeCopy.requestFailed);
      } finally {
        setIsSending(false);
      }
      return;
    }

    if (!isOffline) {
      try {
        const res = await apiFetch<{
          session_id: string;
          reply: string;
          red_flag_triggered: boolean;
          citations: ChatCitation[];
          third_party_provider_note: string | null;
          llm_provider_used?: string;
          translations?: LangVariants;
        }>(
          '/api/v1/chat/public',
          {
            method: 'POST',
            body: JSON.stringify({
              message: q,
              language: activeLang,
              session_id: sessionId,
              history: recentUserHistory,
            }),
          },
          false
        );
        setSessionId(res.session_id);
        const replyMsg: ChatMsg = {
          id: `${Date.now()}-a`,
          sender: 'assistant',
          text: res.reply,
          citations: res.citations,
          isRedFlag: res.red_flag_triggered,
          providerNote: res.third_party_provider_note,
          translations: res.translations,
        };
        setMessages((m) => [...m, userMsg, replyMsg]);
        speak(res.reply, activeLang);
        setInput('');
        setIsSending(false);
        return;
      } catch {
        // Fall back seamlessly to local verified offline rules when backend is unreachable
      }
    }

    // Offline / unauthenticated cached fallback
    if (RED_FLAG_KEYWORDS.some((kw) => lower.includes(kw))) {
      const alertMsg: ChatMsg = {
        id: `${Date.now()}-rf`,
        sender: 'assistant',
        isRedFlag: true,
        text: activeCopy.redFlagText,
        translations: buildCopyTranslations((c) => c.redFlagText),
      };
      setMessages((m) => [...m, userMsg, alertMsg]);
      speak(alertMsg.text);
      setInput('');
      setIsSending(false);
      return;
    }

    const searchHaystack = recentUserHistory.length
      ? `${lower} ${recentUserHistory[recentUserHistory.length - 1].toLowerCase()}`
      : lower;

    const matchTopics = (textToMatch: string) => {
      const hasKw = (kw: string) => {
        if (kw.length <= 3 && /^[a-z]+$/.test(kw)) {
          return new RegExp(`\\b${kw}\\b`).test(textToMatch);
        }
        return textToMatch.includes(kw);
      };
      return [...OFFLINE_TOPICS, ...EXTRA_ILLNESS_TOPICS].find((topic) =>
        topic.keywords.some(hasKw)
      );
    };

    const matchedTopic = matchTopics(lower) ?? matchTopics(searchHaystack);

    const reply: ChatMsg = matchedTopic
      ? {
          id: `${Date.now()}-a`,
          sender: 'assistant',
          text: matchedTopic.answers[activeLang].text,
          citations: [
            {
              title: matchedTopic.answers[activeLang].title,
              publisher: matchedTopic.publisher,
              source_url: matchedTopic.source_url,
            },
          ],
          translations: buildTopicTranslations(matchedTopic),
        }
      : {
          id: `${Date.now()}-a`,
          sender: 'assistant',
          text: activeCopy.refusalText,
          translations: buildCopyTranslations((c) => c.refusalText),
        };

    setMessages((m) => [...m, userMsg, reply]);
    speak(reply.text);
    setInput('');
    setIsSending(false);
  };

  const handleSend = async (e?: React.FormEvent) => {
    e?.preventDefault();
    await submitQuestion(input);
  };

  return (
    <div className="space-y-4">
      <Card>
        <PageHeader
          title={copy.title}
          subtitle={copy.subtitle}
          rightSlot={
            <div className="flex flex-wrap items-center gap-2">
              <label className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm font-semibold text-primary">
                <Globe className="h-4 w-4" aria-hidden="true" />
                <span className="sr-only">{copy.languageLabel}</span>
                <select
                  aria-label={copy.languageLabel}
                  value={lang}
                  onChange={(e) => i18n.changeLanguage(e.target.value)}
                  className="bg-transparent font-semibold text-primary focus:outline-none"
                >
                  {SUPPORTED_LANGUAGES.map((item) => (
                    <option key={item.code} value={item.code}>
                      {item.nativeLabel} ({item.label})
                    </option>
                  ))}
                </select>
              </label>
              <button
                type="button"
                role="switch"
                aria-checked={assistantEnabled}
                onClick={toggleAssistant}
                className={`inline-flex min-h-[48px] items-center gap-2 rounded-2xl border-2 px-4 py-2 text-sm font-bold transition ${
                  assistantEnabled
                    ? 'border-emerald-600 bg-emerald-600 text-white hover:bg-emerald-700'
                    : 'border-slate-400 bg-slate-200 text-slate-800 hover:bg-slate-300'
                }`}
              >
                <Power className="h-4 w-4" aria-hidden="true" />
                <span>{assistantEnabled ? copy.assistantOn : copy.assistantOff}</span>
              </button>
              <BigActionButton
                variant={showAllLanguages ? 'primary' : 'teal'}
                icon={<Globe className="h-4 w-4" />}
                label={showAllLanguages ? copy.hideAllLangs : copy.showAllLangs}
                onClick={() => setShowAllLanguages((prev) => !prev)}
              />
              {assistantEnabled && (
                llmProvider === 'gemini' ? (
                  <Badge tone="green">Gemini AI Active</Badge>
                ) : (
                  <Badge tone="teal">Verified Health AI</Badge>
                )
              )}
              <BigActionButton
                variant="secondary"
                icon={<Trash2 className="h-4 w-4" />}
                label={copy.clearHistory}
                onClick={clearHistory}
              />
            </div>
          }
        />

        {!assistantEnabled && (
          <div
            role="status"
            className="mb-3 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm font-semibold text-amber-950"
          >
            <div className="flex items-center gap-2">
              <Power className="h-4 w-4 shrink-0 text-amber-800" aria-hidden="true" />
              <span>{copy.offNotice}</span>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={toggleAssistant}
                className="rounded-xl bg-emerald-700 px-3 py-1.5 text-xs font-bold text-white hover:bg-emerald-800"
              >
                {copy.turnOnAction}
              </button>
              <button
                type="button"
                onClick={() => navigate('/emergency')}
                className="rounded-xl bg-red-700 px-3 py-1.5 text-xs font-bold text-white hover:bg-red-800"
              >
                {copy.openEmergency}
              </button>
            </div>
          </div>
        )}

        {error && (
          <p role="alert" className="mb-3 rounded-xl bg-red-100 p-3 font-semibold text-red-900">
            {error}
          </p>
        )}

        <div className="space-y-3 max-h-[520px] overflow-y-auto rounded-xl bg-mint/50 p-4">
          {messages.length === 0 && (
            <p className="text-slate-600">{copy.clearedNotice}</p>
          )}
          {messages.map((m) => {
            const localized = m.sender === 'assistant' ? m.translations?.[lang] : undefined;
            const displayText = localized?.reply ?? m.text;
            const displayCitations = localized?.citations ?? m.citations;
            const hasMultiLang = Boolean(m.translations && Object.keys(m.translations).length > 1);
            const showMultiForMsg = hasMultiLang && (showAllLanguages || Boolean(expandedMsgIds[m.id]));

            return (
              <div
                key={m.id}
                className={`rounded-2xl p-4 ${
                  m.isRedFlag
                    ? 'border-2 border-red-700 bg-red-50 text-red-950'
                    : m.sender === 'user'
                      ? 'ml-auto max-w-xl bg-primary text-white'
                      : 'max-w-2xl bg-white border border-emerald-200'
                }`}
              >
                {m.isRedFlag && (
                  <div className="mb-2 flex items-center gap-2 font-bold text-red-800">
                    <AlertTriangle className="h-5 w-5" />
                    <span>{copy.emergencyWarning}</span>
                  </div>
                )}
                <p className="whitespace-pre-line">{displayText}</p>
                {m.providerNote && <p className="mt-1 text-xs text-slate-600">{m.providerNote}</p>}
                {m.isRedFlag && (
                  <button
                    type="button"
                    onClick={() => navigate('/emergency')}
                    className="mt-3 rounded-xl bg-red-700 px-4 py-2 font-bold text-white"
                  >
                    {copy.openEmergency}
                  </button>
                )}
                {displayCitations && displayCitations.length > 0 && (
                  <div className="mt-2 space-y-1">
                    {displayCitations.map((src, idx) => (
                      <div key={`${src.source_url}-${idx}`} className="flex flex-wrap items-center gap-2 text-sm">
                        <Badge tone="teal">{src.publisher}</Badge>
                        <a
                          href={src.source_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 font-semibold text-primary underline"
                        >
                          {src.title} <ExternalLink className="h-4 w-4" />
                        </a>
                      </div>
                    ))}
                  </div>
                )}
                {m.sender === 'assistant' && (
                  <div className="mt-2 flex flex-wrap items-center gap-3">
                    <button
                      type="button"
                      onClick={() => speak(displayText)}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-teal-800 underline"
                    >
                      <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
                      {copy.listen}
                    </button>
                    {hasMultiLang && !showAllLanguages && (
                      <button
                        type="button"
                        onClick={() =>
                          setExpandedMsgIds((prev) => ({ ...prev, [m.id]: !prev[m.id] }))
                        }
                        className="inline-flex items-center gap-1 text-xs font-semibold text-primary underline"
                      >
                        <Globe className="h-3.5 w-3.5" aria-hidden="true" />
                        {expandedMsgIds[m.id] ? copy.hideAllLangs : copy.showAllLangs}
                      </button>
                    )}
                  </div>
                )}
                {showMultiForMsg && m.translations && (
                  <div className="mt-3 space-y-2 border-t border-emerald-100 pt-3">
                    {SUPPORTED_LANGUAGES.map((item) => {
                      const variant = m.translations?.[item.code];
                      if (!variant || item.code === lang) return null;
                      return (
                        <div
                          key={item.code}
                          className="rounded-xl border border-slate-200 bg-slate-50 p-2.5 text-sm text-slate-800"
                        >
                          <div className="mb-1 text-xs font-bold text-primary">
                            {item.nativeLabel} ({item.label})
                          </div>
                          <p className="whitespace-pre-line">{variant.reply}</p>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
          {isSending && (
            <div className="max-w-xs rounded-2xl border border-emerald-200 bg-white p-3 text-sm font-medium text-emerald-800">
              Thinking...
            </div>
          )}
        </div>

        <div className="mt-4">
          <p className="mb-1.5 text-xs font-semibold text-slate-600">{copy.quickTitle}</p>
          <div className="flex flex-wrap gap-2">
            {QUICK_QUESTIONS[lang].map((qText) => (
              <button
                key={qText}
                type="button"
                disabled={!assistantEnabled || isSending}
                onClick={() => void submitQuestion(qText)}
                className="rounded-full border border-emerald-300 bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-primary hover:bg-emerald-100 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {qText}
              </button>
            ))}
          </div>
          <p className="mt-2 text-xs text-slate-500">{copy.inputHint}</p>
        </div>

        <form onSubmit={handleSend} className="mt-3 flex flex-wrap gap-2">
          <input
            value={input}
            disabled={!assistantEnabled}
            onChange={(e) => setInput(e.target.value)}
            placeholder={assistantEnabled ? copy.placeholder : copy.assistantOff}
            className="flex-1 min-w-[220px] rounded-xl border border-slate-300 px-4 py-3 disabled:bg-slate-100 disabled:text-slate-500"
          />
          {sttSupported && (
            <BigActionButton
              variant="teal"
              disabled={!assistantEnabled || isSending}
              icon={<Mic className="h-5 w-5" />}
              label={isListening ? copy.listening : copy.speak}
              onClick={() => startListening((txt) => setInput(txt))}
            />
          )}
          <BigActionButton
            type="submit"
            disabled={!assistantEnabled || isSending}
            icon={<Send className="h-5 w-5" />}
            label={copy.send}
          />
        </form>
      </Card>
    </div>
  );
}
