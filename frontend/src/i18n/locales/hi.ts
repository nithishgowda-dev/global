import type { TranslationDict } from './en';

// NEEDS_REVIEW: Machine-translated Hindi strings require native medical reviewer sign-off before production.
export const hi: TranslationDict = {
  app: {
    name: 'ग्रामहेल्थ एआई (GRAMHEALTH AI)', // NEEDS_REVIEW
    tagline: 'आपके गाँव के लिए सरल, आवाज़-आधारित स्वास्थ्य सहायता', // NEEDS_REVIEW
    demoBadge: 'चरण 1 मॉक यूआई — डेमो मोड: वास्तविक एआई नहीं', // NEEDS_REVIEW
    offlineBanner: 'आप ऑफ़लाइन हैं। केवल सहेजे गए सार्वजनिक मार्गदर्शन दिखाए जा रहे हैं।', // NEEDS_REVIEW
    lowDataOn: 'लो-डेटा मोड चालू', // NEEDS_REVIEW
    lowDataOff: 'लो-डेटा मोड बंद', // NEEDS_REVIEW
    listenLabel: 'सुनें', // NEEDS_REVIEW
    backHome: 'होम', // NEEDS_REVIEW
    sos: 'आपातकाल SOS', // NEEDS_REVIEW
    menu: 'सभी पेज', // NEEDS_REVIEW
    rolePreview: 'भूमिका दृश्य', // NEEDS_REVIEW
    privacyNote: 'DPDP अधिनियम 2023 के सिद्धांतों के समर्थन हेतु निर्मित; उत्पादन से पहले कानूनी समीक्षा आवश्यक।', // NEEDS_REVIEW
    notMedicalAdvice: 'केवल जानकारी हेतु। डॉक्टर का विकल्प नहीं। यह रोग की पहचान या दवा नहीं लिखता।', // NEEDS_REVIEW
  },
  nav: {
    home: 'होम', // NEEDS_REVIEW
    chat: 'एआई से पूछें', // NEEDS_REVIEW
    records: 'रिकॉर्ड', // NEEDS_REVIEW
    facilities: 'अस्पताल', // NEEDS_REVIEW
    voice: 'आवाज़', // NEEDS_REVIEW
    reports: 'रिपोर्ट', // NEEDS_REVIEW
    tracking: 'जाँच माप', // NEEDS_REVIEW
    emergency: 'आपातकाल', // NEEDS_REVIEW
    appointments: 'मुलाकात', // NEEDS_REVIEW
    camps: 'शिविर', // NEEDS_REVIEW
    schemes: 'योजनाएँ', // NEEDS_REVIEW
    library: 'पुस्तकालय', // NEEDS_REVIEW
    analytics: 'विश्लेषण', // NEEDS_REVIEW
    settings: 'सेटिंग्स', // NEEDS_REVIEW
    privacy: 'गोपनीयता', // NEEDS_REVIEW
    login: 'लॉगिन', // NEEDS_REVIEW
    register: 'पंजीकरण', // NEEDS_REVIEW
    patientDash: 'रोगी होम', // NEEDS_REVIEW
    doctorDash: 'डॉक्टर डेस्क', // NEEDS_REVIEW
    workerDash: 'आशा डेस्क', // NEEDS_REVIEW
    adminDash: 'एडमिन डेस्क', // NEEDS_REVIEW
  },
  landing: {
    heroTitle: 'अपनी भाषा में विश्वसनीय स्वास्थ्य मार्गदर्शन', // NEEDS_REVIEW
    heroSubtitle: 'बोलें या बड़े बटन दबाएँ। धीमे इंटरनेट पर भी चलता है। रोगियों, बुजुर्गों और आशा कार्यकर्ताओं के लिए।', // NEEDS_REVIEW
    getStarted: 'शुरू करें', // NEEDS_REVIEW
    signIn: 'फ़ोन / ईमेल से लॉगिन करें', // NEEDS_REVIEW
    exploreLibrary: 'स्वास्थ्य गाइड पढ़ें', // NEEDS_REVIEW
    emergencyNow: 'आपातकाल? 112 / 108 के लिए दबाएँ', // NEEDS_REVIEW
    featureVoice: 'आवाज़ पहले', // NEEDS_REVIEW
    featureVoiceDesc: '6 भारतीय भाषाओं में बोलकर प्रश्न पूछें या पेज खोलें।', // NEEDS_REVIEW
    featureReports: 'रिपोर्ट समझें', // NEEDS_REVIEW
    featureReportsDesc: 'लैब रिपोर्ट अपलोड करें, मान जाँचें और डॉक्टर से पूछने के प्रश्न पाएँ।', // NEEDS_REVIEW
    featureOffline: 'लो-डेटा और ऑफ़लाइन', // NEEDS_REVIEW
    featureOfflineDesc: 'भारी नक्शों या चित्रों के बिना 2G/3G पर भी काम करता है।', // NEEDS_REVIEW
  },
  auth: {
    phoneNumber: 'मोबाइल नंबर', // NEEDS_REVIEW
    sendOtp: 'ओटीपी भेजें', // NEEDS_REVIEW
    enterOtp: '6 अंकों का ओटीपी दर्ज करें', // NEEDS_REVIEW
    verifyLogin: 'सत्यापित करें और लॉगिन करें', // NEEDS_REVIEW
    email: 'ईमेल पता', // NEEDS_REVIEW
    password: 'पासवर्ड', // NEEDS_REVIEW
    totp: 'ऑथेंटिकेटर कोड (वैकल्पिक)', // NEEDS_REVIEW
    doctorAdminLogin: 'डॉक्टर / एडमिन लॉगिन', // NEEDS_REVIEW
    patientOtpLogin: 'रोगी / देखभालकर्ता / आशा ओटीपी लॉगिन', // NEEDS_REVIEW
    fullName: 'पूरा नाम', // NEEDS_REVIEW
    district: 'ज़िला', // NEEDS_REVIEW
    state: 'राज्य', // NEEDS_REVIEW
    role: 'भूमिका चुनें', // NEEDS_REVIEW
    dpdpConsent: 'मैं अपने स्वास्थ्य डेटा के संग्रह के लिए सरल-भाषा गोपनीयता सूचना से सहमत हूँ।', // NEEDS_REVIEW
    minorGuardian: 'नाबालिग का पंजीकरण (अभिभावक सहमति आवश्यक)', // NEEDS_REVIEW
    guardianPhone: 'अभिभावक का मोबाइल नंबर', // NEEDS_REVIEW
    createAccount: 'खाता बनाएँ', // NEEDS_REVIEW
    demoOtpNotice: 'चरण 1 मॉक: डैशबोर्ड देखने के लिए कोई भी 6 अंक (जैसे 123456) डालें।', // NEEDS_REVIEW
  },
  emergency: {
    title: 'आपातकालीन सहायता', // NEEDS_REVIEW
    warning: 'अभी आपातकालीन सेवाओं को कॉल करें। यह ऐप मदद नहीं भेज सकता।', // NEEDS_REVIEW
    call112: '112 पर कॉल करें (राष्ट्रीय आपातकाल)', // NEEDS_REVIEW
    call108: '108 पर कॉल करें (एम्बुलेंस)', // NEEDS_REVIEW
    call102: '102 पर कॉल करें (मातृ / शिशु)', // NEEDS_REVIEW
    redFlagsTitle: 'इन लक्षणों पर तुरंत अस्पताल जाएँ:', // NEEDS_REVIEW
    redFlagsList: 'सीने में दर्द, सांस लेने में कठिनाई, चेहरा टेढ़ा होना या कमजोरी, भारी रक्तस्राव, बेहोशी, ज़हर या गर्भावस्था के खतरे के संकेत।', // NEEDS_REVIEW
    nearestFacilities: 'निकटतम आपातकालीन स्वास्थ्य केंद्र', // NEEDS_REVIEW
    contactsTitle: 'परिवार के आपातकालीन संपर्क', // NEEDS_REVIEW
    smsConsentNote: 'एसएमएस भेजने पर ही आपका चुना गया ज़िला/स्थान भेजा जाएगा।', // NEEDS_REVIEW
  },
  common: {
    save: 'सहेजें', // NEEDS_REVIEW
    cancel: 'रद्द करें', // NEEDS_REVIEW
    submit: 'जमा करें', // NEEDS_REVIEW
    search: 'खोजें', // NEEDS_REVIEW
    filter: 'फ़िल्टर', // NEEDS_REVIEW
    verified: 'सत्यापित', // NEEDS_REVIEW
    unverified: 'असत्यापित', // NEEDS_REVIEW
    pendingSync: 'सिंक लंबित', // NEEDS_REVIEW
    noDiagnosis: 'डॉक्टर से चर्चा करें — यह कोई निदान नहीं है।', // NEEDS_REVIEW
    loading: 'लोड हो रहा है...', // NEEDS_REVIEW
    confirm: 'पुष्टि करें', // NEEDS_REVIEW
    delete: 'हटाएँ', // NEEDS_REVIEW
    exportCsv: 'CSV निर्यात करें (अनाम)', // NEEDS_REVIEW
    exportJson: 'मेरा डेटा डाउनलोड करें (JSON)', // NEEDS_REVIEW
  },
};
