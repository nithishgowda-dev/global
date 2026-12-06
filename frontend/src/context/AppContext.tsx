import React, { createContext, useContext, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { UserRole } from '../data/mockData';
import type { SupportedLangCode } from '../i18n';
import { clearOfflineQueue } from '../utils/offlineQueue';

interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  start: () => void;
  stop: () => void;
  onresult: ((e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((e: { error: string }) => void) | null;
  onend: (() => void) | null;
}

interface AppContextValue {
  lowDataMode: boolean;
  toggleLowDataMode: () => void;
  isOffline: boolean;
  role: UserRole;
  setRole: (role: UserRole) => void;
  sharedDeviceMode: boolean;
  setSharedDeviceMode: (v: boolean) => void;
  clearLocalSession: () => void;
  sttSupported: boolean;
  ttsSupported: boolean;
  ttsLangVoiceAvailable: boolean;
  voiceSupportNote: string | null;
  isListening: boolean;
  speak: (text: string, overrideLang?: string) => void;
  startListening: (onText: (text: string) => void) => void;
  stopListening: () => void;
}

const AppContext = createContext<AppContextValue | null>(null);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const { i18n } = useTranslation();
  const [lowDataMode, setLowDataMode] = useState(false);
  const [isOffline, setIsOffline] = useState(
    typeof navigator !== 'undefined' ? !navigator.onLine : false
  );
  const [role, setRole] = useState<UserRole>('patient');
  const [sharedDeviceMode, setSharedDeviceModeState] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [recognitionRef, setRecognitionRef] = useState<SpeechRecognitionLike | null>(null);
  const [voiceSupportNote, setVoiceSupportNote] = useState<string | null>(null);
  const [ttsLangVoiceAvailable, setTtsLangVoiceAvailable] = useState(true);

  const sttSupported =
    typeof window !== 'undefined' &&
    ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window);
  const ttsSupported = typeof window !== 'undefined' && 'speechSynthesis' in window;

  const setSharedDeviceMode = (v: boolean) => {
    setSharedDeviceModeState(v);
    if (v) {
      clearOfflineQueue().catch(() => {});
    }
  };

  const clearLocalSession = () => {
    if (typeof sessionStorage !== 'undefined') sessionStorage.clear();
    clearOfflineQueue().catch(() => {});
    setRole('patient');
    setSharedDeviceModeState(false);
  };

  useEffect(() => {
    const goOnline = () => setIsOffline(false);
    const goOffline = () => setIsOffline(true);
    window.addEventListener('online', goOnline);
    window.addEventListener('offline', goOffline);
    return () => {
      window.removeEventListener('online', goOnline);
      window.removeEventListener('offline', goOffline);
    };
  }, []);

  useEffect(() => {
    const lang = (i18n.language || 'en-IN') as SupportedLangCode;
    if (!ttsSupported) {
      setTtsLangVoiceAvailable(false);
      setVoiceSupportNote(
        `Voice output (TTS) is unavailable in this browser for ${lang}. Text is always displayed and typed input works everywhere.`
      );
      return;
    }

    const checkVoices = () => {
      const voices = window.speechSynthesis.getVoices();
      const baseLang = lang.split('-')[0].toLowerCase();
      const hasMatch = voices.some((v) => v.lang.toLowerCase().startsWith(baseLang));
      setTtsLangVoiceAvailable(hasMatch || voices.length === 0);
      if (voices.length > 0 && !hasMatch) {
        setVoiceSupportNote(
          `Your device does not have a ${lang} voice installed. Showing text display and typed input fallback.`
        );
      } else if (!sttSupported) {
        setVoiceSupportNote(
          `Microphone speech input (STT) is not supported in this browser for ${lang}. Please use typed input or action buttons.`
        );
      } else {
        setVoiceSupportNote(null);
      }
    };
    checkVoices();
    window.speechSynthesis.onvoiceschanged = checkVoices;
  }, [i18n.language, ttsSupported, sttSupported]);

  useEffect(() => {
    if (!sharedDeviceMode) return;
    let timer = window.setTimeout(() => {
      clearLocalSession();
    }, 5 * 60 * 1000);
    const reset = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(() => {
        clearLocalSession();
      }, 5 * 60 * 1000);
    };
    window.addEventListener('pointerdown', reset);
    window.addEventListener('keydown', reset);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener('pointerdown', reset);
      window.removeEventListener('keydown', reset);
    };
  }, [sharedDeviceMode]);

  const speak = (text: string, overrideLang?: string) => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window) || lowDataMode) return;
    window.speechSynthesis.cancel();
    const targetLang = overrideLang || i18n.language || 'en-IN';
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = targetLang;
    const voices = window.speechSynthesis.getVoices();
    const baseLang = targetLang.split('-')[0].toLowerCase();
    const matchedVoice =
      voices.find((v) => v.lang.toLowerCase() === targetLang.toLowerCase()) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(baseLang));
    if (matchedVoice) {
      utter.voice = matchedVoice;
    }
    window.speechSynthesis.speak(utter);
  };

  const startListening = (onText: (text: string) => void) => {
    if (!sttSupported) {
      setVoiceSupportNote(
        `Microphone voice recognition is not supported for ${i18n.language} in this browser. Please type your input.`
      );
      return;
    }
    const w = window as unknown as {
      SpeechRecognition?: new () => SpeechRecognitionLike;
      webkitSpeechRecognition?: new () => SpeechRecognitionLike;
    };
    const Ctor = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!Ctor) return;
    const rec = new Ctor();
    rec.lang = i18n.language || 'en-IN';
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    rec.onresult = (e) => {
      const transcript = e.results?.[0]?.[0]?.transcript ?? '';
      if (transcript) onText(transcript);
    };
    rec.onerror = (e) => {
      setVoiceSupportNote(
        `Voice input unavailable for ${rec.lang} (${e.error}). Falling back to typed input.`
      );
      setIsListening(false);
    };
    rec.onend = () => setIsListening(false);
    setRecognitionRef(rec);
    setIsListening(true);
    rec.start();
  };

  const stopListening = () => {
    recognitionRef?.stop();
    setIsListening(false);
  };

  return (
    <AppContext.Provider
      value={{
        lowDataMode,
        toggleLowDataMode: () => setLowDataMode((v) => !v),
        isOffline,
        role,
        setRole,
        sharedDeviceMode,
        setSharedDeviceMode,
        clearLocalSession,
        sttSupported,
        ttsSupported,
        ttsLangVoiceAvailable,
        voiceSupportNote,
        isListening,
        speak,
        startListening,
        stopListening,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}
