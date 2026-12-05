import React, { useEffect, useState } from 'react';
import { CalendarPlus, Check } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_CAMPS } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';

interface CampItem {
  id: string;
  title: string;
  description: string;
  district: string;
  state: string;
  location_name: string;
  starts_at: string;
  ends_at: string;
  services_offered: string[];
  max_capacity: number | null;
  status: string;
  registered_count: number;
}

export default function HealthCampsPage() {
  const { user } = useAuth();
  const { isOffline } = useApp();
  const [camps, setCamps] = useState<CampItem[]>(() =>
    MOCK_CAMPS.map((c) => ({
      id: c.id,
      title: c.title,
      description: 'Community screening & wellness camp.',
      district: c.district,
      state: 'Karnataka',
      location_name: c.location,
      starts_at: c.date,
      ends_at: c.date,
      services_offered: c.services,
      max_capacity: 100,
      status: 'published',
      registered_count: 0,
    }))
  );
  const [registeredIds, setRegisteredIds] = useState<string[]>([]);
  const [attendeeName, setAttendeeName] = useState(user?.full_name || '');
  const [newTitle, setNewTitle] = useState('');
  const [newLocation, setNewLocation] = useState('');
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const loadCamps = () => {
    if (isOffline) return;
    const includeDrafts = user?.role === 'health_worker' || user?.role === 'admin';
    apiFetch<CampItem[]>(`/api/v1/camps?include_drafts=${includeDrafts}`)
      .then((res) => {
        if (res.length) setCamps(res);
      })
      .catch(() => {});
  };

  useEffect(() => {
    loadCamps();
  }, [user, isOffline]);

  const registerCamp = async (campId: string) => {
    if (registeredIds.includes(campId)) return;
    const name = (attendeeName || user?.full_name || 'Community Member').trim();

    if (user && !isOffline && ['patient', 'caregiver', 'health_worker'].includes(user.role)) {
      try {
        await apiFetch(`/api/v1/camps/${campId}/register`, {
          method: 'POST',
          body: JSON.stringify({
            patient_id: user.patient_profile_id || null,
            attendee_name: name,
            client_idempotency_key: `camp-${campId}-${user.id}`,
          }),
        });
        setRegisteredIds((prev) => [...prev, campId]);
        setStatusMsg('Registered successfully for camp.');
        loadCamps();
        return;
      } catch {
        // Fall through to local status feedback
      }
    }
    setRegisteredIds((prev) => [...prev, campId]);
    setStatusMsg('Camp registration recorded locally (sign in online to sync to registry).');
  };

  const createAndPublishCamp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim() || !newLocation.trim()) return;
    const start = new Date(Date.now() + 3 * 86400_000).toISOString();
    const end = new Date(Date.now() + 3 * 86400_000 + 5 * 3600_000).toISOString();
    try {
      const created = await apiFetch<CampItem>('/api/v1/camps', {
        method: 'POST',
        body: JSON.stringify({
          title: newTitle.trim(),
          description: 'Scheduled rural outreach health camp.',
          district: 'Mandya',
          state: 'Karnataka',
          location_name: newLocation.trim(),
          starts_at: start,
          ends_at: end,
          services_offered: ['BP Check', 'Blood Sugar'],
          max_capacity: 120,
        }),
      });
      await apiFetch(`/api/v1/camps/${created.id}/publish`, { method: 'PATCH' });
      setNewTitle('');
      setNewLocation('');
      setStatusMsg(`Created and published camp "${created.title}".`);
      loadCamps();
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'Failed to create camp.');
    }
  };

  return (
    <div className="space-y-4">
      <Card className="space-y-3">
        <PageHeader
          title="Village Health Camps"
          subtitle="Register yourself or community members for upcoming ASHA/PHC outreach camps."
        />
        <div className="max-w-sm">
          <label className="block font-bold" htmlFor="camp-attendee-name">Attendee Name</label>
          <input
            id="camp-attendee-name"
            value={attendeeName}
            onChange={(e) => setAttendeeName(e.target.value)}
            placeholder="Enter attendee full name"
            className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-2"
          />
        </div>
        {statusMsg && (
          <p role="status" className="rounded-xl bg-mint p-3 text-sm font-semibold text-primary">
            {statusMsg}
          </p>
        )}
      </Card>

      {(user?.role === 'health_worker' || user?.role === 'admin') && (
        <Card>
          <h2 className="text-lg font-bold text-primary mb-2">Create & Publish Outreach Camp</h2>
          <form onSubmit={createAndPublishCamp} className="grid gap-3 sm:grid-cols-3 items-end">
            <input
              aria-label="Camp title"
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              placeholder="Camp title"
              className="rounded-xl border border-slate-300 px-4 py-3"
            />
            <input
              aria-label="Camp location"
              value={newLocation}
              onChange={(e) => setNewLocation(e.target.value)}
              placeholder="Location (e.g. PHC Courtyard)"
              className="rounded-xl border border-slate-300 px-4 py-3"
            />
            <BigActionButton type="submit" icon={<CalendarPlus className="h-5 w-5" />} label="Create & Publish" />
          </form>
        </Card>
      )}

      {camps.map((camp) => {
        const isReg = registeredIds.includes(camp.id);
        return (
          <Card key={camp.id}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="text-xl font-bold text-primary">{camp.title}</h2>
                <p className="text-sm text-slate-700">
                  {camp.location_name} · {camp.district}, {camp.state} · {camp.starts_at.slice(0, 10)}
                </p>
                <p className="mt-1 text-sm text-slate-600">{camp.description}</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  {camp.services_offered.map((srv) => (
                    <Badge key={srv} tone="teal">{srv}</Badge>
                  ))}
                  <Badge tone="slate">Registered: {camp.registered_count}</Badge>
                </div>
              </div>
              <BigActionButton
                icon={isReg ? <Check className="h-5 w-5" /> : undefined}
                label={isReg ? 'Registered' : 'Register for Camp'}
                variant={isReg ? 'secondary' : 'primary'}
                onClick={() => registerCamp(camp.id)}
              />
            </div>
          </Card>
        );
      })}
    </div>
  );
}
