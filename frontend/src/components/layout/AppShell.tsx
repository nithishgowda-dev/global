import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Home,
  MessageSquareHeart,
  FileText,
  Hospital,
  Menu,
  X,
  PhoneCall,
  Mic,
  Activity,
  Calendar,
  Tent,
  Landmark,
  BookOpen,
  BarChart3,
  Settings,
  ShieldCheck,
  WifiOff,
  Gauge,
  LogIn,
  UserPlus,
  Stethoscope,
  Users,
  Shield,
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../../i18n';
import { useApp } from '../../context/AppContext';
import { DemoBanner } from '../ui/DesignSystem';
import type { UserRole } from '../../data/mockData';

export function AppShell({ children }: { children: React.ReactNode }) {
  const { t, i18n } = useTranslation();
  const location = useLocation();
  const { lowDataMode, toggleLowDataMode, isOffline, role, setRole, voiceSupportNote } = useApp();
  const [drawerOpen, setDrawerOpen] = useState(false);

  const allRoutes = [
    { to: '/', label: t('nav.home'), icon: <Home className="h-5 w-5" /> },
    { to: '/dashboard/patient', label: t('nav.patientDash'), icon: <Home className="h-5 w-5" /> },
    { to: '/dashboard/doctor', label: t('nav.doctorDash'), icon: <Stethoscope className="h-5 w-5" /> },
    { to: '/dashboard/worker', label: t('nav.workerDash'), icon: <Users className="h-5 w-5" /> },
    { to: '/dashboard/admin', label: t('nav.adminDash'), icon: <Shield className="h-5 w-5" /> },
    { to: '/chat', label: t('nav.chat'), icon: <MessageSquareHeart className="h-5 w-5" /> },
    { to: '/voice', label: t('nav.voice'), icon: <Mic className="h-5 w-5" /> },
    { to: '/reports', label: t('nav.reports'), icon: <FileText className="h-5 w-5" /> },
    { to: '/records', label: t('nav.records'), icon: <FileText className="h-5 w-5" /> },
    { to: '/tracking', label: t('nav.tracking'), icon: <Activity className="h-5 w-5" /> },
    { to: '/facilities', label: t('nav.facilities'), icon: <Hospital className="h-5 w-5" /> },
    { to: '/emergency', label: t('nav.emergency'), icon: <PhoneCall className="h-5 w-5" /> },
    { to: '/appointments', label: t('nav.appointments'), icon: <Calendar className="h-5 w-5" /> },
    { to: '/camps', label: t('nav.camps'), icon: <Tent className="h-5 w-5" /> },
    { to: '/schemes', label: t('nav.schemes'), icon: <Landmark className="h-5 w-5" /> },
    { to: '/library', label: t('nav.library'), icon: <BookOpen className="h-5 w-5" /> },
    { to: '/analytics', label: t('nav.analytics'), icon: <BarChart3 className="h-5 w-5" /> },
    { to: '/settings', label: t('nav.settings'), icon: <Settings className="h-5 w-5" /> },
    { to: '/privacy', label: t('nav.privacy'), icon: <ShieldCheck className="h-5 w-5" /> },
    { to: '/login', label: t('nav.login'), icon: <LogIn className="h-5 w-5" /> },
    { to: '/register', label: t('nav.register'), icon: <UserPlus className="h-5 w-5" /> },
  ];

  const bottomNav = [
    { to: '/dashboard/patient', label: t('nav.home'), icon: <Home className="h-6 w-6" /> },
    { to: '/chat', label: t('nav.chat'), icon: <MessageSquareHeart className="h-6 w-6" /> },
    { to: '/records', label: t('nav.records'), icon: <FileText className="h-6 w-6" /> },
    { to: '/facilities', label: t('nav.facilities'), icon: <Hospital className="h-6 w-6" /> },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-mint text-slate-900 pb-24 md:pb-6">
      <DemoBanner />

      {isOffline && (
        <div
          role="alert"
          className="flex items-center gap-2 bg-slate-900 px-4 py-2 text-sm font-semibold text-white"
        >
          <WifiOff className="h-4 w-4 shrink-0" aria-hidden="true" />
          <span>{t('app.offlineBanner')}</span>
        </div>
      )}

      {voiceSupportNote && (
        <div className="bg-teal-50 border-b border-teal-200 px-4 py-2 text-sm text-slate-800">
          {voiceSupportNote}
        </div>
      )}

      <header className="sticky top-0 z-30 border-b border-emerald-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setDrawerOpen((o) => !o)}
              aria-label={t('app.menu')}
              className="inline-flex min-h-[48px] min-w-[48px] items-center justify-center rounded-xl border border-emerald-200 bg-mint text-primary hover:bg-emerald-100"
            >
              {drawerOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
            <Link to="/" className="flex items-center gap-2 text-lg font-bold text-primary">
              <span>{t('app.name')}</span>
            </Link>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <label className="sr-only" htmlFor="lang-select">Language</label>
            <select
              id="lang-select"
              value={i18n.language}
              onChange={(e) => i18n.changeLanguage(e.target.value)}
              className="min-h-[48px] rounded-xl border border-emerald-300 bg-white px-3 text-sm font-semibold text-primary"
            >
              {SUPPORTED_LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.nativeLabel}
                </option>
              ))}
            </select>

            <label className="sr-only" htmlFor="role-preview-select">{t('app.rolePreview')}</label>
            <select
              id="role-preview-select"
              value={role}
              onChange={(e) => setRole(e.target.value as UserRole)}
              className="min-h-[48px] rounded-xl border border-slate-300 bg-slate-50 px-2 text-sm font-semibold text-slate-800"
              title="Phase 1 UI Role Preview"
            >
              <option value="patient">Patient View</option>
              <option value="caregiver">Caregiver View</option>
              <option value="health_worker">ASHA/ANM View</option>
              <option value="doctor">Doctor View</option>
              <option value="admin">Admin View</option>
            </select>

            <button
              type="button"
              onClick={toggleLowDataMode}
              className={`inline-flex min-h-[48px] items-center gap-1 rounded-xl border px-3 text-sm font-semibold ${
                lowDataMode
                  ? 'border-primary bg-primary text-white'
                  : 'border-emerald-300 bg-mint text-primary'
              }`}
            >
              <Gauge className="h-4 w-4" aria-hidden="true" />
              <span className="hidden sm:inline">
                {lowDataMode ? t('app.lowDataOn') : t('app.lowDataOff')}
              </span>
            </button>

            <Link
              to="/emergency"
              className="inline-flex min-h-[48px] items-center gap-2 rounded-xl bg-red-700 px-4 font-bold text-white shadow hover:bg-red-800"
            >
              <PhoneCall className="h-5 w-5" aria-hidden="true" />
              <span>{t('app.sos')}</span>
            </Link>
          </div>
        </div>
      </header>

      {drawerOpen && (
        <nav
          aria-label="All pages"
          className="border-b border-emerald-200 bg-white px-4 py-4 shadow-md"
        >
          <div className="mx-auto grid max-w-6xl grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-4">
            {allRoutes.map((item) => {
              const active = location.pathname === item.to;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setDrawerOpen(false)}
                  className={`flex min-h-[48px] items-center gap-2 rounded-xl px-3 py-2 text-sm font-semibold ${
                    active
                      ? 'bg-primary text-white'
                      : 'bg-mint/60 text-slate-900 hover:bg-emerald-100'
                  }`}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>
        </nav>
      )}

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6">{children}</main>

      <footer className="border-t border-emerald-200 bg-white px-4 py-4 text-center text-sm text-slate-700">
        <p>{t('app.privacyNote')}</p>
        <p className="mt-1">
          <Link to="/privacy" className="font-semibold text-primary underline">
            {t('nav.privacy')}
          </Link>{' '}
          ·{' '}
          <Link to="/emergency" className="font-semibold text-red-700 underline">
            {t('nav.emergency')} (112 / 108)
          </Link>
        </p>
      </footer>

      {/* Simple 4-item bottom navigation for patients on mobile */}
      <nav
        aria-label="Primary mobile navigation"
        className="fixed bottom-0 left-0 right-0 z-30 grid grid-cols-4 border-t border-emerald-200 bg-white shadow-lg md:hidden"
      >
        {bottomNav.map((item) => {
          const active = location.pathname === item.to;
          return (
            <Link
              key={item.to}
              to={item.to}
              className={`flex min-h-[60px] flex-col items-center justify-center gap-1 py-2 text-xs font-bold ${
                active ? 'bg-mint text-primary' : 'text-slate-700'
              }`}
            >
              {item.icon}
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
}
