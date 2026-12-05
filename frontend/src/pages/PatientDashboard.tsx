import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  MessageSquareHeart,
  Mic,
  FileText,
  Activity,
  Hospital,
  Calendar,
  Landmark,
  Tent,
  PhoneCall,
  Bell,
} from 'lucide-react';
import { Badge, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_APPOINTMENTS, MOCK_MEASUREMENTS, MOCK_PATIENT } from '../data/mockData';
import { useAuth } from '../context/AuthContext';
import { apiFetch } from '../api/client';

interface NotificationItem {
  id: string;
  title: string;
  body: string;
  is_read: boolean;
}

interface ReminderItem {
  id: string;
  reminder_type: string;
  title: string;
  scheduled_at: string;
}

export default function PatientDashboard() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [reminders, setReminders] = useState<ReminderItem[]>([]);

  useEffect(() => {
    if (!user) return;
    apiFetch<NotificationItem[]>('/api/v1/notifications')
      .then(setNotifications)
      .catch(() => {});
    apiFetch<ReminderItem[]>('/api/v1/reminders')
      .then(setReminders)
      .catch(() => {});
  }, [user]);

  const markRead = async (id: string) => {
    try {
      await apiFetch(`/api/v1/notifications/${id}/read`, { method: 'PATCH' });
      setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    } catch {
      // ignore if offline
    }
  };

  const actions = [
    { to: '/chat', label: t('nav.chat'), icon: <MessageSquareHeart className="h-7 w-7" />, tone: 'bg-primary text-white' },
    { to: '/voice', label: t('nav.voice'), icon: <Mic className="h-7 w-7" />, tone: 'bg-teal-dark text-white' },
    { to: '/reports', label: t('nav.reports'), icon: <FileText className="h-7 w-7" />, tone: 'bg-white text-primary border-2 border-primary' },
    { to: '/tracking', label: t('nav.tracking'), icon: <Activity className="h-7 w-7" />, tone: 'bg-white text-primary border-2 border-primary' },
    { to: '/facilities', label: t('nav.facilities'), icon: <Hospital className="h-7 w-7" />, tone: 'bg-white text-primary border-2 border-primary' },
    { to: '/appointments', label: t('nav.appointments'), icon: <Calendar className="h-7 w-7" />, tone: 'bg-white text-primary border-2 border-primary' },
    { to: '/schemes', label: t('nav.schemes'), icon: <Landmark className="h-7 w-7" />, tone: 'bg-white text-primary border-2 border-primary' },
    { to: '/camps', label: t('nav.camps'), icon: <Tent className="h-7 w-7" />, tone: 'bg-white text-primary border-2 border-primary' },
  ];

  const latestBp = MOCK_MEASUREMENTS.find((m) => m.id === 'm4');
  const displayName = user?.full_name || MOCK_PATIENT.name;

  return (
    <div className="space-y-6">
      <Card>
        <PageHeader
          title={`Namaste, ${displayName}`}
          subtitle={`${MOCK_PATIENT.district}, ${MOCK_PATIENT.state} · ASHA: ${MOCK_PATIENT.assignedAsha}`}
          audioText={`Namaste ${displayName}. Tap any big button below for help.`}
          rightSlot={<Badge tone={user ? 'green' : 'teal'}>{user ? 'Verified Account' : 'Synthetic Mock Profile'}</Badge>}
        />
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {actions.map((a) => (
            <Link
              key={a.to}
              to={a.to}
              className={`flex min-h-[96px] flex-col items-center justify-center gap-2 rounded-2xl p-4 text-center font-bold shadow-sm transition hover:opacity-95 ${a.tone}`}
            >
              {a.icon}
              <span>{a.label}</span>
            </Link>
          ))}
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="text-xl font-bold text-primary">Latest Reading & Medication Reminders</h2>
          <p className="mt-2">
            Blood Pressure (2026-12-04): <strong>{latestBp?.systolic}/{latestBp?.diastolic} mmHg</strong>
          </p>
          <p className="mt-1 text-sm text-slate-700">{t('common.noDiagnosis')}</p>
          <div className="mt-3">
            <Badge tone="amber">Caution — Discuss with Doctor</Badge>
          </div>
          {reminders.length > 0 && (
            <ul className="mt-3 space-y-1 text-sm">
              {reminders.slice(0, 3).map((r) => (
                <li key={r.id} className="rounded-lg bg-mint px-3 py-2 font-semibold text-primary">
                  [{r.reminder_type}] {r.title}
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-xl font-bold text-primary">Notifications & Appointments</h2>
            <Bell className="h-5 w-5 text-primary" />
          </div>
          {notifications.length > 0 ? (
            <ul className="space-y-2 mb-3">
              {notifications.slice(0, 3).map((n) => (
                <li key={n.id} className="flex items-center justify-between gap-2 rounded-xl border border-slate-200 p-2 text-sm">
                  <div>
                    <p className="font-bold">{n.title}</p>
                    <p className="text-slate-700">{n.body}</p>
                  </div>
                  {!n.is_read && (
                    <button
                      type="button"
                      onClick={() => markRead(n.id)}
                      className="rounded-lg bg-primary px-2 py-1 text-xs font-bold text-white"
                    >
                      Mark Read
                    </button>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <>
              <p className="mt-2 font-semibold">{MOCK_APPOINTMENTS[0].doctorName}</p>
              <p className="text-sm text-slate-700">
                {MOCK_APPOINTMENTS[0].date} · {MOCK_APPOINTMENTS[0].mode}
              </p>
            </>
          )}
          <Link
            to="/emergency"
            className="mt-4 inline-flex items-center gap-2 rounded-xl bg-red-700 px-4 py-3 font-bold text-white"
          >
            <PhoneCall className="h-5 w-5" />
            <span>{t('landing.emergencyNow')}</span>
          </Link>
        </Card>
      </div>
    </div>
  );
}
