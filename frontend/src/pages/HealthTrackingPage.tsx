import React, { Suspense, lazy, useEffect, useState } from 'react';
import { Activity, PlusCircle, RefreshCw, AlertTriangle } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_MEASUREMENTS } from '../data/mockData';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import { apiFetch } from '../api/client';
import {
  enqueueOfflineItem,
  listOfflineItems,
  removeOfflineItems,
  type QueuedSyncItem,
} from '../utils/offlineQueue';

interface ApiMeasurement {
  id: string;
  patient_id: string;
  client_idempotency_key: string | null;
  measurement_type: string;
  systolic_mmhg: number | null;
  diastolic_mmhg: number | null;
  pulse_bpm: number | null;
  glucose_mg_dl: number | null;
  glucose_context: string | null;
  temperature_c: number | null;
  weight_kg: number | null;
  spo2_pct: number | null;
  measured_at: string;
  rule_flag: 'normal' | 'caution' | 'urgent_review' | string;
  flag_explanation: string | null;
  flag_source_citation: string | null;
  ml_anomaly_score: number | null;
  ml_is_secondary_anomaly: boolean;
  ml_note: string;
  pendingSync?: boolean;
}

interface TrendResponse {
  patient_id: string;
  window_days: number;
  total_count: number;
  urgent_count: number;
  caution_count: number;
  normal_count: number;
  avg_systolic: number | null;
  avg_diastolic: number | null;
  avg_glucose_mg_dl: number | null;
  avg_temperature_c: number | null;
  avg_weight_kg: number | null;
  avg_spo2_pct: number | null;
  items: ApiMeasurement[];
}

const LazyVitalsChart = lazy(async () => {
  const { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } = await import('recharts');
  return {
    default: ({ data }: { data: Array<{ date: string; systolic?: number; diastolic?: number; glucose?: number }> }) => (
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="systolic" stroke="#1B5E20" strokeWidth={3} name="Systolic (mmHg)" />
            <Line type="monotone" dataKey="diastolic" stroke="#26A69A" strokeWidth={3} name="Diastolic (mmHg)" />
            <Line type="monotone" dataKey="glucose" stroke="#D97706" strokeWidth={3} name="Sugar (mg/dL)" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    ),
  };
});

function formatLocalFlag(
  type: string,
  vals: {
    systolic?: number;
    diastolic?: number;
    glucose?: number;
    glucoseContext?: string;
    temp?: number;
    spo2?: number;
    weight?: number;
  }
): { flag: string; explanation: string; citation: string } {
  if (type === 'blood_pressure') {
    const s = vals.systolic ?? 120;
    const d = vals.diastolic ?? 80;
    if (s >= 180 || d >= 120) {
      return {
        flag: 'urgent_review',
        explanation: `Systolic ${s}/${d} mmHg is above the 180/120 urgent-review threshold per WHO HEARTS 2021 — discuss with a doctor immediately.`,
        citation: 'WHO HEARTS Technical Package (2021)',
      };
    }
    if (s >= 140 || d >= 90) {
      return {
        flag: 'caution',
        explanation: `Reading ${s}/${d} mmHg is above the 140/90 threshold per WHO HEARTS 2021 — discuss with a doctor.`,
        citation: 'WHO HEARTS Technical Package (2021)',
      };
    }
    return {
      flag: 'normal',
      explanation: `Reading ${s}/${d} mmHg is within routine reference targets per WHO HEARTS 2021 — discuss with a doctor at routine visits.`,
      citation: 'WHO HEARTS Technical Package (2021)',
    };
  }
  if (type === 'blood_sugar') {
    const g = vals.glucose ?? 95;
    const ctx = vals.glucoseContext || 'fasting';
    if (g >= 300 || g < 54) {
      return {
        flag: 'urgent_review',
        explanation: `Blood sugar ${g} mg/dL (${ctx}) requires urgent review per ICMR Diabetes Guidelines 2018 — discuss with a doctor immediately.`,
        citation: 'ICMR Diabetes Guidelines (2018)',
      };
    }
    if ((ctx === 'fasting' && g >= 126) || (ctx !== 'fasting' && g >= 200) || g < 70) {
      return {
        flag: 'caution',
        explanation: `Blood sugar ${g} mg/dL (${ctx}) is outside routine targets per ICMR Diabetes Guidelines 2018 — discuss with a doctor.`,
        citation: 'ICMR Diabetes Guidelines (2018)',
      };
    }
    return {
      flag: 'normal',
      explanation: `Blood sugar ${g} mg/dL (${ctx}) is within routine targets per ICMR Guidelines.`,
      citation: 'ICMR Diabetes Guidelines (2018)',
    };
  }
  return {
    flag: 'normal',
    explanation: 'Reading saved — discuss with a doctor if symptoms change.',
    citation: 'MoHFW Primary Care Guidelines',
  };
}

export default function HealthTrackingPage() {
  const { lowDataMode, isOffline, sharedDeviceMode } = useApp();
  const { user } = useAuth();

  const [patientId, setPatientId] = useState<string>(user?.patient_profile_id || '');
  const [patients, setPatients] = useState<Array<{ id: string; full_name: string }>>([]);
  const [windowDays, setWindowDays] = useState<7 | 30 | 90>(30);
  const [trend, setTrend] = useState<TrendResponse | null>(null);
  const [pendingQueue, setPendingQueue] = useState<QueuedSyncItem[]>([]);
  const [fallbackItems, setFallbackItems] = useState<ApiMeasurement[]>(() =>
    MOCK_MEASUREMENTS.map((m) => ({
      id: m.id,
      patient_id: 'demo',
      client_idempotency_key: null,
      measurement_type: m.type,
      systolic_mmhg: m.systolic ?? null,
      diastolic_mmhg: m.diastolic ?? null,
      pulse_bpm: null,
      glucose_mg_dl: m.glucose ?? null,
      glucose_context: m.type === 'blood_sugar' ? 'fasting' : null,
      temperature_c: null,
      weight_kg: null,
      spo2_pct: null,
      measured_at: m.date,
      rule_flag: m.flag,
      flag_explanation: m.citation,
      flag_source_citation: 'WHO HEARTS 2021 / ICMR',
      ml_anomaly_score: null,
      ml_is_secondary_anomaly: false,
      ml_note: 'Secondary statistical signal only',
    }))
  );

  const [mType, setMType] = useState<'blood_pressure' | 'blood_sugar' | 'temperature' | 'weight' | 'spo2'>('blood_pressure');
  const [sys, setSys] = useState('128');
  const [dia, setDia] = useState('82');
  const [glucose, setGlucose] = useState('108');
  const [glucoseCtx, setGlucoseCtx] = useState<'fasting' | 'post_meal' | 'random'>('fasting');
  const [tempC, setTempC] = useState('36.8');
  const [weightKg, setWeightKg] = useState('62');
  const [spo2, setSpo2] = useState('98');
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!sharedDeviceMode) {
      listOfflineItems('measurement').then(setPendingQueue).catch(() => {});
    }
  }, [sharedDeviceMode]);

  useEffect(() => {
    if (!user) return;
    if (user.patient_profile_id) {
      setPatientId(user.patient_profile_id);
      return;
    }
    if (['caregiver', 'health_worker', 'doctor'].includes(user.role)) {
      apiFetch<Array<{ id: string; full_name: string }>>('/api/v1/patients')
        .then((list) => {
          setPatients(list);
          if (list.length > 0 && !patientId) setPatientId(list[0].id);
        })
        .catch(() => {});
    }
  }, [user, patientId]);

  const loadMeasurements = async (targetPatientId: string, days: number) => {
    if (!targetPatientId || !user) return;
    try {
      const data = await apiFetch<TrendResponse>(
        `/api/v1/patients/${targetPatientId}/measurements?days=${days}`
      );
      setTrend(data);
    } catch {
      // Keep local fallback when offline or server unreachable
    }
  };

  useEffect(() => {
    if (patientId && user && !isOffline) {
      loadMeasurements(patientId, windowDays);
    }
  }, [patientId, windowDays, user, isOffline]);

  const syncPending = async () => {
    if (!patientId || !pendingQueue.length || isOffline || sharedDeviceMode) return;
    const forPatient = pendingQueue.filter((q) => q.patientId === patientId || q.patientId === 'local');
    if (!forPatient.length) return;
    try {
      const res = await apiFetch<{ synced_count: number; deduplicated_count: number }>(
        `/api/v1/patients/${patientId}/measurements/sync`,
        {
          method: 'POST',
          body: JSON.stringify({ items: forPatient.map((q) => q.payload) }),
        }
      );
      await removeOfflineItems(forPatient.map((q) => q.id));
      setPendingQueue(await listOfflineItems('measurement'));
      setStatusMsg(`Synced ${res.synced_count} offline reading(s) (${res.deduplicated_count} deduplicated).`);
      await loadMeasurements(patientId, windowDays);
    } catch {
      setStatusMsg('Could not sync queued readings yet — still queued safely offline.');
    }
  };

  useEffect(() => {
    if (!isOffline && patientId && pendingQueue.length > 0 && user && !sharedDeviceMode) {
      syncPending();
    }
  }, [isOffline, patientId, user]);

  const buildPayload = () => {
    const idempotencyKey =
      typeof crypto !== 'undefined' && 'randomUUID' in crypto
        ? crypto.randomUUID()
        : `key-${Date.now()}-${Math.random().toString(16).slice(2, 10)}`;

    const base: Record<string, unknown> = {
      measurement_type: mType,
      client_idempotency_key: idempotencyKey,
      measured_at: new Date().toISOString(),
    };
    if (mType === 'blood_pressure') {
      base.systolic_mmhg = Number(sys);
      base.diastolic_mmhg = Number(dia);
    } else if (mType === 'blood_sugar') {
      base.glucose_mg_dl = Number(glucose);
      base.glucose_context = glucoseCtx;
    } else if (mType === 'temperature') {
      base.temperature_c = Number(tempC);
    } else if (mType === 'weight') {
      base.weight_kg = Number(weightKg);
    } else if (mType === 'spo2') {
      base.spo2_pct = Number(spo2);
    }
    return { idempotencyKey, payload: base };
  };

  const addReading = async (e: React.FormEvent) => {
    e.preventDefault();
    const { idempotencyKey, payload } = buildPayload();

    if (user && patientId && !isOffline) {
      try {
        const created = await apiFetch<ApiMeasurement>(
          `/api/v1/patients/${patientId}/measurements`,
          { method: 'POST', body: JSON.stringify(payload) }
        );
        setStatusMsg(`Saved reading (${created.rule_flag}).`);
        await loadMeasurements(patientId, windowDays);
        return;
      } catch {
        // Fall through to offline queue if network fails
      }
    }

    const localEval = formatLocalFlag(mType, {
      systolic: Number(sys),
      diastolic: Number(dia),
      glucose: Number(glucose),
      glucoseContext: glucoseCtx,
      temp: Number(tempC),
      weight: Number(weightKg),
      spo2: Number(spo2),
    });

    if (sharedDeviceMode) {
      setStatusMsg('Shared-device mode active: reading NOT stored offline in IndexedDB.');
    } else {
      await enqueueOfflineItem({
        id: idempotencyKey,
        kind: 'measurement',
        patientId: patientId || 'local',
        payload,
        createdAt: new Date().toISOString(),
      });
      setPendingQueue(await listOfflineItems('measurement'));
      setStatusMsg('Queued in IndexedDB with Pending Sync badge.');
    }

    setFallbackItems((prev) => [
      {
        id: idempotencyKey,
        patient_id: patientId || 'demo',
        client_idempotency_key: idempotencyKey,
        measurement_type: mType,
        systolic_mmhg: mType === 'blood_pressure' ? Number(sys) : null,
        diastolic_mmhg: mType === 'blood_pressure' ? Number(dia) : null,
        pulse_bpm: null,
        glucose_mg_dl: mType === 'blood_sugar' ? Number(glucose) : null,
        glucose_context: mType === 'blood_sugar' ? glucoseCtx : null,
        temperature_c: mType === 'temperature' ? Number(tempC) : null,
        weight_kg: mType === 'weight' ? Number(weightKg) : null,
        spo2_pct: mType === 'spo2' ? Number(spo2) : null,
        measured_at: new Date().toISOString().slice(0, 10),
        rule_flag: localEval.flag,
        flag_explanation: localEval.explanation,
        flag_source_citation: localEval.citation,
        ml_anomaly_score: null,
        ml_is_secondary_anomaly: false,
        ml_note: 'Secondary statistical signal computed when synced.',
        pendingSync: !sharedDeviceMode,
      },
      ...prev,
    ]);
  };

  const pendingItemsAsMeasurements: ApiMeasurement[] = pendingQueue.map((q) => {
    const p = q.payload;
    return {
      id: q.id,
      patient_id: q.patientId,
      client_idempotency_key: q.id,
      measurement_type: String(p.measurement_type),
      systolic_mmhg: p.systolic_mmhg ? Number(p.systolic_mmhg) : null,
      diastolic_mmhg: p.diastolic_mmhg ? Number(p.diastolic_mmhg) : null,
      pulse_bpm: null,
      glucose_mg_dl: p.glucose_mg_dl ? Number(p.glucose_mg_dl) : null,
      glucose_context: p.glucose_context ? String(p.glucose_context) : null,
      temperature_c: p.temperature_c ? Number(p.temperature_c) : null,
      weight_kg: p.weight_kg ? Number(p.weight_kg) : null,
      spo2_pct: p.spo2_pct ? Number(p.spo2_pct) : null,
      measured_at: q.createdAt.slice(0, 10),
      rule_flag: 'caution',
      flag_explanation: 'Stored locally offline — will be evaluated & synced when back online.',
      flag_source_citation: 'Offline IndexedDB Queue',
      ml_anomaly_score: null,
      ml_is_secondary_anomaly: false,
      ml_note: 'Pending sync',
      pendingSync: true,
    };
  });

  const displayedItems: ApiMeasurement[] = trend
    ? [...pendingItemsAsMeasurements, ...trend.items]
    : fallbackItems;

  const chartData = [...displayedItems]
    .slice(0, 30)
    .reverse()
    .map((m) => ({
      date: m.measured_at.slice(0, 10),
      systolic: m.systolic_mmhg ?? undefined,
      diastolic: m.diastolic_mmhg ?? undefined,
      glucose: m.glucose_mg_dl ?? undefined,
    }));

  return (
    <div className="space-y-6">
      <Card className="space-y-4">
        <PageHeader
          title="Health Tracking & Trends"
          subtitle="Track BP, blood sugar, temperature, weight, and SpO2 with cited clinical guidelines (flags always say discuss with a doctor)."
          rightSlot={
            <div className="flex flex-wrap items-center gap-2">
              {pendingQueue.length > 0 && (
                <BigActionButton
                  variant="teal"
                  icon={<RefreshCw className="h-4 w-4" />}
                  label={`Sync ${pendingQueue.length} Pending`}
                  onClick={syncPending}
                />
              )}
              <div className="flex rounded-xl border border-slate-300 overflow-hidden">
                {([7, 30, 90] as const).map((d) => (
                  <button
                    key={d}
                    type="button"
                    onClick={() => setWindowDays(d)}
                    className={`px-3 py-2 text-sm font-bold ${windowDays === d ? 'bg-primary text-white' : 'bg-white text-slate-700'}`}
                  >
                    {d}d
                  </button>
                ))}
              </div>
            </div>
          }
        />

        {!user && (
          <Badge tone="amber">Preview mode: Sign in to save measurements to your encrypted record.</Badge>
        )}

        {patients.length > 0 && (
          <div>
            <label className="block font-bold" htmlFor="tracking-patient-select">Select Patient</label>
            <select
              id="tracking-patient-select"
              value={patientId}
              onChange={(e) => setPatientId(e.target.value)}
              className="mt-1 rounded-xl border border-slate-300 px-4 py-2"
            >
              {patients.map((p) => (
                <option key={p.id} value={p.id}>{p.full_name}</option>
              ))}
            </select>
          </div>
        )}

        <form onSubmit={addReading} className="grid gap-3 sm:grid-cols-4 items-end">
          <div>
            <label className="block font-bold" htmlFor="vital-type">Measurement Type</label>
            <select
              id="vital-type"
              value={mType}
              onChange={(e) => setMType(e.target.value as typeof mType)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"
            >
              <option value="blood_pressure">Blood Pressure</option>
              <option value="blood_sugar">Blood Sugar</option>
              <option value="temperature">Temperature (°C)</option>
              <option value="weight">Weight (kg)</option>
              <option value="spo2">SpO2 (%)</option>
            </select>
          </div>

          {mType === 'blood_pressure' && (
            <>
              <div>
                <label className="block font-bold" htmlFor="bp-sys">Systolic (mmHg)</label>
                <input id="bp-sys" type="number" min={40} max={300} value={sys} onChange={(e) => setSys(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3" />
              </div>
              <div>
                <label className="block font-bold" htmlFor="bp-dia">Diastolic (mmHg)</label>
                <input id="bp-dia" type="number" min={20} max={200} value={dia} onChange={(e) => setDia(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3" />
              </div>
            </>
          )}

          {mType === 'blood_sugar' && (
            <>
              <div>
                <label className="block font-bold" htmlFor="glucose-val">Glucose (mg/dL)</label>
                <input id="glucose-val" type="number" min={15} max={1000} value={glucose} onChange={(e) => setGlucose(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3" />
              </div>
              <div>
                <label className="block font-bold" htmlFor="glucose-ctx">Context</label>
                <select id="glucose-ctx" value={glucoseCtx} onChange={(e) => setGlucoseCtx(e.target.value as typeof glucoseCtx)} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3">
                  <option value="fasting">Fasting</option>
                  <option value="post_meal">Post-Meal</option>
                  <option value="random">Random</option>
                </select>
              </div>
            </>
          )}

          {mType === 'temperature' && (
            <div>
              <label className="block font-bold" htmlFor="temp-c">Temp (°C)</label>
              <input id="temp-c" type="number" step="0.1" min={30} max={45} value={tempC} onChange={(e) => setTempC(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3" />
            </div>
          )}

          {mType === 'weight' && (
            <div>
              <label className="block font-bold" htmlFor="weight-kg">Weight (kg)</label>
              <input id="weight-kg" type="number" step="0.1" min={1} max={350} value={weightKg} onChange={(e) => setWeightKg(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3" />
            </div>
          )}

          {mType === 'spo2' && (
            <div>
              <label className="block font-bold" htmlFor="spo2-pct">SpO2 (%)</label>
              <input id="spo2-pct" type="number" min={50} max={100} value={spo2} onChange={(e) => setSpo2(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3" />
            </div>
          )}

          <BigActionButton type="submit" icon={<PlusCircle className="h-5 w-5" />} label="Save Reading" />
        </form>

        {statusMsg && (
          <p role="status" className="rounded-xl bg-mint p-3 text-sm font-semibold text-primary">
            {statusMsg}
          </p>
        )}
      </Card>

      {trend && (
        <Card className="grid gap-3 sm:grid-cols-4">
          <div className="rounded-xl bg-mint p-3">
            <p className="text-xs font-semibold text-slate-600">{windowDays}-Day Readings</p>
            <p className="text-2xl font-extrabold text-primary">{trend.total_count}</p>
          </div>
          <div className="rounded-xl bg-mint p-3">
            <p className="text-xs font-semibold text-slate-600">Avg BP</p>
            <p className="text-2xl font-extrabold text-primary">
              {trend.avg_systolic ?? '-'} / {trend.avg_diastolic ?? '-'}
            </p>
          </div>
          <div className="rounded-xl bg-mint p-3">
            <p className="text-xs font-semibold text-slate-600">Avg Sugar</p>
            <p className="text-2xl font-extrabold text-primary">{trend.avg_glucose_mg_dl ?? '-'} mg/dL</p>
          </div>
          <div className="rounded-xl bg-amber-50 p-3 border border-amber-200">
            <p className="text-xs font-semibold text-amber-900">Caution / Urgent Flags</p>
            <p className="text-2xl font-extrabold text-amber-900">
              {trend.caution_count} / {trend.urgent_count}
            </p>
          </div>
        </Card>
      )}

      <Card>
        <div className="flex items-center gap-2 mb-3">
          <Activity className="h-6 w-6 text-primary" />
          <h2 className="text-xl font-bold text-primary">{windowDays}-Day Vitals Trend</h2>
        </div>
        {lowDataMode ? (
          <p className="rounded-xl bg-mint p-4 font-semibold text-primary">
            Low-Data Mode is ON: chart skipped to save bandwidth. Latest readings are listed below.
          </p>
        ) : (
          <Suspense fallback={<p>Loading chart...</p>}>
            <LazyVitalsChart data={chartData} />
          </Suspense>
        )}

        <div className="mt-4 space-y-2">
          {displayedItems.map((m) => (
            <div key={m.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
              <div>
                <p className="font-bold">
                  {m.measured_at.slice(0, 10)} —{' '}
                  {m.measurement_type === 'blood_pressure' && `BP ${m.systolic_mmhg}/${m.diastolic_mmhg} mmHg`}
                  {m.measurement_type === 'blood_sugar' && `Sugar ${m.glucose_mg_dl} mg/dL (${m.glucose_context || 'random'})`}
                  {m.measurement_type === 'temperature' && `Temp ${m.temperature_c} °C`}
                  {m.measurement_type === 'weight' && `Weight ${m.weight_kg} kg`}
                  {m.measurement_type === 'spo2' && `SpO2 ${m.spo2_pct}%`}
                </p>
                <p className="text-sm text-slate-700">{m.flag_explanation}</p>
                {m.ml_is_secondary_anomaly && (
                  <p className="mt-1 inline-flex items-center gap-1 text-xs font-semibold text-amber-900">
                    <AlertTriangle className="h-3.5 w-3.5" />
                    Secondary ML statistical outlier signal (score: {m.ml_anomaly_score}); not a diagnosis.
                  </p>
                )}
              </div>
              <div className="flex gap-2">
                {m.pendingSync && <Badge tone="amber">Pending Sync</Badge>}
                <Badge tone={m.rule_flag === 'urgent_review' ? 'red' : m.rule_flag === 'caution' ? 'amber' : 'green'}>
                  {m.rule_flag}
                </Badge>
              </div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
