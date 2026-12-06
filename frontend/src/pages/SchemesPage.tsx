import { useEffect, useState } from 'react';
import { ExternalLink, Globe, Volume2 } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_SCHEMES, type MockSchemeTranslation } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useApp } from '../context/AppContext';
import { SUPPORTED_LANGUAGES, type SupportedLangCode } from '../i18n';

interface SchemeItem {
  id: string;
  slug: string;
  title: string;
  summary: string;
  eligibility: string;
  benefits: string;
  level: string;
  state_name: string | null;
  official_url: string;
  publisher: string;
  last_checked_at: string;
  translations?: Partial<Record<SupportedLangCode, MockSchemeTranslation>>;
}

interface SchemePageCopy {
  title: string;
  subtitle: string;
  languageLabel: string;
  filterLabel: string;
  allLevels: string;
  centralSchemes: string;
  stateSchemes: string;
  centralBadge: string;
  stateBadge: string;
  lastChecked: string;
  eligibility: string;
  benefits: string;
  publisher: string;
  officialPortal: string;
  listen: string;
  showAllLangs: string;
  hideAllLangs: string;
}

const SCHEMES_COPY: Record<SupportedLangCode, SchemePageCopy> = {
  'en-IN': {
    title: 'Government Healthcare Schemes',
    subtitle: 'Official central & state schemes with eligibility summaries and verified portal links in all 6 languages.',
    languageLabel: 'Schemes Language',
    filterLabel: 'Filter scheme level',
    allLevels: 'All Levels',
    centralSchemes: 'Central Schemes',
    stateSchemes: 'State Schemes',
    centralBadge: 'central',
    stateBadge: 'state',
    lastChecked: 'Last checked',
    eligibility: 'Eligibility',
    benefits: 'Benefits',
    publisher: 'Publisher',
    officialPortal: 'Official Scheme Portal',
    listen: 'Listen',
    showAllLangs: 'All 6 Languages',
    hideAllLangs: 'Single Language',
  },
  'hi-IN': {
    title: 'सरकारी स्वास्थ्य योजनाएं',
    subtitle: 'सभी 6 भाषाओं में पात्रता विवरण, लाभ और सत्यापित पोर्टल लिंक।',
    languageLabel: 'योजना भाषा',
    filterLabel: 'योजना स्तर चुनें',
    allLevels: 'सभी स्तर',
    centralSchemes: 'केंद्रीय योजनाएं',
    stateSchemes: 'राज्य योजनाएं',
    centralBadge: 'केंद्रीय',
    stateBadge: 'राज्य',
    lastChecked: 'अंतिम जांच',
    eligibility: 'पात्रता',
    benefits: 'लाभ',
    publisher: 'प्रकाशक',
    officialPortal: 'आधिकारिक योजना पोर्टल',
    listen: 'सुनें',
    showAllLangs: 'सभी 6 भाषाएं',
    hideAllLangs: 'एक भाषा',
  },
  'kn-IN': {
    title: 'ಸರ್ಕಾರಿ ಆರೋಗ್ಯ ಯೋಜನೆಗಳು',
    subtitle: 'ಎಲ್ಲಾ 6 ಭಾಷೆಗಳಲ್ಲಿ ಅರ್ಹತೆ, ಪ್ರಯೋಜನಗಳು ಮತ್ತು ಅಧಿಕೃತ ಪೋರ್ಟಲ್ ಲಿಂಕ್‌ಗಳು.',
    languageLabel: 'ಯೋಜನೆ ಭಾಷೆ',
    filterLabel: 'ಯೋಜನೆ ಮಟ್ಟ',
    allLevels: 'ಎಲ್ಲಾ ಮಟ್ಟಗಳು',
    centralSchemes: 'ಕೇಂದ್ರ ಯೋಜನೆಗಳು',
    stateSchemes: 'ರಾಜ್ಯ ಯೋಜನೆಗಳು',
    centralBadge: 'ಕೇಂದ್ರ',
    stateBadge: 'ರಾಜ್ಯ',
    lastChecked: 'ಕೊನೆಯ ಪರಿಶೀಲನೆ',
    eligibility: 'ಅರ್ಹತೆ',
    benefits: 'ಪ್ರಯೋಜನಗಳು',
    publisher: 'ಪ್ರಕಾಶಕರು',
    officialPortal: 'ಅಧಿಕೃತ ಯೋಜನೆ ಪೋರ್ಟಲ್',
    listen: 'ಕೇಳಿ',
    showAllLangs: 'ಎಲ್ಲಾ 6 ಭಾಷೆಗಳು',
    hideAllLangs: 'ಒಂದೇ ಭಾಷೆ',
  },
  'ta-IN': {
    title: 'அரசு சுகாதார திட்டங்கள்',
    subtitle: 'அனைத்து 6 மொழிகளிலும் தகுதி, பயன்கள் மற்றும் அதிகாரப்பூர்வ இணையதள இணைப்புகள்.',
    languageLabel: 'திட்ட மொழி',
    filterLabel: 'திட்ட நிலை',
    allLevels: 'அனைத்து நிலைகளும்',
    centralSchemes: 'மத்திய திட்டங்கள்',
    stateSchemes: 'மாநில திட்டங்கள்',
    centralBadge: 'மத்திய',
    stateBadge: 'மாநில',
    lastChecked: 'கடைசி சரிபார்ப்பு',
    eligibility: 'தகுதி',
    benefits: 'நன்மைகள்',
    publisher: 'வெளியீட்டாளர்',
    officialPortal: 'அதிகாரப்பூர்வ திட்ட இணையதளம்',
    listen: 'கேள்',
    showAllLangs: 'அனைத்து 6 மொழிகள்',
    hideAllLangs: 'ஒரே மொழி',
  },
  'te-IN': {
    title: 'ప్రభుత్వ ఆరోగ్య పథకాలు',
    subtitle: 'అన్ని 6 భాషలలో అర్హత, ప్రయోజనాలు మరియు అధికారిక పోర్టల్ లింక్‌లు.',
    languageLabel: 'పథకం భాష',
    filterLabel: 'పథకం స్థాయి',
    allLevels: 'అన్ని స్థాయిలు',
    centralSchemes: 'కేంద్ర పథకాలు',
    stateSchemes: 'రాష్ట్ర పథకాలు',
    centralBadge: 'కేంద్ర',
    stateBadge: 'రాష్ట్ర',
    lastChecked: 'చివరి తనిఖీ',
    eligibility: 'అర్హత',
    benefits: 'ప్రయోజనాలు',
    publisher: 'ప్రచురణకర్త',
    officialPortal: 'అధికారిక పథకం పోర్టల్',
    listen: 'వినండి',
    showAllLangs: 'అన్ని 6 భాషలు',
    hideAllLangs: 'ఒకే భాష',
  },
  'ml-IN': {
    title: 'സർക്കാർ ആരോഗ്യ പദ്ധതികൾ',
    subtitle: 'എല്ലാ 6 ഭാഷകളിലും യോഗ്യത, ആനുകൂല്യങ്ങൾ, ഔദ്യോഗിക പോർട്ടൽ ലിങ്കുകൾ എന്നിവ.',
    languageLabel: 'പദ്ധതി ഭാഷ',
    filterLabel: 'പദ്ധതി തലം',
    allLevels: 'എല്ലാ തലങ്ങളും',
    centralSchemes: 'കേന്ദ്ര പദ്ധതികൾ',
    stateSchemes: 'സംസ്ഥാന പദ്ധതികൾ',
    centralBadge: 'കേന്ദ്ര',
    stateBadge: 'സംസ്ഥാന',
    lastChecked: 'അവസാന പരിശോധന',
    eligibility: 'യോഗ്യത',
    benefits: 'ആനുകൂല്യങ്ങൾ',
    publisher: 'പ്രസാധകൻ',
    officialPortal: 'ഔദ്യോഗിക പദ്ധതി പോർട്ടൽ',
    listen: 'കേൾക്കുക',
    showAllLangs: 'എല്ലാ 6 ഭാഷകളും',
    hideAllLangs: 'ഒറ്റ ഭാഷ',
  },
};

function resolveLang(raw: string | undefined): SupportedLangCode {
  const found = SUPPORTED_LANGUAGES.find((item) => item.code === raw);
  return found ? found.code : 'en-IN';
}

function buildSpeechText(
  item: MockSchemeTranslation,
  copy: SchemePageCopy
): string {
  return `${item.title}. ${item.summary} ${copy.eligibility}: ${item.eligibility} ${copy.benefits}: ${item.benefits}`;
}

export default function SchemesPage() {
  const { i18n } = useTranslation();
  const lang = resolveLang(i18n.language);
  const copy = SCHEMES_COPY[lang];

  const { isOffline, speak } = useApp();
  const [levelFilter, setLevelFilter] = useState<'all' | 'central' | 'state'>('all');
  const [showAllLanguages, setShowAllLanguages] = useState(false);
  const [expandedSchemeIds, setExpandedSchemeIds] = useState<Record<string, boolean>>({});
  const [schemes, setSchemes] = useState<SchemeItem[]>(() =>
    MOCK_SCHEMES.map((s) => ({
      id: s.id,
      slug: s.id,
      title: s.translations[lang]?.title ?? s.name,
      summary: s.translations[lang]?.summary ?? s.summary,
      eligibility: s.translations[lang]?.eligibility ?? s.eligibility,
      benefits: s.translations[lang]?.benefits ?? s.benefits,
      level: s.level.toLowerCase() === 'central' ? 'central' : 'state',
      state_name: (s as { stateName?: string }).stateName ?? null,
      official_url: s.url,
      publisher: s.publisher,
      last_checked_at: s.lastChecked,
      translations: s.translations,
    }))
  );

  useEffect(() => {
    if (isOffline) return;
    const params = new URLSearchParams({ lang });
    if (levelFilter !== 'all') params.set('level', levelFilter);
    apiFetch<SchemeItem[]>(`/api/v1/schemes?${params.toString()}`)
      .then((res) => {
        setSchemes(res);
      })
      .catch(() => {});
  }, [lang, levelFilter, isOffline]);

  const visibleSchemes = schemes.filter(
    (s) => levelFilter === 'all' || s.level === levelFilter
  );

  return (
    <div className="space-y-4">
      <Card className="space-y-3">
        <PageHeader
          title={copy.title}
          subtitle={copy.subtitle}
          audioText={`${copy.title}. ${copy.subtitle}`}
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
              <BigActionButton
                variant={showAllLanguages ? 'primary' : 'teal'}
                icon={<Globe className="h-4 w-4" />}
                label={showAllLanguages ? copy.hideAllLangs : copy.showAllLangs}
                onClick={() => setShowAllLanguages((prev) => !prev)}
              />
              <select
                aria-label={copy.filterLabel}
                value={levelFilter}
                onChange={(e) => setLevelFilter(e.target.value as typeof levelFilter)}
                className="rounded-xl border border-slate-300 px-4 py-2 font-semibold"
              >
                <option value="all">{copy.allLevels}</option>
                <option value="central">{copy.centralSchemes}</option>
                <option value="state">{copy.stateSchemes}</option>
              </select>
            </div>
          }
        />
      </Card>

      {visibleSchemes.map((s) => {
        const activeText: MockSchemeTranslation = s.translations?.[lang] ?? {
          title: s.title,
          summary: s.summary,
          eligibility: s.eligibility,
          benefits: s.benefits,
        };
        const hasMultiLang = Boolean(s.translations && Object.keys(s.translations).length > 1);
        const showMulti = hasMultiLang && (showAllLanguages || Boolean(expandedSchemeIds[s.id]));

        return (
          <Card key={s.id}>
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <h2 className="text-xl font-bold text-primary">{activeText.title}</h2>
                <div className="mt-1 flex flex-wrap gap-2">
                  <Badge tone="green">
                    {s.level === 'central' ? copy.centralBadge : copy.stateBadge}
                  </Badge>
                  {s.state_name && <Badge tone="teal">{s.state_name}</Badge>}
                  <Badge tone="slate">
                    {copy.lastChecked}: {s.last_checked_at}
                  </Badge>
                </div>
              </div>
              <button
                type="button"
                onClick={() => speak(buildSpeechText(activeText, copy), lang)}
                aria-label={`${copy.listen}: ${activeText.title}`}
                className="inline-flex min-h-[48px] min-w-[48px] items-center justify-center gap-1.5 rounded-xl border border-teal/40 bg-mint px-3 py-2 text-sm font-semibold text-primary hover:bg-emerald-100"
              >
                <Volume2 className="h-5 w-5 shrink-0" aria-hidden="true" />
                <span>{copy.listen}</span>
              </button>
            </div>

            <p className="mt-3">{activeText.summary}</p>
            <p className="mt-2 text-sm text-slate-700">
              <strong>{copy.eligibility}:</strong> {activeText.eligibility}
            </p>
            <p className="mt-1 text-sm text-slate-700">
              <strong>{copy.benefits}:</strong> {activeText.benefits}
            </p>
            <p className="mt-1 text-xs text-slate-600">
              {copy.publisher}: {s.publisher}
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-4">
              <a
                href={s.official_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 font-bold text-primary underline"
              >
                {copy.officialPortal} <ExternalLink className="h-4 w-4" />
              </a>
              {hasMultiLang && !showAllLanguages && (
                <button
                  type="button"
                  onClick={() =>
                    setExpandedSchemeIds((prev) => ({ ...prev, [s.id]: !prev[s.id] }))
                  }
                  className="inline-flex items-center gap-1 text-xs font-semibold text-primary underline"
                >
                  <Globe className="h-3.5 w-3.5" aria-hidden="true" />
                  {expandedSchemeIds[s.id] ? copy.hideAllLangs : copy.showAllLangs}
                </button>
              )}
            </div>

            {showMulti && s.translations && (
              <div className="mt-4 space-y-2 border-t border-emerald-100 pt-3">
                {SUPPORTED_LANGUAGES.map((item) => {
                  const variant = s.translations?.[item.code];
                  if (!variant || item.code === lang) return null;
                  const itemCopy = SCHEMES_COPY[item.code];
                  return (
                    <div
                      key={item.code}
                      className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm text-slate-800"
                    >
                      <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
                        <span className="text-xs font-bold text-primary">
                          {item.nativeLabel} ({item.label})
                        </span>
                        <button
                          type="button"
                          onClick={() => speak(buildSpeechText(variant, itemCopy), item.code)}
                          className="inline-flex items-center gap-1 rounded-lg border border-emerald-200 bg-white px-2.5 py-1 text-xs font-semibold text-primary hover:bg-emerald-50"
                        >
                          <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
                          <span>{itemCopy.listen}</span>
                        </button>
                      </div>
                      <p className="font-semibold text-primary">{variant.title}</p>
                      <p className="mt-1">{variant.summary}</p>
                      <p className="mt-1 text-xs text-slate-700">
                        <strong>{itemCopy.eligibility}:</strong> {variant.eligibility}
                      </p>
                      <p className="mt-0.5 text-xs text-slate-700">
                        <strong>{itemCopy.benefits}:</strong> {variant.benefits}
                      </p>
                    </div>
                  );
                })}
              </div>
            )}
          </Card>
        );
      })}
    </div>
  );
}
