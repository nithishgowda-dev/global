import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_APPOINTMENTS } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';

interface ScopedPatient {
  id: string;
  full_name: string;
  district: string;
  state: string;
  age_years: number | null;
}

interface DoctorAppointment {
  id: string;
  patient_id: string;
  patient_name: string;
  preferred_slot_start: string;
  confirmed_slot_start: string | null;
  mode: string;
  reason: string;
  status: string;
}

export default function DoctorDashboard() {
  const { user } = useAuth();
  const [appointments, setAppointments] = useState<DoctorAppointment[]>(() =>
    MOCK_APPOINTMENTS.map((a) => ({
      id: a.id,
      patient_id: 'demo',
      patient_name: a.patientName,
      preferred_slot_start: a.date,
      confirmed_slot_start: null,
      mode: a.mode,
      reason: a.reason,
      status: a.status,
    }))
  );
  const [scopedPatients, setScopedPatients] = useState<ScopedPatient[]>([]);
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  const loadDoctorData = () => {
    if (user?.role !== 'doctor') return;
    apiFetch<ScopedPatient[]>('/api/v1/patients')
      .then(setScopedPatients)
      .catch(() => setScopedPatients([]));
    apiFetch<DoctorAppointment[]>('/api/v1/appointments')
      .then(setAppointments)
      .catch(() => {});
  };

  useEffect(() => {
    loadDoctorData();
  }, [user]);

  const respond = async (id: string, action: 'accept' | 'reschedule' | 'decline') => {
    if (user?.role === 'doctor') {
      try {
        const body: Record<string, unknown> = {
          action,
          doctor_note:
            action === 'accept'
              ? 'Confirmed by doctor'
              : action === 'reschedule'
                ? 'Moved by +1 day for slot availability'
                : 'Slot unavailable, please pick another slot',
        };
        if (action === 'reschedule') {
          body.confirmed_slot_start = new Date(Date.now() + 86400_000).toISOString();
        }
        await apiFetch(`/api/v1/appointments/${id}/respond`, {
          method: 'PATCH',
          body: JSON.stringify(body),
        });
        setActionMsg(`Appointment updated: ${action}. Patient reminder & notification sent.`);
        loadDoctorData();
        return;
      } catch (err) {
        setActionMsg(err instanceof Error ? err.message : 'Update failed.');
        return;
      }
    }
    const statusMap = { accept: 'accepted', reschedule: 'rescheduled', decline: 'declined' };
    setAppointments((prev) => prev.map((a) => (a.id === id ? { ...a, status: statusMap[action] } : a)));
  };

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title="Doctor Workspace"
          subtitle="Only consented or assigned patients are accessible (server-enforced via RBAC)."
          rightSlot={<Badge tone="green">{user ? `Signed in: ${user.full_name}` : 'Preview Mode'}</Badge>}
        />
        <div className="grid gap-4 sm:grid-cols-3">
          <div className="rounded-xl bg-mint p-4">
            <p className="text-sm text-slate-700">Consented Patients (API)</p>
            <p className="text-3xl font-bold text-primary">{scopedPatients.length}</p>
          </div>
          <div className="rounded-xl bg-mint p-4">
            <p className="text-sm text-slate-700">Pending Requests</p>
            <p className="text-3xl font-bold text-primary">
              {appointments.filter((a) => a.status === 'requested').length}
            </p>
          </div>
          <div className="rounded-xl bg-amber-50 p-4 border border-amber-200">
            <p className="text-sm text-slate-700">Confirmed / Rescheduled</p>
            <p className="text-3xl font-bold text-amber-900">
              {appointments.filter((a) => ['accepted', 'rescheduled'].includes(a.status)).length}
            </p>
          </div>
        </div>
        {actionMsg && (
          <p role="status" className="mt-3 rounded-xl bg-mint p-3 text-sm font-semibold text-primary">
            {actionMsg}
          </p>
        )}
      </Card>

      {user?.role === 'doctor' && (
        <Card>
          <h2 className="text-xl font-bold text-primary mb-3">Consented Patients (Live API)</h2>
          {scopedPatients.length === 0 ? (
            <p className="text-slate-700">No patients have active consent granted to your account yet.</p>
          ) : (
            <div className="space-y-2">
              {scopedPatients.map((p) => (
                <div key={p.id} className="rounded-xl border border-slate-200 p-3">
                  <p className="font-bold">{p.full_name}</p>
                  <p className="text-sm text-slate-700">{p.district}, {p.state}</p>
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      <Card>
        <h2 className="text-xl font-bold text-primary mb-3">Appointment Requests Queue</h2>
        <div className="space-y-3">
          {appointments.map((apt) => (
            <div
              key={apt.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 p-4"
            >
              <div>
                <p className="font-bold">{apt.patient_name}</p>
                <p className="text-sm text-slate-700">
                  {(apt.confirmed_slot_start || apt.preferred_slot_start).slice(0, 16).replace('T', ' ')} · {apt.mode} · {apt.reason}
                </p>
                <Badge tone={apt.status === 'accepted' ? 'green' : apt.status === 'declined' ? 'red' : 'amber'}>
                  {apt.status}
                </Badge>
              </div>
              <div className="flex flex-wrap gap-2">
                <BigActionButton label="Accept" onClick={() => respond(apt.id, 'accept')} />
                <BigActionButton label="Reschedule" variant="teal" onClick={() => respond(apt.id, 'reschedule')} />
                <BigActionButton label="Decline" variant="secondary" onClick={() => respond(apt.id, 'decline')} />
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card>
        <div className="flex flex-wrap gap-3">
          <Link to="/records" className="rounded-xl bg-primary px-4 py-3 font-bold text-white">
            View Records & Prescriptions
          </Link>
          <Link to="/analytics" className="rounded-xl bg-mint px-4 py-3 font-bold text-primary">
            View k-Anonymized Trends
          </Link>
        </div>
      </Card>
    </div>
  );
}
