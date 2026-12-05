import { useEffect, useState } from 'react';
import { ExternalLink } from 'lucide-react';
import { AudioLabel, Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_LIBRARY } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';

interface KnowledgeItem {
  id: string;
  title: string;
  publisher: string;
  category: string;
  season_tag?: string | null;
  source_url: string;
  summary_body: string;
  status?: string;
}

export default function HealthLibraryPage() {
  const { user } = useAuth();
  const [season, setSeason] = useState('All');
  const [docs, setDocs] = useState<KnowledgeItem[]>([]);
  const [adminDocs, setAdminDocs] = useState<KnowledgeItem[]>([]);

  useEffect(() => {
    apiFetch<KnowledgeItem[]>('/api/v1/knowledge')
      .then((rows) => {
        if (rows.length > 0) setDocs(rows);
      })
      .catch(() => {
        setDocs(
          MOCK_LIBRARY.map((m) => ({
            id: m.id,
            title: m.title,
            publisher: m.publisher,
            category: m.category,
            season_tag: m.season.toLowerCase(),
            source_url: m.url,
            summary_body: m.summary,
          }))
        );
      });
  }, []);

  useEffect(() => {
    if (user?.role === 'admin') {
      apiFetch<KnowledgeItem[]>('/api/v1/admin/knowledge')
        .then(setAdminDocs)
        .catch(() => {});
    }
  }, [user]);

  const setDocStatus = async (id: string, status: 'approved' | 'retired') => {
    await apiFetch(`/api/v1/admin/knowledge/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    });
    setAdminDocs((prev) => prev.map((d) => (d.id === id ? { ...d, status } : d)));
  };

  const displayList = docs.length > 0 ? docs : MOCK_LIBRARY.map((m) => ({
    id: m.id,
    title: m.title,
    publisher: m.publisher,
    category: m.category,
    season_tag: m.season.toLowerCase(),
    source_url: m.url,
    summary_body: m.summary,
  }));

  const items = displayList.filter(
    (k) => season === 'All' || (k.season_tag || '').toLowerCase() === season.toLowerCase()
  );

  return (
    <div className="space-y-4">
      <Card>
        <PageHeader
          title="Verified Health Awareness Library"
          subtitle="Original short summaries from MoHFW, NHM, ICMR, WHO & NCDC. Cached for offline reading."
        />
        <select
          aria-label="Filter by season"
          value={season}
          onChange={(e) => setSeason(e.target.value)}
          className="rounded-xl border border-slate-300 px-4 py-3"
        >
          <option value="All">All Seasons</option>
          <option value="all_year">All Year</option>
          <option value="monsoon">Monsoon</option>
          <option value="summer">Summer</option>
        </select>
      </Card>

      {user?.role === 'admin' && adminDocs.length > 0 && (
        <Card>
          <h2 className="text-xl font-bold text-primary mb-3">Admin Knowledge Approval Queue</h2>
          <div className="space-y-2">
            {adminDocs.map((d) => (
              <div key={d.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
                <div>
                  <p className="font-bold">{d.title} ({d.publisher})</p>
                  <Badge tone={d.status === 'approved' ? 'green' : 'amber'}>{d.status}</Badge>
                </div>
                <div className="flex gap-2">
                  <BigActionButton label="Approve" onClick={() => setDocStatus(d.id, 'approved')} />
                  <BigActionButton variant="secondary" label="Retire" onClick={() => setDocStatus(d.id, 'retired')} />
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {items.map((item) => (
        <Card key={item.id}>
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h2 className="text-xl font-bold text-primary">{item.title}</h2>
              <div className="mt-1 flex flex-wrap gap-2">
                <Badge tone="teal">{item.publisher}</Badge>
                {item.season_tag && <Badge tone="green">{item.season_tag}</Badge>}
              </div>
            </div>
            <AudioLabel text={`${item.title}. ${item.summary_body}`} />
          </div>
          <p className="mt-3 text-slate-800">{item.summary_body}</p>
          <a
            href={item.source_url}
            target="_blank"
            rel="noreferrer"
            className="mt-3 inline-flex items-center gap-1 font-bold text-primary underline"
          >
            Official Source <ExternalLink className="h-4 w-4" />
          </a>
        </Card>
      ))}
    </div>
  );
}
