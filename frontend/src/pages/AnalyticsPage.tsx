import { Suspense, lazy, useEffect, useState } from 'react';
import { Download } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_ANALYTICS_AGGREGATES } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';

interface AnalyticsGroup {
  group: string;
  patient_count: number | null;
  suppressed: boolean;
  suppression_reason: string | null;
  elevated_bp_pct: number | null;
  elevated_sugar_pct: number | null;
  total_measurements: number | null;
}

interface AnalyticsOverview {
  k_anonymity_threshold: number;
  total_patients: number;
  groups: AnalyticsGroup[];
  facility_distribution: Array<{ facility_type: string; count: number; verified_count: number }>;
  feature_usage: Array<{ action: string; count: number }>;
}

const LazyAnalyticsBarChart = lazy(async () => {
  const { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Legend } = await import('recharts');
  return {
    default: ({ data }: { data: AnalyticsGroup[] }) => (
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data.filter((d) => !d.suppressed)}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="group" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="elevated_bp_pct" fill="#1B5E20" name="Elevated BP %" />
            <Bar dataKey="elevated_sugar_pct" fill="#26A69A" name="Elevated Sugar %" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    ),
  };
});

export default function AnalyticsPage() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const { lowDataMode } = useApp();
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [note, setNote] = useState<string | null>(null);

  useEffect(() => {
    if (!user || !['admin', 'doctor'].includes(user.role)) return;
    apiFetch<AnalyticsOverview>('/api/v1/analytics/overview')
      .then(setOverview)
      .catch(() => setNote('Showing synthetic fallback aggregates (API unreachable).'));
  }, [user]);

  const groups: AnalyticsGroup[] = overview
    ? overview.groups
    : MOCK_ANALYTICS_AGGREGATES.map((m) => ({
        group: m.group,
        patient_count: m.suppressed ? null : m.visits,
        suppressed: Boolean(m.suppressed),
        suppression_reason: m.suppressed ? 'Suppressed under k-anonymity rule (k < 10).' : null,
        elevated_bp_pct: m.highBpPct,
        elevated_sugar_pct: m.highSugarPct,
        total_measurements: m.visits,
      }));

  const exportCsv = () => {
    if (overview) {
      const base = import.meta.env.VITE_API_URL || '';
      window.open(`${base}/api/v1/analytics/export.csv`, '_blank', 'noopener,noreferrer');
      return;
    }
    const header = 'group,patient_count,elevated_bp_pct,elevated_sugar_pct,total_measurements\n';
    const rows = groups
      .filter((r) => !r.suppressed)
      .map((r) => `"${r.group}",${r.patient_count ?? ''},${r.elevated_bp_pct ?? ''},${r.elevated_sugar_pct ?? ''},${r.total_measurements ?? ''}`)
      .join('\n');
    const blob = new Blob([header + rows], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'gramhealth-k-anonymized-analytics.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <Card className="space-y-4">
        <PageHeader
          title="k-Anonymized Analytics"
          subtitle="Groups with fewer than 10 individuals are automatically suppressed. No personal identifiers included."
          rightSlot={
            <BigActionButton icon={<Download className="h-5 w-5" />} label={t('common.exportCsv')} onClick={exportCsv} />
          }
        />

        {!overview && (
          <Badge tone="amber">
            {note || 'Preview synthetic data — sign in as Admin or Doctor for live k-anonymized database aggregates.'}
          </Badge>
        )}

        {!lowDataMode ? (
          <Suspense fallback={<p>Loading chart...</p>}>
            <LazyAnalyticsBarChart data={groups} />
          </Suspense>
        ) : (
          <p className="rounded-xl bg-mint p-3 text-sm font-semibold text-primary">
            Low-Data Mode ON: chart hidden to save data.
          </p>
        )}

        <div className="space-y-3">
          {groups.map((row) => (
            <div key={row.group} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-4">
              <div>
                <p className="font-bold">{row.group}</p>
                {row.suppressed ? (
                  <p className="text-sm text-amber-900">
                    {row.suppression_reason || 'Suppressed under k-anonymity rule (k < 10).'}
                  </p>
                ) : (
                  <p className="text-sm text-slate-700">
                    Patients: {row.patient_count} · Elevated BP: {row.elevated_bp_pct}% · Elevated Sugar: {row.elevated_sugar_pct}% · Readings: {row.total_measurements}
                  </p>
                )}
              </div>
              <Badge tone={row.suppressed ? 'amber' : 'green'}>
                {row.suppressed ? 'Suppressed' : 'k >= 10'}
              </Badge>
            </div>
          ))}
        </div>
      </Card>

      {overview && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <h2 className="text-lg font-bold text-primary mb-2">Facility Distribution</h2>
            <ul className="space-y-2 text-sm">
              {overview.facility_distribution.map((f) => (
                <li key={f.facility_type} className="flex justify-between border-b border-slate-100 pb-1">
                  <span className="font-semibold">{f.facility_type}</span>
                  <span>{f.count} total ({f.verified_count} verified)</span>
                </li>
              ))}
            </ul>
          </Card>

          <Card>
            <h2 className="text-lg font-bold text-primary mb-2">Anonymized Feature Usage</h2>
            <ul className="space-y-2 text-sm">
              {overview.feature_usage.map((u) => (
                <li key={u.action} className="flex justify-between border-b border-slate-100 pb-1">
                  <span className="font-mono text-xs">{u.action}</span>
                  <span className="font-bold">{u.count}</span>
                </li>
              ))}
            </ul>
          </Card>
        </div>
      )}
    </div>
  );
}
