import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Badge, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_CAMPS } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';

interface ScopedPatient {
  id: string;
  full_name: string;
  district: string;
  age_years: number | null;
}

export default function HealthWorkerDashboard() {
  const { user } = useAuth();
  const [assigned, setAssigned] = useState<ScopedPatient[]>([]);

  useEffect(() => {
    if (user?.role === 'health_worker') {
      apiFetch<ScopedPatient[]>('/api/v1/patients')
        .then(setAssigned)
        .catch(() => setAssigned([]));
    }
  }, [user]);

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title="ASHA / ANM Field Desk"
          subtitle="Manage assigned village households, offline vital entry, and community health camps."
          rightSlot={<Badge tone="teal">{user ? `Signed in: ${user.full_name}` : 'Preview Mode'}</Badge>}
        />
        <div className="grid gap-3 sm:grid-cols-3">
          <Link to="/register" className="rounded-2xl bg-primary p-4 font-bold text-white text-center">
            Register Patient (with Consent)
          </Link>
          <Link to="/tracking" className="rounded-2xl bg-mint p-4 font-bold text-primary text-center">
            Record Field Vitals
          </Link>
          <Link to="/camps" className="rounded-2xl bg-mint p-4 font-bold text-primary text-center">
            Manage Health Camps
          </Link>
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="text-xl font-bold text-primary">Assigned Patients (Scoped API)</h2>
          {assigned.length === 0 ? (
            <p className="mt-2 text-slate-700">
              {user?.role === 'health_worker'
                ? 'No patients currently assigned to you.'
                : 'Sign in as an ASHA/ANM health worker to see assigned households.'}
            </p>
          ) : (
            <div className="mt-3 space-y-2">
              {assigned.map((p) => (
                <div key={p.id} className="rounded-xl border border-slate-200 p-3">
                  <p className="font-bold">{p.full_name}</p>
                  <p className="text-sm text-slate-700">{p.district} · Age {p.age_years ?? 'N/A'}</p>
                </div>
              ))}
            </div>
          )}
        </Card>
        <Card>
          <h2 className="text-xl font-bold text-primary">Upcoming Village Camps</h2>
          <ul className="mt-3 space-y-2">
            {MOCK_CAMPS.map((c) => (
              <li key={c.id} className="rounded-xl bg-mint/60 p-3">
                <p className="font-bold">{c.title}</p>
                <p className="text-sm text-slate-700">{c.location} · {c.date}</p>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  );
}
