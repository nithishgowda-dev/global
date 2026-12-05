import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { UserPlus } from 'lucide-react';
import { BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';

export default function RegisterPage() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { registerPatient } = useAuth();
  const { setRole: setPreviewRole } = useApp();
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [district, setDistrict] = useState('Mandya');
  const [state, setState] = useState('Karnataka');
  const [role, setRole] = useState<'patient' | 'caregiver'>('patient');
  const [isMinor, setIsMinor] = useState(false);
  const [guardianPhone, setGuardianPhone] = useState('');
  const [consentChecked, setConsentChecked] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!consentChecked) return;
    setErrorMsg('');
    try {
      const user = await registerPatient({
        full_name: name,
        phone,
        password,
        role,
        district,
        state,
        preferred_language: i18n.language,
        is_minor: isMinor,
        guardian_phone: isMinor ? guardianPhone : undefined,
        dpdp_consent_accepted: consentChecked,
      });
      setPreviewRole(user.role);
      navigate('/dashboard/patient');
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Registration failed');
    }
  };

  return (
    <Card className="mx-auto max-w-2xl">
      <PageHeader
        title={t('nav.register')}
        subtitle="Plain-language DPDP consent notice & simple mobile onboarding (no OTP required)"
        audioText={t('auth.dpdpConsent')}
      />
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block font-bold" htmlFor="reg-name">{t('auth.fullName')}</label>
          <input
            id="reg-name"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Lakshmi Devi"
            className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="block font-bold" htmlFor="reg-phone">{t('auth.phoneNumber')}</label>
            <input
              id="reg-phone"
              type="tel"
              required
              minLength={8}
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="+919876543210"
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <div>
            <label className="block font-bold" htmlFor="reg-role">{t('auth.role')}</label>
            <select
              id="reg-role"
              value={role}
              onChange={(e) => setRole(e.target.value as 'patient' | 'caregiver')}
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            >
              <option value="patient">Patient</option>
              <option value="caregiver">Caregiver (for Elderly)</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block font-bold" htmlFor="reg-password">Create PIN or Password (min 4 characters)</label>
          <input
            id="reg-password"
            type="password"
            required
            minLength={4}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter 4+ digit PIN or password"
            className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="block font-bold" htmlFor="reg-district">{t('auth.district')}</label>
            <input
              id="reg-district"
              required
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
          <div>
            <label className="block font-bold" htmlFor="reg-state">{t('auth.state')}</label>
            <input
              id="reg-state"
              required
              value={state}
              onChange={(e) => setState(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
        </div>

        <label className="flex items-center gap-3 rounded-xl bg-mint p-3">
          <input
            type="checkbox"
            checked={isMinor}
            onChange={(e) => setIsMinor(e.target.checked)}
            className="h-6 w-6"
          />
          <span className="font-semibold">{t('auth.minorGuardian')}</span>
        </label>

        {isMinor && (
          <div>
            <label className="block font-bold" htmlFor="guardian-phone">{t('auth.guardianPhone')}</label>
            <input
              id="guardian-phone"
              type="tel"
              required
              value={guardianPhone}
              onChange={(e) => setGuardianPhone(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-3"
            />
          </div>
        )}

        <label className="flex items-start gap-3 rounded-xl border border-emerald-300 bg-emerald-50 p-4">
          <input
            type="checkbox"
            required
            checked={consentChecked}
            onChange={(e) => setConsentChecked(e.target.checked)}
            className="mt-1 h-6 w-6 shrink-0"
          />
          <span className="text-base">{t('auth.dpdpConsent')}</span>
        </label>

        {errorMsg && <p role="alert" className="rounded-xl bg-red-100 p-3 font-semibold text-red-900">{errorMsg}</p>}

        <BigActionButton
          type="submit"
          icon={<UserPlus className="h-5 w-5" />}
          label={t('auth.createAccount')}
          className="w-full"
        />
      </form>
    </Card>
  );
}
