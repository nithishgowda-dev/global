import type { SupportedLangCode } from '../i18n';

export type VoiceIntent =
  | { type: 'navigate'; route: string; spokenAck: string }
  | { type: 'language'; lang: SupportedLangCode; spokenAck: string }
  | { type: 'ask_ai'; query: string }
  | { type: 'unknown' };

const ROUTE_RULES: Array<{ keywords: string[]; route: string; ack: string }> = [
  {
    keywords: ['emergency', 'sos', '112', '108', 'आपातकाल', 'ತುರ್ತು', 'அவசரம்', 'అత్యవసరం', 'അടിയന്തരം'],
    route: '/emergency',
    ack: 'Opening Emergency Help',
  },
  {
    keywords: ['report', 'lab', 'रिपोर्ट', 'ವರದಿ', 'அறிக்கை', 'నివేదిక', 'റിപ്പോർട്ട്'],
    route: '/reports',
    ack: 'Opening Report Explainer',
  },
  {
    keywords: ['hospital', 'facility', 'clinic', 'pharmacy', 'अस्पताल', 'ಆಸ್ಪತ್ರೆ', 'மருத்துவமனை', 'ఆసుపత్రి', 'ആശുപത്രി'],
    route: '/facilities',
    ack: 'Opening Nearby Hospitals',
  },
  {
    keywords: ['record', 'prescription', 'allergy', 'रिकॉर्ड', 'ದಾಖಲೆ', 'பதிவு', 'రికార్డు', 'രേഖ'],
    route: '/records',
    ack: 'Opening Health Records',
  },
  {
    keywords: ['vital', 'bp', 'sugar', 'track', 'जाँच', 'ತಪಾಸಣೆ', 'அளவீடு', 'కొలత', 'അളവ്'],
    route: '/tracking',
    ack: 'Opening Health Tracking',
  },
  {
    keywords: ['scheme', 'ayushman', 'pm-jay', 'योजना', 'ಯೋಜನೆ', 'திட்டம்', 'పథకం', 'പദ്ധതി'],
    route: '/schemes',
    ack: 'Opening Government Schemes',
  },
  {
    keywords: ['camp', 'शिविर', 'ಶಿಬಿರ', 'முகாம்', 'శిబిరం', 'ക്യാമ്പ്'],
    route: '/camps',
    ack: 'Opening Health Camps',
  },
  {
    keywords: ['appointment', 'doctor', 'visit', 'मुलाकात', 'ಭೇಟಿ', 'சந்திப்பு', 'అపాయింట్', 'കൂടിക്കാഴ്ച'],
    route: '/appointments',
    ack: 'Opening Appointments',
  },
  {
    keywords: ['library', 'guide', 'पुस्तकालय', 'ಗ್ರಂಥಾಲಯ', 'நூலகம்', 'గ్రంథాలయం', 'ലൈബ്രറി'],
    route: '/library',
    ack: 'Opening Health Library',
  },
  {
    keywords: ['setting', 'privacy', 'consent', 'सेटिंग', 'ಸೆಟ್ಟಿಂಗ್', 'அமைப்பு', 'సెట్టింగ్', 'ക്രമീകരണം'],
    route: '/settings',
    ack: 'Opening Settings',
  },
  {
    keywords: ['chat', 'ask', 'ai', 'एआई', 'ಕೇಳಿ', 'கேள்', 'అడగండి', 'ചോദിക്കൂ'],
    route: '/chat',
    ack: 'Opening Health Assistant',
  },
  {
    keywords: ['home', 'dashboard', 'होम', 'ಮುಖಪುಟ', 'முகப்பு', 'హోమ్', 'ഹോം'],
    route: '/dashboard/patient',
    ack: 'Opening Home Dashboard',
  },
];

const LANG_RULES: Array<{ keywords: string[]; lang: SupportedLangCode; ack: string }> = [
  { keywords: ['hindi', 'हिन्दी', 'हिंदी'], lang: 'hi-IN', ack: 'Switched language to Hindi' },
  { keywords: ['kannada', 'ಕನ್ನಡ'], lang: 'kn-IN', ack: 'Switched language to Kannada' },
  { keywords: ['tamil', 'தமிழ்'], lang: 'ta-IN', ack: 'Switched language to Tamil' },
  { keywords: ['telugu', 'తెలుగు'], lang: 'te-IN', ack: 'Switched language to Telugu' },
  { keywords: ['malayalam', 'മലയാളം'], lang: 'ml-IN', ack: 'Switched language to Malayalam' },
  { keywords: ['english'], lang: 'en-IN', ack: 'Switched language to English' },
];

export function parseVoiceCommand(rawText: string): VoiceIntent {
  const text = rawText.trim().toLowerCase();
  if (!text) return { type: 'unknown' };

  for (const rule of LANG_RULES) {
    if (rule.keywords.some((kw) => text.includes(kw))) {
      return { type: 'language', lang: rule.lang, spokenAck: rule.ack };
    }
  }

  for (const rule of ROUTE_RULES) {
    if (rule.keywords.some((kw) => text.includes(kw))) {
      return { type: 'navigate', route: rule.route, spokenAck: rule.ack };
    }
  }

  if (text.split(/\s+/).length >= 3) {
    return { type: 'ask_ai', query: rawText.trim() };
  }
  return { type: 'unknown' };
}
