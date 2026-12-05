import { useEffect, useState } from 'react';
import { ExternalLink } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { AudioLabel, Badge, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_SCHEMES } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useApp } from '../context/AppContext';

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
}

export default function SchemesPage() {
  const { i18n } = useTranslation();
  const { isOffline } = useApp();
  const [levelFilter, setLevelFilter] = useState<'all' | 'central' | 'state'>('all');
  const [schemes, setSchemes] = useState<SchemeItem[]>(() =>
    MOCK_SCHEMES.map((s) => ({
      id: s.id,
      slug: s.id,
      title: s.name,
      summary: s.summary,
      eligibility: s.eligibility,
      benefits: s.summary,
      level: s.level.toLowerCase() === 'central' ? 'central' : 'state',
      state_name: null,
      official_url: s.url,
      publisher: 'Official Government Portal',
      last_checked_at: s.lastChecked,
    }))
  );

  useEffect(() => {
    if (isOffline) return;
    const params = new URLSearchParams({ lang: i18n.language || 'en-IN' });
    if (levelFilter !== 'all') params.set('level', levelFilter);
    apiFetch<SchemeItem[]>(`/api/v1/schemes?${params.toString()}`)
      .then((res) => {
        if (res.length) setSchemes(res);
      })
      .catch(() => {});
  }, [i18n.language, levelFilter, isOffline]);

  return (
    <div className="space-y-4">
      <Card className="space-y-3">
        <PageHeader
          title="Government Healthcare Schemes"
          subtitle="Official central & state schemes with eligibility summaries and verified portal links."
          rightSlot={
            <select
              aria-label="Filter scheme level"
              value={levelFilter}
              onChange={(e) => setLevelFilter(e.target.value as typeof levelFilter)}
              className="rounded-xl border border-slate-300 px-4 py-2 font-semibold"
            >
              <option value="all">All Levels</option>
              <option value="central">Central Schemes</option>
              <option value="state">State Schemes</option>
            </select>
          }
        />
      </Card>

      {schemes.map((s) => (
        <Card key={s.id}>
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h2 className="text-xl font-bold text-primary">{s.title}</h2>
              <div className="mt-1 flex flex-wrap gap-2">
                <Badge tone="green">{s.level}</Badge>
                {s.state_name && <Badge tone="teal">{s.state_name}</Badge>}
                <Badge tone="slate">Last checked: {s.last_checked_at}</Badge>
              </div>
            </div>
            <AudioLabel text={`${s.title}. ${s.summary} Eligibility: ${s.eligibility}`} />
          </div>
          <p className="mt-3">{s.summary}</p>
          <p className="mt-2 text-sm text-slate-700"><strong>Eligibility:</strong> {s.eligibility}</p>
          <p className="mt-1 text-sm text-slate-700"><strong>Benefits:</strong> {s.benefits}</p>
          <p className="mt-1 text-xs text-slate-600">Publisher: {s.publisher}</p>
          <a
            href={s.official_url}
            target="_blank"
            rel="noreferrer"
            className="mt-3 inline-flex items-center gap-1 font-bold text-primary underline"
          >
            Official Scheme Portal <ExternalLink className="h-4 w-4" />
          </a>
        </Card>
      ))}
    </div>
  );
}
