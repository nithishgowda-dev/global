import React, { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Download, LogOut, ShieldAlert, Trash2, UserCheck } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { SUPPORTED_LANGUAGES } from '../i18n';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import { apiFetch } from '../api/client';
import { MOCK_CONSENTS, MOCK_PATIENT } from '../data/mockData';

interface ConsentItem {
  id: string;
  recipient_name: string | null;
  purpose: string;
  status: string;
  expires_at: string | null;
}

export default function ProfileSettingsPage() {
  const { t, i18n } = useTranslation();
  const { lowDataMode, toggleLowDataMode, sharedDeviceMode, setSharedDeviceMode, clearLocalSession } = useApp();
  const { user, logout } = useAuth();
  const [consents, setConsents] = useState<ConsentItem[]>([]);
  const [recipientEmail, setRecipientEmail] = useState('');
  const [nomineeName, setNomineeName] = useState('');
  const [nomineeContact, setNomineeContact] = useState('');
  const [statusMsg, setStatusMsg] = useState('');

  useEffect(() => {
    if (user?.role === 'patient') {
      apiFetch<ConsentItem[]>('/api/v1/consents')
        .then(setConsents)
        .catch(() => setConsents([]));
    } else {
      setConsents(
        MOCK_CONSENTS.map((c) => ({
          id: c.id,
          recipient_name: c.recipient,
          purpose: c.purpose,
          status: c.status,
          expires_at: c.expiresAt,
        }))
      );
    }
  }, [user]);

  const grantDoctorConsent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !recipientEmail.trim()) return;
    try {
      const created = await apiFetch<ConsentItem>('/api/v1/consents', {
        method: 'POST',
        body: JSON.stringify({
          recipient_email: recipientEmail,
          purpose: 'doctor_share',
          expires_in_days: 90,
          notice_language: i18n.language,
        }),
      });
      setConsents((prev) => [created, ...prev]);
      setRecipientEmail('');
      setStatusMsg('Doctor share consent granted.');
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'Failed to grant consent');
    }
  };

  const revokeConsent = async (id: string) => {
    if (user?.role === 'patient') {
      try {
        await apiFetch(`/api/v1/consents/${id}/revoke`, {
          method: 'POST',
          body: JSON.stringify({ reason: 'Revoked by patient in settings' }),
        });
      } catch (err) {
        setStatusMsg(err instanceof Error ? err.message : 'Revoke failed');
        return;
      }
    }
    setConsents((prev) => prev.map((c) => (c.id === id ? { ...c, status: 'revoked' } : c)));
    setStatusMsg('Consent revoked.');
  };

  const exportJson = async () => {
    let payload: unknown = { patient: MOCK_PATIENT, consents, exportedAt: new Date().toISOString(), note: 'Mock Preview' };
    if (user?.role === 'patient') {
      try {
        payload = await apiFetch('/api/v1/dpdp/export?format=json');
      } catch (err) {
        setStatusMsg(err instanceof Error ? err.message : 'Export failed');
        return;
      }
    }
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'my-gramhealth-data.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const saveNominee = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return;
    try {
      await apiFetch('/api/v1/dpdp/nominee', {
        method: 'PUT',
        body: JSON.stringify({ nominee_name: nomineeName, nominee_contact: nomineeContact }),
      });
      setStatusMsg('DPDP nominee saved (encrypted).');
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'Nominee update failed');
    }
  };

  const eraseAccount = async () => {
    if (!user) {
      setStatusMsg('Sign in as a patient to execute live DPDP account erasure.');
      return;
    }
    try {
      await apiFetch('/api/v1/dpdp/erase', { method: 'POST' });
      await logout();
      clearLocalSession();
      setStatusMsg('Account and PHI erased.');
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'Erasure failed');
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader title="Profile, Language & Device Settings" subtitle="DPDP controls, low-data toggle, and shared-device protection." />
        <div className="space-y-4">
          <div>
            <label className="block font-bold" htmlFor="settings-lang">App Language</label>
            <select
              id="settings-lang"
              value={i18n.language}
              onChange={(e) => i18n.changeLanguage(e.target.value)}
              className="mt-1 w-full max-w-sm rounded-xl border border-slate-300 px-4 py-3"
            >
              {SUPPORTED_LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>{l.nativeLabel} ({l.label})</option>
              ))}
            </select>
          </div>

          <label className="flex items-center justify-between gap-3 rounded-xl bg-mint p-4">
            <span className="font-bold">Low-Data Mode (skip map tiles, charts & TTS)</span>
            <input type="checkbox" checked={lowDataMode} onChange={toggleLowDataMode} className="h-6 w-6" />
          </label>

          <label className="flex items-center justify-between gap-3 rounded-xl bg-amber-50 border border-amber-200 p-4">
            <span className="font-bold">Shared-Device Mode (auto-logout after 5 min idle, no offline PHI)</span>
            <input
              type="checkbox"
              checked={sharedDeviceMode}
              onChange={(e) => setSharedDeviceMode(e.target.checked)}
              className="h-6 w-6"
            />
          </label>

          <BigActionButton
            variant="danger"
            icon={<LogOut className="h-5 w-5" />}
            label="Log Out & Clear Local Data"
            onClick={async () => {
              await logout();
              clearLocalSession();
              setStatusMsg('Logged out and local session state cleared.');
            }}
          />
        </div>
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary mb-3">Consent Management (Revocable)</h2>
        {user?.role === 'patient' && (
          <form onSubmit={grantDoctorConsent} className="mb-4 flex flex-wrap gap-2">
            <input
              type="email"
              value={recipientEmail}
              onChange={(e) => setRecipientEmail(e.target.value)}
              placeholder="Doctor email (e.g. doctor@gramhealth.demo)"
              className="flex-1 min-w-[220px] rounded-xl border border-slate-300 px-3 py-2"
            />
            <BigActionButton type="submit" icon={<UserCheck className="h-5 w-5" />} label="Grant 90-Day Share" />
          </form>
        )}
        <div className="space-y-3">
          {consents.map((c) => (
            <div key={c.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
              <div>
                <p className="font-bold">{c.recipient_name || c.purpose}</p>
                <p className="text-sm text-slate-700">{c.purpose} · Expires {c.expires_at ? c.expires_at.slice(0, 10) : 'N/A'}</p>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone={c.status === 'granted' ? 'green' : 'red'}>{c.status}</Badge>
                {c.status === 'granted' && (
                  <BigActionButton variant="secondary" label="Revoke" onClick={() => revokeConsent(c.id)} />
                )}
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary mb-3">DPDP Data Principal Rights</h2>
        {user?.role === 'patient' && (
          <form onSubmit={saveNominee} className="mb-4 grid gap-3 sm:grid-cols-3 items-end">
            <input
              required
              value={nomineeName}
              onChange={(e) => setNomineeName(e.target.value)}
              placeholder="Nominee Full Name"
              className="rounded-xl border border-slate-300 px-3 py-2"
            />
            <input
              required
              value={nomineeContact}
              onChange={(e) => setNomineeContact(e.target.value)}
              placeholder="Nominee Phone / Email"
              className="rounded-xl border border-slate-300 px-3 py-2"
            />
            <BigActionButton type="submit" variant="secondary" label="Save DPDP Nominee" />
          </form>
        )}
        <div className="flex flex-wrap gap-3">
          <BigActionButton icon={<Download className="h-5 w-5" />} label={t('common.exportJson')} onClick={exportJson} />
          <BigActionButton
            variant="danger"
            icon={<Trash2 className="h-5 w-5" />}
            label="Request Account & Data Erasure"
            onClick={eraseAccount}
          />
        </div>
        {statusMsg && (
          <p role="status" className="mt-3 inline-flex items-center gap-2 rounded-xl bg-emerald-100 p-3 font-semibold text-primary">
            <ShieldAlert className="h-5 w-5" /> {statusMsg}
          </p>
        )}
      </Card>
    </div>
  );
}
