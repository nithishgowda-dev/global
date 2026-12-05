import React, { useEffect, useState } from 'react';
import { PlusCircle } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_CONSENTS, MOCK_PATIENT, MOCK_RECORDS } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';

interface RecordItem {
  id: string;
  record_type: string;
  title: string;
  summary: string;
  recorded_date: string;
}

interface AllergyItem {
  id: string;
  allergen: string;
  reaction: string | null;
  severity: string;
}

interface RxItem {
  id: string;
  medication_name: string;
  dosage: string;
  frequency_code: string;
  start_date: string;
  end_date: string;
}

export default function HealthRecordsPage() {
  const { user } = useAuth();
  const [patientId, setPatientId] = useState<string | null>(user?.patient_profile_id ?? null);
  const [records, setRecords] = useState<RecordItem[]>([]);
  const [allergies, setAllergies] = useState<AllergyItem[]>([]);
  const [prescriptions, setPrescriptions] = useState<RxItem[]>([]);
  const [title, setTitle] = useState('');
  const [summary, setSummary] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return;
    const load = async () => {
      try {
        let pid = user.patient_profile_id;
        if (!pid) {
          const list = await apiFetch<Array<{ id: string }>>('/api/v1/patients');
          pid = list[0]?.id ?? null;
        }
        setPatientId(pid);
        if (!pid) return;
        const [recs, algs, rxs] = await Promise.all([
          apiFetch<RecordItem[]>(`/api/v1/patients/${pid}/records`),
          apiFetch<AllergyItem[]>(`/api/v1/patients/${pid}/allergies`),
          apiFetch<RxItem[]>(`/api/v1/patients/${pid}/prescriptions`),
        ]);
        setRecords(recs);
        setAllergies(algs);
        setPrescriptions(rxs);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Could not load records');
      }
    };
    load();
  }, [user]);

  const addRecord = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!patientId || !title.trim() || !summary.trim()) return;
    setError('');
    try {
      const created = await apiFetch<RecordItem>(`/api/v1/patients/${patientId}/records`, {
        method: 'POST',
        body: JSON.stringify({
          record_type: 'medical_history',
          title,
          summary,
          recorded_date: new Date().toISOString().slice(0, 10),
        }),
      });
      setRecords((prev) => [created, ...prev]);
      setTitle('');
      setSummary('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save record');
    }
  };

  if (!user) {
    return (
      <div className="space-y-6">
        <Card>
          <PageHeader
            title="Digital Health Records (Mocked Preview)"
            subtitle={`${MOCK_PATIENT.name} · Sign in to access encrypted backend records.`}
            rightSlot={<Badge tone="amber">Preview Only</Badge>}
          />
          <div className="space-y-3">
            {MOCK_RECORDS.map((rec) => (
              <div key={rec.id} className="rounded-xl border border-emerald-200 bg-mint/40 p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-bold text-primary">{rec.title}</span>
                  <Badge tone="teal">{rec.type} · {rec.date}</Badge>
                </div>
                <p className="mt-1 text-slate-800">{rec.summary}</p>
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <h2 className="text-xl font-bold text-primary mb-3">Sample Consent Shares</h2>
          {MOCK_CONSENTS.map((c) => (
            <div key={c.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3 mb-2">
              <div>
                <p className="font-bold">{c.recipient}</p>
                <p className="text-sm text-slate-700">{c.purpose}</p>
              </div>
              <Badge tone="green">{c.status}</Badge>
            </div>
          ))}
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title="Digital Health Records (Encrypted API)"
          subtitle="Every read and write is consent-checked and immutably audit-logged."
          rightSlot={<Badge tone="green">AES-256-GCM Protected</Badge>}
        />
        {error && <p role="alert" className="mb-3 rounded-xl bg-red-100 p-3 font-semibold text-red-900">{error}</p>}

        {patientId && (
          <form onSubmit={addRecord} className="mb-5 grid gap-3 sm:grid-cols-3 items-end">
            <div>
              <label className="block font-bold" htmlFor="rec-title">Record Title</label>
              <input id="rec-title" required value={title} onChange={(e) => setTitle(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <div>
              <label className="block font-bold" htmlFor="rec-summary">Summary</label>
              <input id="rec-summary" required value={summary} onChange={(e) => setSummary(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2" />
            </div>
            <BigActionButton type="submit" icon={<PlusCircle className="h-5 w-5" />} label="Add Health Record" />
          </form>
        )}

        <div className="space-y-3">
          {records.map((rec) => (
            <div key={rec.id} className="rounded-xl border border-emerald-200 bg-mint/40 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="font-bold text-primary">{rec.title}</span>
                <Badge tone="teal">{rec.record_type} · {rec.recorded_date}</Badge>
              </div>
              <p className="mt-1 text-slate-800">{rec.summary}</p>
            </div>
          ))}
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="text-xl font-bold text-primary mb-3">Allergies</h2>
          {allergies.length === 0 ? <p className="text-slate-600">No allergies recorded.</p> : allergies.map((a) => (
            <div key={a.id} className="rounded-xl border border-slate-200 p-3 mb-2">
              <p className="font-bold">{a.allergen} <Badge tone="amber">{a.severity}</Badge></p>
              {a.reaction && <p className="text-sm text-slate-700">Reaction: {a.reaction}</p>}
            </div>
          ))}
        </Card>
        <Card>
          <h2 className="text-xl font-bold text-primary mb-3">Doctor Prescriptions (Reminder Source)</h2>
          {prescriptions.length === 0 ? <p className="text-slate-600">No active prescriptions.</p> : prescriptions.map((rx) => (
            <div key={rx.id} className="rounded-xl border border-slate-200 p-3 mb-2">
              <p className="font-bold">{rx.medication_name} — {rx.dosage} ({rx.frequency_code})</p>
              <p className="text-sm text-slate-700">{rx.start_date} to {rx.end_date}</p>
            </div>
          ))}
        </Card>
      </div>
    </div>
  );
}
