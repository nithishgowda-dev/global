import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Mic, Square, Volume2, FileText, Hospital, PhoneCall, MessageSquareHeart } from 'lucide-react';
import { AudioLabel, Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { useApp } from '../context/AppContext';
import { SUPPORTED_LANGUAGES } from '../i18n';
import { apiFetch } from '../api/client';
import { parseVoiceCommand } from '../utils/voiceCommands';

interface CommandHint {
  phrase: string;
  route: string;
  label: string;
}

const FALLBACK_HINTS: CommandHint[] = [
  { phrase: 'go to reports', route: '/reports', label: 'Reports' },
  { phrase: 'find hospital', route: '/facilities', label: 'Hospitals' },
  { phrase: 'open emergency', route: '/emergency', label: 'Emergency (112/108)' },
  { phrase: 'ask ai', route: '/chat', label: 'Ask AI' },
];

export default function VoiceAssistantPage() {
  const navigate = useNavigate();
  const { i18n } = useTranslation();
  const {
    sttSupported,
    ttsSupported,
    ttsLangVoiceAvailable,
    voiceSupportNote,
    isListening,
    startListening,
    stopListening,
    speak,
  } = useApp();
  const [transcript, setTranscript] = useState('');
  const [hints, setHints] = useState<CommandHint[]>(FALLBACK_HINTS);
  const [statusMsg, setStatusMsg] = useState(
    'Tap the microphone or type a command like "go to reports", "find hospital", or "switch to hindi".'
  );

  useEffect(() => {
    apiFetch<{ commands: CommandHint[] }>(`/api/v1/voice/commands?lang=${i18n.language}`)
      .then((res) => {
        if (res.commands?.length) setHints(res.commands);
      })
      .catch(() => setHints(FALLBACK_HINTS));
  }, [i18n.language]);

  const handleCommand = (raw: string) => {
    setTranscript(raw);
    const intent = parseVoiceCommand(raw);
    if (intent.type === 'language') {
      i18n.changeLanguage(intent.lang);
      setStatusMsg(intent.spokenAck);
      speak(intent.spokenAck);
    } else if (intent.type === 'navigate') {
      setStatusMsg(intent.spokenAck);
      speak(intent.spokenAck);
      navigate(intent.route);
    } else if (intent.type === 'ask_ai') {
      const msg = `Opening Health Assistant for: "${intent.query}"`;
      setStatusMsg(msg);
      speak(msg);
      navigate('/chat');
    } else {
      const reply = `Heard "${raw}". Try: "go to reports", "find hospital", "open emergency", or switch language.`;
      setStatusMsg(reply);
      speak(reply);
    }
  };

  const spokenMenuText = hints.map((h) => `Say ${h.phrase} to open ${h.label}`).join('. ');

  return (
    <div className="space-y-6 mx-auto max-w-3xl">
      <Card className="space-y-5">
        <PageHeader
          title="Voice-First Navigation & Assistant"
          subtitle="Browser Web Speech API (en-IN, hi-IN, kn-IN, ta-IN, te-IN, ml-IN) with instant text fallback."
          audioText={spokenMenuText}
          rightSlot={
            <div className="flex flex-wrap gap-2">
              <Badge tone={sttSupported ? 'green' : 'amber'}>
                {sttSupported ? 'Mic Ready' : 'Mic Unavailable (Typed Fallback)'}
              </Badge>
              <Badge tone={ttsSupported && ttsLangVoiceAvailable ? 'green' : 'amber'}>
                {ttsSupported && ttsLangVoiceAvailable ? 'Voice Output Ready' : 'Text Display Mode'}
              </Badge>
            </div>
          }
        />

        <div>
          <label className="block font-bold" htmlFor="voice-lang-switch">Switch Voice Language Anytime</label>
          <select
            id="voice-lang-switch"
            value={i18n.language}
            onChange={(e) => i18n.changeLanguage(e.target.value)}
            className="mt-1 w-full max-w-xs rounded-xl border border-slate-300 px-4 py-3"
          >
            {SUPPORTED_LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>{l.nativeLabel} ({l.code})</option>
            ))}
          </select>
        </div>

        {(voiceSupportNote || !sttSupported) && (
          <div role="alert" className="rounded-xl border border-amber-300 bg-amber-50 p-4 text-amber-950 font-semibold">
            {voiceSupportNote ||
              `Speech recognition is not supported on this browser for ${i18n.language}. Please use typed input or tap any big button below.`}
          </div>
        )}

        <div className="flex flex-wrap gap-3">
          <BigActionButton
            icon={isListening ? <Square className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
            label={isListening ? 'Stop Listening' : 'Tap to Speak'}
            onClick={() => (isListening ? stopListening() : startListening(handleCommand))}
            disabled={!sttSupported}
          />
          {ttsSupported && (
            <BigActionButton
              variant="teal"
              icon={<Volume2 className="h-5 w-5" />}
              label="Read Menu Aloud"
              onClick={() => speak(spokenMenuText)}
            />
          )}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleCommand(transcript);
          }}
          className="flex flex-wrap gap-2"
        >
          <input
            aria-label="Typed voice command fallback"
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            placeholder='Type command e.g. "go to reports" or "find hospital"'
            className="flex-1 min-w-[200px] rounded-xl border border-slate-300 px-4 py-3"
          />
          <BigActionButton type="submit" label="Run Command" />
        </form>

        <p role="status" className="rounded-xl bg-mint p-4 font-semibold text-primary">
          {statusMsg}
        </p>
      </Card>

      <Card>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-xl font-bold text-primary">Spoken Menu Shortcuts ({i18n.language})</h2>
          <AudioLabel text={spokenMenuText} />
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          {hints.map((h) => (
            <button
              key={h.route + h.phrase}
              type="button"
              onClick={() => handleCommand(h.phrase)}
              className="flex min-h-[60px] items-center justify-between rounded-2xl border-2 border-primary bg-white px-4 py-3 text-left font-bold text-primary hover:bg-mint"
            >
              <span className="flex items-center gap-2">
                {h.route === '/reports' && <FileText className="h-5 w-5" />}
                {h.route === '/facilities' && <Hospital className="h-5 w-5" />}
                {h.route === '/emergency' && <PhoneCall className="h-5 w-5 text-red-700" />}
                {h.route === '/chat' && <MessageSquareHeart className="h-5 w-5" />}
                <span>"{h.phrase}"</span>
              </span>
              <span className="text-sm text-slate-700">{h.label}</span>
            </button>
          ))}
        </div>
      </Card>
    </div>
  );
}
