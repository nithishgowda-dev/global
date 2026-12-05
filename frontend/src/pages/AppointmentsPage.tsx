import React, { useEffect, useState } from 'react';
import { CalendarPlus, RefreshCw } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_APPOINTMENTS } from '../data/mockData';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import { apiFetch } from '../api/client';
import {
  enqueueOfflineItem,
  listOfflineItems,
  removeOfflineItems,
  type QueuedSyncItem,
} from '../utils/offlineQueue';

interface DoctorOption {
  doctor_profile_id: string;
  full_name: string;
  specialization: string;
}

interface AppointmentItem {
  id: string;
  patient_name: string;
  doctor_name: string | null;
  preferred_slot_start: string;
  confirmed_slot_start: string | null;
  mode: string;
  reason: string;
  status: string;
  doctor_note?: string | null;
  pendingSync?: boolean;
}

export default function AppointmentsPage() {
  const { isOffline, sharedDeviceMode } = useApp();
  const { user } = useAuth();
  const [doctors, setDoctors] = useState<DoctorOption[]>([]);
  const [selectedDoctorId, setSelectedDoctorId] = useState<string>('');
  const [items, setItems] = useState<AppointmentItem[]>(() =>
    MOCK_APPOINTMENTS.map((a) => ({
      id: a.id,
      patient_name: a.patientName,
      doctor_name: a.doctorName,
      preferred_slot_start: a.date,
      confirmed_slot_start: null,
      mode: a.mode,
      reason: a.reason,
      status: a.status,
    }))
  );
  const [pendingQueue, setPendingQueue] = useState<QueuedSyncItem[]>([]);
  const [reason, setReason] = useState('');
  const [mode, setMode] = useState<'teleconsult' | 'in_person'>('teleconsult');
  const [slot, setSlot] = useState('2026-12-10T10:00');
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const loadAppointments = async () => {
    if (!user || isOffline) return;
    try {
      const list = await apiFetch<AppointmentItem[]>('/api/v1/appointments');
      setItems(list);
    } catch {
      // keep preview fallback
    }
  };

  useEffect(() => {
    if (!sharedDeviceMode) {
      listOfflineItems('appointment').then(setPendingQueue).catch(() => {});
    }
    if (!isOffline) {
      apiFetch<DoctorOption[]>('/api/v1/appointments/doctors')
        .then((docs) => {
          setDoctors(docs);
          if (docs.length > 0) setSelectedDoctorId(docs[0].doctor_profile_id);
        })
        .catch(() => {});
      loadAppointments();
    }
  }, [user, isOffline, sharedDeviceMode]);

  const syncPending = async () => {
    if (!user || isOffline || !pendingQueue.length || sharedDeviceMode) return;
    try {
      const res = await apiFetch<{ synced_count: number }>('/api/v1/appointments/sync', {
        method: 'POST',
        body: JSON.stringify({ items: pendingQueue.map((q) => q.payload) }),
      });
      await removeOfflineItems(pendingQueue.map((q) => q.id));
      setPendingQueue([]);
      setStatusMsg(`Synced ${res.synced_count} queued appointment request(s).`);
      await loadAppointments();
    } catch {
      setStatusMsg('Could not sync queued appointments yet.');
    }
  };

  const requestApt = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!reason.trim()) return;

    const idempotencyKey =
      typeof crypto !== 'undefined' && 'randomUUID' in crypto
        ? crypto.randomUUID()
        : `apt-${Date.now()}`;
    const slotIso = slot.length === 16 ? `${slot}:00Z` : slot;

    const payload = {
      patient_id: user?.patient_profile_id || null,
      doctor_id: selectedDoctorId || null,
      client_idempotency_key: idempotencyKey,
      preferred_slot_start: slotIso,
      mode,
      reason: reason.trim(),
    };

    if (user && !isOffline && ['patient', 'caregiver', 'health_worker'].includes(user.role)) {
      try {
        await apiFetch('/api/v1/appointments', {
          method: 'POST',
          body: JSON.stringify(payload),
        });
        setReason('');
        setStatusMsg('Appointment request submitted.');
        await loadAppointments();
        return;
      } catch {
        // Fall back to offline queue
      }
    }

    if (!sharedDeviceMode) {
      await enqueueOfflineItem({
        id: idempotencyKey,
        kind: 'appointment',
        patientId: user?.patient_profile_id || 'local',
        payload,
        createdAt: new Date().toISOString(),
      });
      setPendingQueue(await listOfflineItems('appointment'));
    }

    setItems((prev) => [
      {
        id: idempotencyKey,
        patient_name: user?.full_name || 'Lakshmi Devi',
        doctor_name: doctors.find((d) => d.doctor_profile_id === selectedDoctorId)?.full_name || 'PHC Duty Doctor',
        preferred_slot_start: slot,
        confirmed_slot_start: null,
        mode,
        reason: reason.trim(),
        status: 'pending_sync',
        pendingSync: true,
      },
      ...prev,
    ]);
    setReason('');
    setStatusMsg('Queued offline (Pending Sync).');
  };

  return (
    <div className="space-y-6">
      <Card className="space-y-4">
        <PageHeader
          title="Doctor Appointments & Teleconsult"
          subtitle="Request an in-person PHC visit or teleconsultation. Works offline via queued sync."
          rightSlot={
            pendingQueue.length > 0 ? (
              <BigActionButton
                variant="teal"
                icon={<RefreshCw className="h-4 w-4" />}
                label={`Sync ${pendingQueue.length} Pending`}
                onClick={syncPending}
              />
            ) : undefined
          }
        />

        <form onSubmit={requestApt} className="space-y-3">
          <div className="grid gap-3 sm:grid-cols-3">
            <div>
              <label className="block font-bold" htmlFor="apt-doctor">Preferred Doctor</label>
              <select
                id="apt-doctor"
                value={selectedDoctorId}
                onChange={(e) => setSelectedDoctorId(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"
              >
                <option value="">Any Verified PHC Doctor</option>
                {doctors.map((d) => (
                  <option key={d.doctor_profile_id} value={d.doctor_profile_id}>
                    {d.full_name} ({d.specialization})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block font-bold" htmlFor="apt-slot">Preferred Date & Time</label>
              <input
                id="apt-slot"
                type="datetime-local"
                value={slot.slice(0, 16)}
                onChange={(e) => setSlot(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"
              />
            </div>
            <div>
              <label className="block font-bold" htmlFor="apt-mode">Consultation Mode</label>
              <select
                id="apt-mode"
                value={mode}
                onChange={(e) => setMode(e.target.value as 'teleconsult' | 'in_person')}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3"
              >
                <option value="teleconsult">Teleconsultation (Phone / Video)</option>
                <option value="in_person">In-Person at PHC / CHC</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block font-bold" htmlFor="apt-reason">Reason for Visit</label>
            <input
              id="apt-reason"
              required
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="e.g. Review blood pressure readings"
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <BigActionButton type="submit" icon={<CalendarPlus className="h-5 w-5" />} label="Request Appointment" />
        </form>

        {statusMsg && (
          <p role="status" className="rounded-xl bg-mint p-3 text-sm font-semibold text-primary">
            {statusMsg}
          </p>
        )}
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary mb-3">Your Appointments</h2>
        <div className="space-y-3">
          {items.map((a) => (
            <div key={a.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
              <div>
                <p className="font-bold">
                  {a.doctor_name || 'Assigned Doctor'} · {(a.confirmed_slot_start || a.preferred_slot_start).slice(0, 16).replace('T', ' ')}
                </p>
                <p className="text-sm text-slate-700">{a.mode} — {a.reason}</p>
                {a.doctor_note && <p className="text-xs text-primary mt-1">Doctor note: {a.doctor_note}</p>}
              </div>
              <Badge tone={a.status === 'accepted' ? 'green' : a.status === 'declined' ? 'red' : 'amber'}>
                {a.status}
              </Badge>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
