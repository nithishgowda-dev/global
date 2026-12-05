import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import { en } from './locales/en';
import { hi } from './locales/hi';
import { kn } from './locales/kn';
import { ta } from './locales/ta';
import { te } from './locales/te';
import { ml } from './locales/ml';

export const SUPPORTED_LANGUAGES = [
  { code: 'en-IN', label: 'English', nativeLabel: 'English' },
  { code: 'hi-IN', label: 'Hindi', nativeLabel: 'हिन्दी' },
  { code: 'kn-IN', label: 'Kannada', nativeLabel: 'ಕನ್ನಡ' },
  { code: 'ta-IN', label: 'Tamil', nativeLabel: 'தமிழ்' },
  { code: 'te-IN', label: 'Telugu', nativeLabel: 'తెలుగు' },
  { code: 'ml-IN', label: 'Malayalam', nativeLabel: 'മലയാളം' },
] as const;

export type SupportedLangCode = (typeof SUPPORTED_LANGUAGES)[number]['code'];

i18n.use(initReactI18next).init({
  resources: {
    'en-IN': { translation: en },
    'hi-IN': { translation: hi },
    'kn-IN': { translation: kn },
    'ta-IN': { translation: ta },
    'te-IN': { translation: te },
    'ml-IN': { translation: ml },
  },
  lng: 'en-IN',
  fallbackLng: 'en-IN',
  interpolation: { escapeValue: false },
});

export default i18n;
