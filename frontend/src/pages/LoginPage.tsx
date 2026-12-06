import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { KeyRound, Smartphone, UserPlus } from 'lucide-react';
import { BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { setRole } = useApp();
  const { loginPhone, loginStaff } = useAuth();
  const [tab, setTab] = useState<'phone' | 'staff'>('phone');
  const [phone, setPhone] = useState('');
  const [phonePassword, setPhonePassword] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [totp, setTotp] = useState('');
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const routeByRole = (role: string) => {
    if (role === 'doctor') return '/dashboard/doctor';
    if (role === 'admin') return '/dashboard/admin';
    if (role === 'health_worker') return '/dashboard/worker';
    return '/dashboard/patient';
  };

  const handlePhoneLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isSubmitting) return;
    setError('');
    setIsSubmitting(true);
    try {
      const user = await loginPhone(phone, phonePassword);
      setRole(user.role);
      navigate(routeByRole(user.role));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleStaffLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isSubmitting) return;
    setError('');
    setIsSubmitting(true);
    try {
      const user = await loginStaff(email, password, totp || undefined);
      setRole(user.role);
      navigate(routeByRole(user.role));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Staff login failed');
    } finally {
      setIsSubmitting(false);
    }
  };

  const quickDemoPhoneLogin = async (demoPhone: string, demoPin: string) => {
    setTab('phone');
    setPhone(demoPhone);
    setPhonePassword(demoPin);
    setError('');
    setIsSubmitting(true);
    try {
      const user = await loginPhone(demoPhone, demoPin);
      setRole(user.role);
      navigate(routeByRole(user.role));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Demo login failed');
    } finally {
      setIsSubmitting(false);
    }
  };

  const quickDemoStaffLogin = async (demoEmail: string, demoPass: string) => {
    setTab('staff');
    setEmail(demoEmail);
    setPassword(demoPass);
    setError('');
    setIsSubmitting(true);
    try {
      const user = await loginStaff(demoEmail, demoPass);
      setRole(user.role);
      navigate(routeByRole(user.role));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Demo staff login failed');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Card className="mx-auto max-w-xl">
      <PageHeader
        title={t('nav.login')}
        subtitle="Patients/Caregivers/ASHA log in with Mobile Number + PIN/Password; Doctors/Admins use Email + Password (+ optional TOTP)."
      />

      <div className="mb-5 grid grid-cols-2 gap-2">
        <button
          type="button"
          onClick={() => { setTab('phone'); setError(''); }}
          className={`rounded-xl px-4 py-3 font-bold ${
            tab === 'phone' ? 'bg-primary text-white' : 'bg-mint text-primary'
          }`}
        >
          Patient / Caregiver / ASHA
        </button>
        <button
          type="button"
          onClick={() => { setTab('staff'); setError(''); }}
          className={`rounded-xl px-4 py-3 font-bold ${
            tab === 'staff' ? 'bg-primary text-white' : 'bg-mint text-primary'
          }`}
        >
          {t('auth.doctorAdminLogin')}
        </button>
      </div>

      {error && (
        <div role="alert" className="mb-3 rounded-xl bg-red-100 p-3 text-sm font-semibold text-red-900">
          <p>{error}</p>
          <p className="mt-1 font-normal">
            First time using your own mobile number?{' '}
            <Link to="/register" className="font-bold underline">
              Create a new account
            </Link>{' '}
            or use one of the demo logins below.
          </p>
        </div>
      )}

      {tab === 'phone' ? (
        <form onSubmit={handlePhoneLogin} className="space-y-4">
          <div>
            <label className="block font-bold" htmlFor="login-phone">{t('auth.phoneNumber')}</label>
            <input
              id="login-phone"
              type="tel"
              required
              minLength={8}
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="+919000000001"
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <div>
            <label className="block font-bold" htmlFor="login-phone-pin">PIN or Password</label>
            <input
              id="login-phone-pin"
              type="password"
              required
              minLength={4}
              value={phonePassword}
              onChange={(e) => setPhonePassword(e.target.value)}
              placeholder="Enter PIN or password (demo: 1234)"
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <BigActionButton
            type="submit"
            icon={<Smartphone className="h-5 w-5" />}
            label={t('nav.login')}
            className="w-full"
          />
        </form>
      ) : (
        <form onSubmit={handleStaffLogin} className="space-y-4">
          <div>
            <label className="block font-bold" htmlFor="login-email">{t('auth.email')}</label>
            <input
              id="login-email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="doctor@gramhealth.demo"
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <div>
            <label className="block font-bold" htmlFor="login-pass">{t('auth.password')}</label>
            <input
              id="login-pass"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <div>
            <label className="block font-bold" htmlFor="login-totp">{t('auth.totp')}</label>
            <input
              id="login-totp"
              value={totp}
              onChange={(e) => setTotp(e.target.value)}
              placeholder="6-digit code"
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <BigActionButton
            type="submit"
            disabled={isSubmitting}
            icon={<KeyRound className="h-5 w-5" />}
            label={t('nav.login')}
            className="w-full"
          />
        </form>
      )}

      <div className="mt-5 flex flex-wrap items-center justify-between gap-2 border-t border-slate-200 pt-4 text-sm">
        <span className="text-slate-600">New to GRAMHEALTH AI?</span>
        <Link
          to="/register"
          className="inline-flex items-center gap-1.5 rounded-xl border border-primary px-3 py-1.5 font-bold text-primary hover:bg-mint"
        >
          <UserPlus className="h-4 w-4" aria-hidden="true" />
          Create Account
        </Link>
      </div>

      <div className="mt-4 rounded-xl border border-emerald-200 bg-mint/60 p-3 text-xs text-slate-700">
        <p className="mb-2 font-bold text-primary">Quick Demo Accounts (1-Click Login):</p>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() => void quickDemoPhoneLogin('+919000000001', '1234')}
            className="rounded-lg border border-emerald-300 bg-white px-2.5 py-1 font-semibold text-primary hover:bg-emerald-50"
          >
            Patient (+919000000001 / 1234)
          </button>
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() => void quickDemoPhoneLogin('+919000000003', '1234')}
            className="rounded-lg border border-emerald-300 bg-white px-2.5 py-1 font-semibold text-primary hover:bg-emerald-50"
          >
            ASHA (+919000000003 / 1234)
          </button>
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() => void quickDemoPhoneLogin('+919000000004', '1234')}
            className="rounded-lg border border-emerald-300 bg-white px-2.5 py-1 font-semibold text-primary hover:bg-emerald-50"
          >
            Caregiver (+919000000004 / 1234)
          </button>
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() => void quickDemoStaffLogin('doctor@gramhealth.demo', 'DoctorPass123!')}
            className="rounded-lg border border-emerald-300 bg-white px-2.5 py-1 font-semibold text-primary hover:bg-emerald-50"
          >
            Doctor (Demo)
          </button>
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() => void quickDemoStaffLogin('admin@gramhealth.demo', 'AdminPass123!')}
            className="rounded-lg border border-emerald-300 bg-white px-2.5 py-1 font-semibold text-primary hover:bg-emerald-50"
          >
            Admin (Demo)
          </button>
        </div>
      </div>
    </Card>
  );
}
