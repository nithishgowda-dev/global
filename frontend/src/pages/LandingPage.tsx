import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Mic,
  FileText,
  Wifi,
  PhoneCall,
  BookOpen,
  LogIn,
  UserPlus,
  Stethoscope,
} from 'lucide-react';
import { Card, PageHeader } from '../components/ui/DesignSystem';

export default function LandingPage() {
  const { t } = useTranslation();

  return (
    <div className="space-y-6">
      <Card className="bg-gradient-to-br from-white to-emerald-50">
        <PageHeader
          title={t('landing.heroTitle')}
          subtitle={t('landing.heroSubtitle')}
          audioText={`${t('landing.heroTitle')}. ${t('landing.heroSubtitle')}`}
        />
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Link
            to="/register"
            className="flex min-h-[56px] items-center justify-center gap-2 rounded-2xl bg-primary px-5 py-3 text-base font-bold text-white shadow hover:bg-primary-dark"
          >
            <UserPlus className="h-5 w-5" />
            <span>{t('landing.getStarted')}</span>
          </Link>
          <Link
            to="/login"
            className="flex min-h-[56px] items-center justify-center gap-2 rounded-2xl border-2 border-primary bg-white px-5 py-3 text-base font-bold text-primary hover:bg-mint"
          >
            <LogIn className="h-5 w-5" />
            <span>{t('landing.signIn')}</span>
          </Link>
          <Link
            to="/library"
            className="flex min-h-[56px] items-center justify-center gap-2 rounded-2xl bg-teal-dark px-5 py-3 text-base font-bold text-white hover:bg-teal"
          >
            <BookOpen className="h-5 w-5" />
            <span>{t('landing.exploreLibrary')}</span>
          </Link>
          <Link
            to="/emergency"
            className="flex min-h-[56px] items-center justify-center gap-2 rounded-2xl bg-red-700 px-5 py-3 text-base font-bold text-white hover:bg-red-800"
          >
            <PhoneCall className="h-5 w-5" />
            <span>{t('landing.emergencyNow')}</span>
          </Link>
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <div className="flex items-center gap-3 text-primary">
            <Mic className="h-8 w-8" />
            <h2 className="text-xl font-bold">{t('landing.featureVoice')}</h2>
          </div>
          <p className="mt-2 text-slate-700">{t('landing.featureVoiceDesc')}</p>
          <Link to="/voice" className="mt-4 inline-flex items-center font-bold text-primary underline">
            Open {t('nav.voice')}
          </Link>
        </Card>
        <Card>
          <div className="flex items-center gap-3 text-primary">
            <FileText className="h-8 w-8" />
            <h2 className="text-xl font-bold">{t('landing.featureReports')}</h2>
          </div>
          <p className="mt-2 text-slate-700">{t('landing.featureReportsDesc')}</p>
          <Link to="/reports" className="mt-4 inline-flex items-center font-bold text-primary underline">
            Open {t('nav.reports')}
          </Link>
        </Card>
        <Card>
          <div className="flex items-center gap-3 text-primary">
            <Wifi className="h-8 w-8" />
            <h2 className="text-xl font-bold">{t('landing.featureOffline')}</h2>
          </div>
          <p className="mt-2 text-slate-700">{t('landing.featureOfflineDesc')}</p>
          <Link to="/schemes" className="mt-4 inline-flex items-center font-bold text-primary underline">
            Browse {t('nav.schemes')}
          </Link>
        </Card>
      </div>

      <Card>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Stethoscope className="h-7 w-7 text-primary" />
            <div>
              <h2 className="text-lg font-bold">Quick Role Previews (Phase 1 Mocked UI)</h2>
              <p className="text-sm text-slate-700">Inspect every role dashboard before backend auth in Phase 2.</p>
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            <Link to="/dashboard/patient" className="rounded-xl bg-mint px-4 py-3 font-bold text-primary">Patient</Link>
            <Link to="/dashboard/worker" className="rounded-xl bg-mint px-4 py-3 font-bold text-primary">ASHA/ANM</Link>
            <Link to="/dashboard/doctor" className="rounded-xl bg-mint px-4 py-3 font-bold text-primary">Doctor</Link>
            <Link to="/dashboard/admin" className="rounded-xl bg-mint px-4 py-3 font-bold text-primary">Admin</Link>
          </div>
        </div>
      </Card>
    </div>
  );
}
