// PHASE 1 SYNTHETIC MOCK DATA — clearly marked for UI preview only (no real PHI).
export type UserRole = 'patient' | 'caregiver' | 'health_worker' | 'doctor' | 'admin';

export const MOCK_PATIENT = {
  id: 'pat-demo-001',
  name: 'Lakshmi Devi (Demo)',
  age: 64,
  sex: 'female',
  district: 'Mandya',
  state: 'Karnataka',
  bloodGroup: 'O+',
  assignedAsha: 'Meena Kumari (ASHA)',
};

export const MOCK_MEASUREMENTS = [
  { id: 'm1', date: '2026-11-28', type: 'blood_pressure', systolic: 132, diastolic: 84, flag: 'normal', citation: 'ICMR HTN Guidelines' },
  { id: 'm2', date: '2026-11-30', type: 'blood_pressure', systolic: 146, diastolic: 92, flag: 'caution', citation: 'WHO HEARTS 2021' },
  { id: 'm3', date: '2026-12-02', type: 'blood_pressure', systolic: 182, diastolic: 108, flag: 'urgent_review', citation: 'WHO HEARTS: Systolic >= 180 requires urgent doctor review' },
  { id: 'm4', date: '2026-12-04', type: 'blood_pressure', systolic: 138, diastolic: 88, flag: 'caution', citation: 'WHO HEARTS 2021' },
  { id: 'm5', date: '2026-12-05', type: 'blood_sugar', glucose: 118, context: 'fasting', flag: 'caution', citation: 'ICMR Diabetes Guidelines 2018' },
];

export const MOCK_REPORT_ITEMS = [
  { id: 'r1', rawName: 'Hemoglobin (Hb)', value: '10.4', unit: 'g/dL', refRange: '12.0 - 15.5 g/dL', status: 'low', confidence: 0.94, source: 'WHO Anemia Guideline 2024', confirmed: false },
  { id: 'r2', rawName: 'Fasting Blood Glucose', value: '118', unit: 'mg/dL', refRange: '70 - 99 mg/dL', status: 'high', confidence: 0.91, source: 'ICMR Type 2 Diabetes 2018', confirmed: false },
  { id: 'r3', rawName: 'Serum Creatinine', value: '0.9', unit: 'mg/dL', refRange: '0.6 - 1.1 mg/dL', status: 'normal', confidence: 0.89, source: 'NHP India Lab Reference', confirmed: false },
  { id: 'r4', rawName: 'XYZ-Lab-Code-99', value: '42', unit: 'U/L', refRange: 'N/A', status: 'not_interpreted', confidence: 0.62, source: 'Unrecognized test', confirmed: false },
];

export const KARNATAKA_DISTRICTS = [
  'Bagalkote',
  'Ballari',
  'Belagavi',
  'Bengaluru Rural',
  'Bengaluru Urban',
  'Bidar',
  'Chamarajanagara',
  'Chikkaballapura',
  'Chikkamagaluru',
  'Chitradurga',
  'Dakshina Kannada',
  'Davanagere',
  'Dharwad',
  'Gadag',
  'Hassan',
  'Haveri',
  'Kalaburagi',
  'Kodagu',
  'Kolar',
  'Koppal',
  'Mandya',
  'Mysuru',
  'Raichur',
  'Ramanagara',
  'Shivamogga',
  'Tumakuru',
  'Udupi',
  'Uttara Kannada',
  'Vijayanagara',
  'Vijayapura',
  'Yadgir',
] as const;

const EXTRA_KARNATAKA_DISTRICT_COORDS: Array<{ district: string; lat: number; lng: number }> = [
  { district: 'Bagalkote', lat: 16.1691, lng: 75.6615 },
  { district: 'Ballari', lat: 15.1394, lng: 76.9214 },
  { district: 'Belagavi', lat: 15.8497, lng: 74.4977 },
  { district: 'Bengaluru Rural', lat: 13.2846, lng: 77.5290 },
  { district: 'Bengaluru Urban', lat: 12.9716, lng: 77.5946 },
  { district: 'Bidar', lat: 17.9104, lng: 77.5199 },
  { district: 'Chamarajanagara', lat: 11.9261, lng: 76.9437 },
  { district: 'Chikkaballapura', lat: 13.4355, lng: 77.7315 },
  { district: 'Chikkamagaluru', lat: 13.3161, lng: 75.7720 },
  { district: 'Chitradurga', lat: 14.2251, lng: 76.3980 },
  { district: 'Dakshina Kannada', lat: 12.9141, lng: 74.8560 },
  { district: 'Davanagere', lat: 14.4644, lng: 75.9218 },
  { district: 'Dharwad', lat: 15.4589, lng: 75.0078 },
  { district: 'Gadag', lat: 15.4315, lng: 75.6355 },
  { district: 'Hassan', lat: 13.0072, lng: 76.0962 },
  { district: 'Haveri', lat: 14.7951, lng: 75.3991 },
  { district: 'Kalaburagi', lat: 17.3297, lng: 76.8343 },
  { district: 'Kodagu', lat: 12.4244, lng: 75.7382 },
  { district: 'Kolar', lat: 13.1362, lng: 78.1291 },
  { district: 'Koppal', lat: 15.3452, lng: 76.1548 },
  { district: 'Mysuru', lat: 12.2958, lng: 76.6394 },
  { district: 'Raichur', lat: 16.2120, lng: 77.3439 },
  { district: 'Ramanagara', lat: 12.7150, lng: 77.2813 },
  { district: 'Shivamogga', lat: 13.9299, lng: 75.5681 },
  { district: 'Tumakuru', lat: 13.3392, lng: 77.1140 },
  { district: 'Udupi', lat: 13.3409, lng: 74.7421 },
  { district: 'Uttara Kannada', lat: 14.8091, lng: 74.1297 },
  { district: 'Vijayanagara', lat: 15.2689, lng: 76.3909 },
  { district: 'Vijayapura', lat: 16.8302, lng: 75.7100 },
  { district: 'Yadgir', lat: 16.7702, lng: 77.1376 },
];

export const MOCK_FACILITIES = [
  { id: 'f1', name: 'Mandya District Hospital', type: 'govt_hospital', district: 'Mandya', distanceKm: 3.2, lat: 12.5218, lng: 76.8951, phone: '08232-220108', emergency: true, verified: true, lastVerified: '2026-11-15', source: 'State Health Portal' },
  { id: 'f2', name: 'Kirugavalu PHC', type: 'phc', district: 'Mandya', distanceKm: 6.8, lat: 12.4412, lng: 77.0124, phone: '08231-245100', emergency: true, verified: true, lastVerified: '2026-11-10', source: 'NHM Facility Registry' },
  { id: 'f3', name: 'Gram Seva Jan Aushadhi Pharmacy', type: 'pharmacy', district: 'Mandya', distanceKm: 1.9, lat: 12.519, lng: 76.905, phone: '08232-233445', emergency: false, verified: false, lastVerified: null, source: 'OSM Overpass (Unverified)' },
  ...EXTRA_KARNATAKA_DISTRICT_COORDS.map((d, idx) => ({
    id: `f-ka-${idx + 1}`,
    name: `${d.district} District Government Hospital`,
    type: 'govt_hospital',
    district: d.district,
    distanceKm: 2.5,
    lat: d.lat,
    lng: d.lng,
    phone: '108',
    emergency: true,
    verified: true,
    lastVerified: '2026-11-15',
    source: 'Karnataka State Health Portal',
  })),
];

export interface MockSchemeTranslation {
  title: string;
  summary: string;
  eligibility: string;
  benefits: string;
}

export const MOCK_SCHEMES = [
  {
    id: 's1',
    name: 'Ayushman Bharat - PM-JAY',
    level: 'Central',
    summary: 'Health cover up to Rs. 5 lakh per family per year for secondary and tertiary hospitalization.',
    eligibility: 'SECC-listed rural & vulnerable families; senior citizens 70+ under Vaya Vandana extension.',
    benefits: 'Cashless inpatient treatment across empanelled public and private hospitals.',
    publisher: 'National Health Authority (NHA)',
    url: 'https://pmjay.gov.in/',
    lastChecked: '2026-11-20',
    translations: {
      'en-IN': {
        title: 'Ayushman Bharat - PM-JAY',
        summary: 'Health cover up to Rs. 5 lakh per family per year for secondary and tertiary hospitalization.',
        eligibility: 'Eligible rural/urban SECC families and senior citizens 70+ under Vaya Vandana extension.',
        benefits: 'Cashless inpatient treatment across empanelled public and private hospitals.',
      },
      'hi-IN': {
        title: 'आयुष्मान भारत - प्रधानमंत्री जन आरोग्य योजना (PM-JAY)',
        summary: 'माध्यमिक और तृतीयक अस्पताल में भर्ती के लिए प्रति परिवार प्रति वर्ष 5 लाख रुपये तक का स्वास्थ्य बीमा कवर।',
        eligibility: 'पात्र ग्रामीण/शहरी SECC परिवार और वय वंदना विस्तार के तहत 70+ वरिष्ठ नागरिक।',
        benefits: 'सूचीबद्ध सरकारी और निजी अस्पतालों में कैशलेस भर्ती उपचार।',
      },
      'kn-IN': {
        title: 'ಆಯುಷ್ಮಾನ್ ಭಾರತ್ - ಪಿಎಂ-ಜಯ್ (PM-JAY)',
        summary: 'ದ್ವಿತೀಯ ಮತ್ತು ತೃತೀಯ ಹಂತದ ಆಸ್ಪತ್ರೆ ದಾಖಲಾತಿಗಾಗಿ ಪ್ರತಿ ಕುಟುಂಬಕ್ಕೆ ವರ್ಷಕ್ಕೆ 5 ಲಕ್ಷ ರೂ. ವರೆಗೆ ಆರೋಗ್ಯ ರಕ್ಷಣೆ.',
        eligibility: 'ಅರ್ಹ ಗ್ರಾಮೀಣ/ನಗರ SECC ಕುಟುಂಬಗಳು ಮತ್ತು ವಯ ವಂದನಾ ವಿಸ್ತರಣೆಯಡಿ 70+ ಹಿರಿಯ ನಾಗರಿಕರು.',
        benefits: 'ನೋಂದಾಯಿತ ಸರ್ಕಾರಿ ಮತ್ತು ಖಾಸಗಿ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ನಗದು ರಹಿತ ಒಳರೋಗಿ ಚಿಕಿತ್ಸೆ.',
      },
      'ta-IN': {
        title: 'ஆயுஷ்மான் பாரத் - பிஎம்-ஜெய் (PM-JAY)',
        summary: 'இரண்டாம் மற்றும் மூன்றாம் நிலை மருத்துவமனை சிகிச்சைக்காக ஒரு குடும்பத்திற்கு ஆண்டுக்கு ரூ. 5 லட்சம் வரை மருத்துவக் காப்பீடு.',
        eligibility: 'தகுதியான கிராமப்புற/நகர்ப்புற SECC குடும்பங்கள் மற்றும் 70+ மூத்த குடிமக்கள்.',
        benefits: 'அங்கீகரிக்கப்பட்ட அரசு மற்றும் தனியார் மருத்துவமனைகளில் பணமில்லா உள்நோயாளி சிகிச்சை.',
      },
      'te-IN': {
        title: 'ఆయుష్మాన్ భారత్ - పిఎం-జయ్ (PM-JAY)',
        summary: 'సెకండరీ మరియు టెర్షియరీ ఆసుపత్రి చికిత్స కోసం కుటుంబానికి ఏడాదికి రూ. 5 లక్షల వరకు ఆరోగ్య కవరేజ్.',
        eligibility: 'అర్హులైన గ్రామీణ/పట్టణ SECC కుటుంబాలు మరియు 70+ సీనియర్ సిటిజన్లు.',
        benefits: 'నమోదిత ప్రభుత్వ మరియు ప్రైవేట్ ఆసుపత్రులలో నగదు రహిత ఇన్‌పేషెంట్ చికిత్స.',
      },
      'ml-IN': {
        title: 'ആയുഷ്മാൻ ഭാരത് - പി.എം-ജയ് (PM-JAY)',
        summary: 'സെക്കൻഡറി, ടെർഷ്യറി ആശുപത്രി ചികിത്സയ്ക്കായി ഒരു കുടുംബത്തിന് പ്രതിവർഷം 5 ലക്ഷം രൂപ വരെ ആരോഗ്യ പരിരക്ഷ.',
        eligibility: 'അർഹരായ ഗ്രാമീണ/നഗര SECC കുടുംബങ്ങളും 70+ മുതിർന്ന പൗരന്മാരും.',
        benefits: 'എംപാനൽ ചെയ്ത സർക്കാർ, സ്വകാര്യ ആശുപത്രികളിൽ പണരഹിത കിടത്തിച്ചികിത്സ.',
      },
    } as Record<string, MockSchemeTranslation>,
  },
  {
    id: 's2',
    name: 'Janani Shishu Suraksha Karyakram (JSSK)',
    level: 'Central',
    summary: 'Free delivery, C-section, medicines, diagnostics, diet, and transport for pregnant women and sick newborns.',
    eligibility: 'All pregnant women delivering in public health institutions and sick infants up to 1 year.',
    benefits: 'Zero out-of-pocket expense for maternity and newborn care.',
    publisher: 'National Health Mission (NHM)',
    url: 'https://nhm.gov.in/',
    lastChecked: '2026-11-20',
    translations: {
      'en-IN': {
        title: 'Janani Shishu Suraksha Karyakram (JSSK)',
        summary: 'Free delivery, C-section, drugs, diagnostics, diet, and transport in public facilities.',
        eligibility: 'Pregnant women delivering in government institutions and sick infants up to 1 year.',
        benefits: 'Zero out-of-pocket expense for maternity and newborn care.',
      },
      'hi-IN': {
        title: 'जननी शिशु सुरक्षा कार्यक्रम (JSSK)',
        summary: 'सरकारी स्वास्थ्य संस्थानों में मुफ्त प्रसव, सिजेरियन, दवाएं, जांच, भोजन और परिवहन।',
        eligibility: 'सरकारी संस्थानों में प्रसव कराने वाली गर्भवती महिलाएं और 1 वर्ष तक के बीमार शिशु।',
        benefits: 'मातृत्व और नवजात शिशु देखभाल पर कोई खर्च नहीं।',
      },
      'kn-IN': {
        title: 'ಜನನಿ ಶಿಶು ಸುರಕ್ಷಾ ಕಾರ್ಯಕ್ರಮ (JSSK)',
        summary: 'ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಉಚಿತ ಹೆರಿಗೆ, ಸಿಸೇರಿಯನ್, ಔಷಧಿ, ಪರೀಕ್ಷೆಗಳು, ಆಹಾರ ಮತ್ತು ಸಾರಿಗೆ ಸೌಲಭ್ಯ.',
        eligibility: 'ಸರ್ಕಾರಿ ಸಂಸ್ಥೆಗಳಲ್ಲಿ ಹೆರಿಗೆಯಾಗುವ ಗರ್ಭಿಣಿಯರು ಮತ್ತು 1 ವರ್ಷದೊಳಗಿನ ಅನಾರೋಗ್ಯ ಪೀಡಿತ ಶಿಶುಗಳು.',
        benefits: 'ತಾಯಿ ಮತ್ತು ನವಜಾತ ಶಿಶುವಿನ ಆರೈಕೆಗೆ ಶೂನ್ಯ ವೆಚ್ಚ.',
      },
      'ta-IN': {
        title: 'ஜனனி சிசு சுரக்ஷா காரியக்ரம் (JSSK)',
        summary: 'அரசு மருத்துவமனைகளில் இலவச பிரசவம், சிசேரியன், மருந்துகள், பரிசோதனைகள், உணவு மற்றும் போக்குவரத்து.',
        eligibility: 'அரசு மருத்துவமனைகளில் பிரசவிக்கும் கர்ப்பிணிப் பெண்கள் மற்றும் 1 வயதுக்குட்பட்ட நோய்வாய்ப்பட்ட குழந்தைகள்.',
        benefits: 'மகப்பேறு மற்றும் பச்சிளம் குழந்தை பராமரிப்பிற்கு கட்டணமில்லா சேவை.',
      },
      'te-IN': {
        title: 'జనని శిశు సురక్ష కార్యక్రమం (JSSK)',
        summary: 'ప్రభుత్వ ఆసుపత్రులలో ఉచిత ప్రసవం, సిజేరియన్, మందులు, పరీక్షలు, భోజనం మరియు రవాణా.',
        eligibility: 'ప్రభుత్వ ఆసుపత్రులలో ప్రసవించే గర్భిణీ స్త్రీలు మరియు 1 ఏడాది లోపు అనారోగ్య శిశువులు.',
        benefits: 'ప్రసవం మరియు నవజాత శిశువు సంరక్షణకు ఎటువంటి ఖర్చు ఉండదు.',
      },
      'ml-IN': {
        title: 'ജനനി ശിശു സുരക്ഷാ കാര്യക്രം (JSSK)',
        summary: 'സർക്കാർ ആശുപത്രികളിൽ സൗജന്യ പ്രസവം, സിസേറിയൻ, മരുന്നുകൾ, പരിശോധനകൾ, ഭക്ഷണം, യാത്രാ സൗകര്യം.',
        eligibility: 'സർക്കാർ ആശുപത്രികളിൽ പ്രസവിക്കുന്ന ഗർഭിണികളും 1 വയസ്സിന് താഴെയുള്ള രോഗബാധിതരായ ശിശുക്കളും.',
        benefits: 'പ്രസവത്തിനും നവജാത ശിശു പരിചരണത്തിനും യാതൊരു ചെലവുമില്ല.',
      },
    } as Record<string, MockSchemeTranslation>,
  },
  {
    id: 's3',
    name: 'e-Sanjeevani National Telemedicine Service',
    level: 'Central',
    summary: 'Free doctor teleconsultation from home or via Ayushman Arogya Mandir.',
    eligibility: 'Open to all residents across India.',
    benefits: 'Audio/video teleconsultation and e-prescription from home or AB-HWC.',
    publisher: 'MoHFW / C-DAC',
    url: 'https://esanjeevani.mohfw.gov.in/',
    lastChecked: '2026-11-22',
    translations: {
      'en-IN': {
        title: 'e-Sanjeevani National Telemedicine Service',
        summary: 'Free online outpatient teleconsultation with qualified doctors.',
        eligibility: 'All residents of India.',
        benefits: 'Audio/video teleconsultation and e-prescription from home or AB-HWC.',
      },
      'hi-IN': {
        title: 'ई-संजीवनी राष्ट्रीय टेलीमेडिसिन सेवा',
        summary: 'योग्य डॉक्टरों के साथ मुफ्त ऑनलाइन ओपीडी टेलीकंसल्टेशन।',
        eligibility: 'भारत के सभी निवासी।',
        benefits: 'घर बैठे या आयुष्मान आरोग्य मंदिर से ऑडियो/वीडियो परामर्श और ई-प्रिस्क्रिप्शन।',
      },
      'kn-IN': {
        title: 'ಇ-ಸಂಜೀವಿನಿ ರಾಷ್ಟ್ರೀಯ ಟೆಲಿಮೆಡಿಸಿನ್ ಸೇವೆ',
        summary: 'ಅರ್ಹ ವೈದ್ಯರೊಂದಿಗೆ ಉಚಿತ ಆನ್‌ಲೈನ್ ಹೊರರೋಗಿ ಟೆಲಿಕನ್ಸಲ್ಟೇಶನ್.',
        eligibility: 'ಭಾರತದ ಎಲ್ಲಾ ನಿವಾಸಿಗಳು.',
        benefits: 'ಮನೆಯಿಂದಲೇ ಅಥವಾ AB-HWC ಮೂಲಕ ಆಡಿಯೋ/ವೀಡಿಯೋ ಸಮಾಲೋಚನೆ ಮತ್ತು ಇ-ಪ್ರಿಸ್ಕ್ರಿಪ್ಷನ್.',
      },
      'ta-IN': {
        title: 'இ-சஞ்சீவனி தேசிய தொலைமருத்துவ சேவை',
        summary: 'தகுதியான மருத்துவர்களுடன் இலவச ஆன்லைன் வெளிநோயாளர் மருத்துவ ஆலோசனை.',
        eligibility: 'இந்தியாவில் வசிக்கும் அனைவரும்.',
        benefits: 'வீட்டிலிருந்தே அல்லது AB-HWC மையத்திலிருந்து ஆடியோ/வீடியோ ஆலோசனை மற்றும் மின்-மருந்துச்சீட்டு.',
      },
      'te-IN': {
        title: 'ఈ-సంజీవని జాతీయ టెలీమెడిసిన్ సేవ',
        summary: 'అర్హులైన డాక్టర్లతో ఉచిత ఆన్‌లైన్ ఔట్‌పేషెంట్ టెలీకన్సల్టేషన్.',
        eligibility: 'భారతదేశంలోని నివాసితులందరూ.',
        benefits: 'ఇంటి నుండి లేదా AB-HWC ద్వారా ఆడియో/వీడియో సంప్రదింపు మరియు ఇ-ప్రిస్క్రిప్షన్.',
      },
      'ml-IN': {
        title: 'ഇ-സഞ്ജീവനി ദേശീയ ടെലിമെഡിസിൻ സേവനം',
        summary: 'യോഗ്യരായ ഡോക്ടർമാരുമായി സൗജന്യ ഓൺലൈൻ ഒപി ടെലികൺസൾട്ടേഷൻ.',
        eligibility: 'ഇന്ത്യയിലെ എല്ലാ താമസക്കാർക്കും.',
        benefits: 'വീട്ടിൽ നിന്നോ AB-HWC-യിൽ നിന്നോ ഓഡിയോ/വീഡിയോ കൺസൾട്ടേഷനും ഇ-കുറിപ്പടിയും.',
      },
    } as Record<string, MockSchemeTranslation>,
  },
  {
    id: 's4',
    name: 'Pradhan Mantri Surakshit Matritva Abhiyan (PMSMA)',
    level: 'Central',
    summary: 'Assured comprehensive antenatal checkup on the 9th of every month.',
    eligibility: 'Pregnant women in 2nd and 3rd trimesters.',
    benefits: 'Free specialist checkup and high-risk pregnancy identification.',
    publisher: 'MoHFW',
    url: 'https://pmsma.mohfw.gov.in/',
    lastChecked: '2026-11-20',
    translations: {
      'en-IN': {
        title: 'Pradhan Mantri Surakshit Matritva Abhiyan (PMSMA)',
        summary: 'Assured comprehensive antenatal checkup on the 9th of every month.',
        eligibility: 'Pregnant women in 2nd and 3rd trimesters.',
        benefits: 'Free specialist checkup and high-risk pregnancy identification.',
      },
      'hi-IN': {
        title: 'प्रधानमंत्री सुरक्षित मातृत्व अभियान (PMSMA)',
        summary: 'हर महीने की 9 तारीख को सुनिश्चित व्यापक प्रसव-पूर्व जांच।',
        eligibility: 'दूसरी और तीसरी तिमाही की गर्भवती महिलाएं।',
        benefits: 'मुफ्त विशेषज्ञ जांच और उच्च-जोखिम गर्भावस्था की समय पर पहचान।',
      },
      'kn-IN': {
        title: 'ಪ್ರಧಾನ ಮಂತ್ರಿ ಸುರಕ್ಷಿತ ಮಾತೃತ್ವ ಅಭಿಯಾನ (PMSMA)',
        summary: 'ಪ್ರತಿ ತಿಂಗಳ 9ನೇ ತಾರೀಖಿನಂದು ಖಚಿತ ಸಮಗ್ರ ಪ್ರಸವಪೂರ್ವ ತಪಾಸಣೆ.',
        eligibility: '2ನೇ ಮತ್ತು 3ನೇ ತ್ರೈಮಾಸಿಕದ ಗರ್ಭಿಣಿಯರು.',
        benefits: 'ಉಚಿತ ತಜ್ಞ ವೈದ್ಯರ ತಪಾಸಣೆ ಮತ್ತು ಅಪಾಯಕಾರಿ ಗರ್ಭಧಾರಣೆಯ ಗುರುತಿಸುವಿಕೆ.',
      },
      'ta-IN': {
        title: 'பிரதமர் சுரக்ஷித் மாத்ரித்வ அபியான் (PMSMA)',
        summary: 'ஒவ்வொரு மாதமும் 9-ஆம் தேதி உறுதிசெய்யப்பட்ட முழுமையான மகப்பேறுக்கு முந்தைய பரிசோதனை.',
        eligibility: '2-வது மற்றும் 3-வது மூன்று மாத கால கர்ப்பிணிப் பெண்கள்.',
        benefits: 'இலவச சிறப்பு மருத்துவர் பரிசோதனை மற்றும் அதிக ஆபத்துள்ள கர்ப்பம் கண்டறிதல்.',
      },
      'te-IN': {
        title: 'ప్రధానమంత్రి సురక్షిత మాతృత్వ అభియాన్ (PMSMA)',
        summary: 'ప్రతి నెల 9వ తేదీన ఖచ్చితమైన సమగ్ర ప్రసవ పూర్వ తనిఖీ.',
        eligibility: '2వ మరియు 3వ త్రైమాసికంలో ఉన్న గర్భిణీ స్త్రీలు.',
        benefits: 'ఉచిత నిపుణుల పరీక్ష మరియు హై-రిస్క్ గర్భధారణ గుర్తింపు.',
      },
      'ml-IN': {
        title: 'പ്രധാനമന്ത്രി സുരക്ഷിത മാതൃത്വ അഭിയാൻ (PMSMA)',
        summary: 'എല്ലാ മാസവും 9-ആം തീയതി ഉറപ്പായ സമഗ്ര പ്രസവപൂർവ പരിശോധന.',
        eligibility: 'രണ്ടാമത്തെയും മൂന്നാമത്തെയും ത്രൈമാസത്തിലെ ഗർഭിണികൾ.',
        benefits: 'സൗജന്യ വിദഗ്ധ പരിശോധനയും ഹൈ-റിസ്ക് ഗർഭാവസ്ഥ തിരിച്ചറിയലും.',
      },
    } as Record<string, MockSchemeTranslation>,
  },
  {
    id: 's5',
    name: 'Suvarna Arogya Suraksha (Karnataka State Co-branded AB-ArK)',
    level: 'State',
    stateName: 'Karnataka',
    summary: 'State-supported tertiary and emergency treatment coverage integrated with PM-JAY.',
    eligibility: 'Eligible Karnataka residents (BPL and APL co-pay categories).',
    benefits: 'Expanded hospital network across Karnataka districts.',
    publisher: 'Government of Karnataka',
    url: 'https://arogya.karnataka.gov.in/',
    lastChecked: '2026-11-20',
    translations: {
      'en-IN': {
        title: 'Suvarna Arogya Suraksha (Karnataka State Co-branded AB-ArK)',
        summary: 'State-supported tertiary and emergency treatment coverage integrated with PM-JAY.',
        eligibility: 'Eligible Karnataka residents (BPL and APL co-pay categories).',
        benefits: 'Expanded hospital network across Karnataka districts.',
      },
      'hi-IN': {
        title: 'सुवर्ण आरोग्य सुरक्षा (कर्नाटक राज्य AB-ArK योजना)',
        summary: 'PM-JAY के साथ एकीकृत राज्य-समर्थित तृतीयक और आपातकालीन उपचार कवरेज।',
        eligibility: 'पात्र कर्नाटक निवासी (BPL और APL सह-भुगतान श्रेणियां)।',
        benefits: 'कर्नाटक के सभी जिलों में विस्तृत अस्पताल नेटवर्क।',
      },
      'kn-IN': {
        title: 'ಸುವರ್ಣ ಆರೋಗ್ಯ ಸುರಕ್ಷಾ (ಕರ್ನಾಟಕ ರಾಜ್ಯದ AB-ArK ಯೋಜನೆ)',
        summary: 'PM-JAY ನೊಂದಿಗೆ ಸಂಯೋಜಿತವಾದ ರಾಜ್ಯ-ಬೆಂಬಲಿತ ತೃತೀಯ ಮತ್ತು ತುರ್ತು ಚಿಕಿತ್ಸಾ ರಕ್ಷಣೆ.',
        eligibility: 'ಅರ್ಹ ಕರ್ನಾಟಕ ನಿವಾಸಿಗಳು (BPL ಮತ್ತು APL ಸಹ-ಪಾವತಿ ವರ್ಗಗಳು).',
        benefits: 'ಕರ್ನಾಟಕದ ಎಲ್ಲಾ ಜಿಲ್ಲೆಗಳಲ್ಲಿ ವಿಸ್ತೃತ ಆಸ್ಪತ್ರೆ ಜಾಲ.',
      },
      'ta-IN': {
        title: 'சுவர்ண ஆரோக்கிய சுரக்ஷா (கர்நாடக மாநில AB-ArK திட்டம்)',
        summary: 'PM-JAY உடன் இணைக்கப்பட்ட மாநில ஆதரவு மூன்றாம் நிலை மற்றும் அவசர சிகிச்சை காப்பீடு.',
        eligibility: 'தகுதியான கர்நாடக குடியிருப்பாளர்கள் (BPL மற்றும் APL பிரிவுகள்).',
        benefits: 'கர்நாடக மாவட்டங்கள் முழுவதும் விரிவான மருத்துவமனை வலையமைப்பு.',
      },
      'te-IN': {
        title: 'సువర్ణ ఆరోగ్య సురక్ష (కర్ణాటక రాష్ట్ర AB-ArK పథకం)',
        summary: 'PM-JAY తో అనుసంధానించబడిన రాష్ట్ర-మద్దతు టెర్షియరీ మరియు అత్యవసర చికిత్స కవరేజ్.',
        eligibility: 'అర్హులైన కర్ణాటక నివాసితులు (BPL మరియు APL కేటగిరీలు).',
        benefits: 'కర్ణాటక జిల్లాల అంతటా విస్తృత ఆసుపత్రి నెట్‌వర్క్.',
      },
      'ml-IN': {
        title: 'സുവർണ്ണ ആരോഗ്യ സുരക്ഷ (കർണാടക സംസ്ഥാന AB-ArK പദ്ധതി)',
        summary: 'PM-JAY-യുമായി സംയോജിപ്പിച്ച സംസ്ഥാന പിന്തുണയുള്ള ടെർഷ്യറി, അടിയന്തര ചികിത്സാ പരിരക്ഷ.',
        eligibility: 'അർഹരായ കർണാടക താമസക്കാർ (BPL, APL വിഭാഗങ്ങൾ).',
        benefits: 'കർണാടകയിലെ എല്ലാ ജില്ലകളിലും വിപുലമായ ആശുപത്രി ശൃംഖല.',
      },
    } as Record<string, MockSchemeTranslation>,
  },
];

export const MOCK_CAMPS = [
  { id: 'c1', title: 'Village BP & Diabetes Screening Camp', district: 'Mandya', location: 'Kirugavalu Panchayat Hall', date: '2026-12-12 09:30', services: ['BP Check', 'Blood Sugar', 'Eye Check'], registered: 28, status: 'published' },
  { id: 'c2', title: 'Maternal & Child Nutrition Camp (PMSMA)', district: 'Mandya', location: 'Mandya CHC Courtyard', date: '2026-12-18 10:00', services: ['ANC Checkup', 'Iron Tablets', 'Immunization'], registered: 19, status: 'published' },
];

export const MOCK_LIBRARY = [
  { id: 'k1', title: 'Managing High Blood Pressure Safely', publisher: 'WHO / MoHFW', category: 'Heart & BP', season: 'All Year', url: 'https://www.nhp.gov.in/', summary: 'Reduce salt below 5g/day, walk 30 minutes daily, take prescribed medicines on time, and never stop BP tablets without asking your doctor.' },
  { id: 'k2', title: 'Monsoon Fever & Dengue Prevention', publisher: 'NCDC India', category: 'Seasonal', season: 'Monsoon', url: 'https://ncdc.mohfw.gov.in/', summary: 'Empty stagnant water every week, sleep under mosquito nets, drink boiled/clean water, and see a doctor promptly for high fever.' },
  { id: 'k3', title: 'Oral Rehydration Solution (ORS) for Diarrhea', publisher: 'ICMR / NHM', category: 'Child & Family', season: 'Summer', url: 'https://nhm.gov.in/', summary: 'Mix 1 packet of WHO-ORS in 1 litre of clean drinking water and give frequent small sips. Seek urgent care if child is lethargic or unable to drink.' },
];

export const MOCK_APPOINTMENTS = [
  { id: 'a1', patientName: 'Lakshmi Devi', doctorName: 'Dr. Ramesh Rao (PHC)', date: '2026-12-08 10:30', mode: 'teleconsult', status: 'accepted', reason: 'BP follow-up and lab report review' },
  { id: 'a2', patientName: 'Raju Gowda', doctorName: 'Dr. Anitha S (CHC)', date: '2026-12-09 11:00', mode: 'in_person', status: 'requested', reason: 'Persistent knee pain' },
];

export const MOCK_RECORDS = [
  { id: 'rec1', type: 'History', title: 'Hypertension Monitoring', date: '2026-10-12', summary: 'Started lifestyle dietary counselling at Kirugavalu PHC.' },
  { id: 'rec2', type: 'Allergy', title: 'Sulfonamide Antibiotics', date: '2024-05-03', summary: 'Reported skin rash (moderate severity). Avoid sulfa drugs.' },
  { id: 'rec3', type: 'Prescription', title: 'Amlodipine 5mg (Doctor-Entered)', date: '2026-11-01', summary: '1 tablet every morning after breakfast — prescribed by Dr. Ramesh Rao.' },
];

export const MOCK_CONSENTS = [
  { id: 'con1', recipient: 'Dr. Ramesh Rao (Kirugavalu PHC)', purpose: 'Doctor Consultation & Records', expiresAt: '2027-01-31', status: 'granted' },
  { id: 'con2', recipient: 'Suresh Kumar (Son - Caregiver)', purpose: 'Caregiver Delegated Access', expiresAt: '2027-06-30', status: 'granted' },
];

export const MOCK_ANALYTICS_AGGREGATES = [
  { group: 'Mandya Block A (n=42)', highBpPct: 24, highSugarPct: 16, visits: 118 },
  { group: 'Mandya Block B (n=31)', highBpPct: 19, highSugarPct: 13, visits: 86 },
  { group: 'Maddur Block C (n=27)', highBpPct: 28, highSugarPct: 21, visits: 94 },
  { group: 'Suppressed Group (<10 users)', highBpPct: null, highSugarPct: null, visits: null, suppressed: true },
];
