import type { TranslationDict } from './en';

// NEEDS_REVIEW: Machine-translated Tamil strings require native medical reviewer sign-off before production.
export const ta: TranslationDict = {
  app: {
    name: 'கிராம்ஹெல்த் ஏஐ (GRAMHEALTH AI)', // NEEDS_REVIEW
    tagline: 'உங்கள் கிராமத்திற்கான எளிய, குரல்-முதல் சுகாதார உதவி', // NEEDS_REVIEW
    demoBadge: 'நிலை 1 மாதிரி UI — டெமோ முறை: உண்மையான AI அல்ல', // NEEDS_REVIEW
    offlineBanner: 'நீங்கள் ஆஃப்லைனில் உள்ளீர்கள். சேமிக்கப்பட்ட பொது வழிகாட்டிகள் மட்டுமே காட்டப்படுகின்றன.', // NEEDS_REVIEW
    lowDataOn: 'குறைந்த-தரவு முறை இயக்கம்', // NEEDS_REVIEW
    lowDataOff: 'குறைந்த-தரவு முறை நிறுத்தம்', // NEEDS_REVIEW
    listenLabel: 'கேளுங்கள்', // NEEDS_REVIEW
    backHome: 'முகப்பு', // NEEDS_REVIEW
    sos: 'அவசர SOS', // NEEDS_REVIEW
    menu: 'அனைத்து பக்கங்கள்', // NEEDS_REVIEW
    rolePreview: 'பங்கு பார்வை', // NEEDS_REVIEW
    privacyNote: 'DPDP சட்டம் 2023 கொள்கைகளை ஆதரிக்க வடிவமைக்கப்பட்டது; வெளியீட்டிற்கு முன் சட்ட ஆய்வு தேவை.', // NEEDS_REVIEW
    notMedicalAdvice: 'தகவலுக்காக மட்டுமே. மருத்துவருக்கு மாற்றல்ல. நோய் கண்டறிதல் அல்லது மருந்து பரிந்துரை இல்லை.', // NEEDS_REVIEW
  },
  nav: {
    home: 'முகப்பு', // NEEDS_REVIEW
    chat: 'AI கேள்', // NEEDS_REVIEW
    records: 'பதிவுகள்', // NEEDS_REVIEW
    facilities: 'மருத்துவமனைகள்', // NEEDS_REVIEW
    voice: 'குரல்', // NEEDS_REVIEW
    reports: 'அறிக்கைகள்', // NEEDS_REVIEW
    tracking: 'அளவீடுகள்', // NEEDS_REVIEW
    emergency: 'அவசரம்', // NEEDS_REVIEW
    appointments: 'சந்திப்புகள்', // NEEDS_REVIEW
    camps: 'முகாம்கள்', // NEEDS_REVIEW
    schemes: 'திட்டங்கள்', // NEEDS_REVIEW
    library: 'நூலகம்', // NEEDS_REVIEW
    analytics: 'பகுப்பாய்வு', // NEEDS_REVIEW
    settings: 'அமைப்புகள்', // NEEDS_REVIEW
    privacy: 'தனியுரிமை', // NEEDS_REVIEW
    login: 'உள்நுழைக', // NEEDS_REVIEW
    register: 'பதிவு செய்', // NEEDS_REVIEW
    patientDash: 'நோயாளர் முகப்பு', // NEEDS_REVIEW
    doctorDash: 'மருத்துவர் மேசை', // NEEDS_REVIEW
    workerDash: 'ஆஷா மேசை', // NEEDS_REVIEW
    adminDash: 'நிர்வாக மேசை', // NEEDS_REVIEW
  },
  landing: {
    heroTitle: 'உங்கள் மொழியில் நம்பகமான சுகாதார வழிகாட்டல்', // NEEDS_REVIEW
    heroSubtitle: 'பேசுங்கள் அல்லது பெரிய பொத்தான்களை அழுத்துங்கள். மெதுவான இணையத்திலும் செயல்படும்.', // NEEDS_REVIEW
    getStarted: 'தொடங்குங்கள்', // NEEDS_REVIEW
    signIn: 'தொலைபேசி / மின்னஞ்சல் மூலம் உள்நுழையவும்', // NEEDS_REVIEW
    exploreLibrary: 'சுகாதார வழிகாட்டிகளைப் படிக்கவும்', // NEEDS_REVIEW
    emergencyNow: 'அவசரமா? 112 / 108 அழுத்தவும்', // NEEDS_REVIEW
    featureVoice: 'குரல் முதல்', // NEEDS_REVIEW
    featureVoiceDesc: '6 இந்திய மொழிகளில் கேள்வி கேட்க மைக்கை அழுத்தவும்.', // NEEDS_REVIEW
    featureReports: 'அறிக்கை விளக்கம்', // NEEDS_REVIEW
    featureReportsDesc: 'ஆய்வக அறிக்கைகளை பதிவேற்றி மருத்துவரிடம் கேட்க வேண்டிய கேள்விகளைப் பெறுங்கள்.', // NEEDS_REVIEW
    featureOffline: 'குறைந்த தரவு & ஆஃப்லைன்', // NEEDS_REVIEW
    featureOfflineDesc: 'பெரிய வரைபடங்கள் இல்லாமல் 2G/3G இல் செயல்படுகிறது.', // NEEDS_REVIEW
  },
  auth: {
    phoneNumber: 'கைபேசி எண்', // NEEDS_REVIEW
    sendOtp: 'OTP அனுப்பு', // NEEDS_REVIEW
    enterOtp: '6 இலக்க OTP ஐ உள்ளிடவும்', // NEEDS_REVIEW
    verifyLogin: 'சரிபார்த்து உள்நுழையவும்', // NEEDS_REVIEW
    email: 'மின்னஞ்சல் முகவரி', // NEEDS_REVIEW
    password: 'கடவுச்சொல்', // NEEDS_REVIEW
    totp: 'அங்கீகார குறியீடு (விருப்பம்)', // NEEDS_REVIEW
    doctorAdminLogin: 'மருத்துவர் / நிர்வாகி உள்நுழைவு', // NEEDS_REVIEW
    patientOtpLogin: 'நோயாளர் / பராமரிப்பாளர் / ஆஷா OTP உள்நுழைவு', // NEEDS_REVIEW
    fullName: 'முழுப் பெயர்', // NEEDS_REVIEW
    district: 'மாவட்டம்', // NEEDS_REVIEW
    state: 'மாநிலம்', // NEEDS_REVIEW
    role: 'பங்கைத் தேர்ந்தெடுக்கவும்', // NEEDS_REVIEW
    dpdpConsent: 'எனது சுகாதாரத் தரவை சேமிப்பதற்கான எளிய மொழி தனியுரிமை அறிவிப்பை ஏற்கிறேன்.', // NEEDS_REVIEW
    minorGuardian: 'சிறுவர் பதிவு (பாதுகாவலர் ஒப்புதல் தேவை)', // NEEDS_REVIEW
    guardianPhone: 'பாதுகாவலர் கைபேசி எண்', // NEEDS_REVIEW
    createAccount: 'கணக்கை உருவாக்கவும்', // NEEDS_REVIEW
    demoOtpNotice: 'நிலை 1 மாதிரி: டாஷ்போர்டைப் பார்க்க ஏதேனும் 6 இலக்கங்களை (எ.கா. 123456) உள்ளிடவும்.', // NEEDS_REVIEW
  },
  emergency: {
    title: 'அவசர உதவி', // NEEDS_REVIEW
    warning: 'இப்போதே அவசர சேவைகளை அழைக்கவும். இந்த செயலி உதவியை அனுப்ப முடியாது.', // NEEDS_REVIEW
    call112: '112 ஐ அழைக்கவும் (தேசிய அவசரம்)', // NEEDS_REVIEW
    call108: '108 ஐ அழைக்கவும் (ஆம்புலன்ஸ்)', // NEEDS_REVIEW
    call102: '102 ஐ அழைக்கவும் (தாய் / சேய்)', // NEEDS_REVIEW
    redFlagsTitle: 'இவை காணப்பட்டால் உடனடியாக மருத்துவமனைக்குச் செல்லவும்:', // NEEDS_REVIEW
    redFlagsList: 'நெஞ்சு வலி, மூச்சுத் திணறல், முகம் கோணுதல் அல்லது திடீர் பலவீனம், அதிக இரத்தப்போக்கு, மயக்கம், நஞ்சு அல்லது கர்ப்ப கால ஆபத்து அறிகுறிகள்.', // NEEDS_REVIEW
    nearestFacilities: 'அருகிலுள்ள அவசர சிகிச்சை மையங்கள்', // NEEDS_REVIEW
    contactsTitle: 'குடும்ப அவசரத் தொடர்புகள்', // NEEDS_REVIEW
    smsConsentNote: 'நீங்கள் SMS அனுப்பு என்பதைத் தட்டும்போது மட்டுமே உங்கள் மாவட்டம்/இடம் சேர்க்கப்படும்.', // NEEDS_REVIEW
  },
  common: {
    save: 'சேமி', // NEEDS_REVIEW
    cancel: 'ரத்து செய்', // NEEDS_REVIEW
    submit: 'சமர்ப்பி', // NEEDS_REVIEW
    search: 'தேடு', // NEEDS_REVIEW
    filter: 'வடிகட்டி', // NEEDS_REVIEW
    verified: 'சரிபார்க்கப்பட்டது', // NEEDS_REVIEW
    unverified: 'சரிபார்க்கப்படவில்லை', // NEEDS_REVIEW
    pendingSync: 'ஒத்திசைவு நிலுவையில்', // NEEDS_REVIEW
    noDiagnosis: 'மருத்துவரிடம் ஆலோசிக்கவும் — இது நோய் கண்டறிதல் அல்ல.', // NEEDS_REVIEW
    loading: 'ஏற்றுகிறது...', // NEEDS_REVIEW
    confirm: 'உறுதிப்படுத்து', // NEEDS_REVIEW
    delete: 'நீக்கு', // NEEDS_REVIEW
    exportCsv: 'CSV ஏற்றுமதி (அடையாளமற்றது)', // NEEDS_REVIEW
    exportJson: 'எனது தரவைப் பதிவிறக்கு (JSON)', // NEEDS_REVIEW
  },
};
