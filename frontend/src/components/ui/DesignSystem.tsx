import React from 'react';
import { Volume2, AlertTriangle, Info } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useApp } from '../../context/AppContext';

export function Card({
  children,
  className = '',
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`rounded-2xl bg-white p-5 shadow-sm border border-emerald-100 ${className}`}
    >
      {children}
    </section>
  );
}

export function Badge({
  children,
  tone = 'green',
}: {
  children: React.ReactNode;
  tone?: 'green' | 'teal' | 'amber' | 'red' | 'slate';
}) {
  const styles: Record<string, string> = {
    green: 'bg-emerald-100 text-primary border-emerald-200',
    teal: 'bg-teal-50 text-teal-dark border-teal-200',
    amber: 'bg-amber-100 text-amber-900 border-amber-300',
    red: 'bg-red-100 text-red-900 border-red-300',
    slate: 'bg-slate-100 text-slate-800 border-slate-200',
  };
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-3 py-1 text-sm font-semibold ${styles[tone]}`}
    >
      {children}
    </span>
  );
}

export function AudioLabel({ text, langCode }: { text: string; langCode?: string }) {
  const { t } = useTranslation();
  const { speak, ttsSupported, lowDataMode } = useApp();
  if (!ttsSupported || lowDataMode) return null;
  return (
    <button
      type="button"
      onClick={() => speak(text, langCode)}
      aria-label={`${t('app.listenLabel')}: ${text}`}
      className="inline-flex min-h-[48px] min-w-[48px] items-center justify-center gap-1 rounded-xl border border-teal/40 bg-mint px-3 py-2 text-sm font-semibold text-primary hover:bg-emerald-100"
    >
      <Volume2 className="h-5 w-5 shrink-0" aria-hidden="true" />
      <span className="sr-only sm:not-sr-only">{t('app.listenLabel')}</span>
    </button>
  );
}

export function BigActionButton({
  icon,
  label,
  onClick,
  variant = 'primary',
  type = 'button',
  disabled = false,
  className = '',
}: {
  icon?: React.ReactNode;
  label: string;
  onClick?: () => void;
  variant?: 'primary' | 'secondary' | 'teal' | 'danger';
  type?: 'button' | 'submit';
  disabled?: boolean;
  className?: string;
}) {
  const variants = {
    primary: 'bg-primary text-white hover:bg-primary-dark',
    secondary: 'bg-white text-primary border-2 border-primary hover:bg-mint',
    teal: 'bg-teal-dark text-white hover:bg-teal',
    danger: 'bg-red-700 text-white hover:bg-red-800',
  };
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`inline-flex min-h-[52px] items-center justify-center gap-2 rounded-2xl px-5 py-3 text-base font-bold shadow-sm transition disabled:opacity-50 ${variants[variant]} ${className}`}
    >
      {icon && <span aria-hidden="true">{icon}</span>}
      <span>{label}</span>
    </button>
  );
}

export function DemoBanner() {
  const { t } = useTranslation();
  return (
    <div
      role="status"
      className="flex flex-wrap items-center justify-between gap-2 bg-amber-100 px-4 py-2 text-sm font-semibold text-amber-950 border-b border-amber-300"
    >
      <span className="inline-flex items-center gap-2">
        <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
        {t('app.demoBadge')}
      </span>
      <span className="inline-flex items-center gap-1 text-xs sm:text-sm">
        <Info className="h-4 w-4 shrink-0" aria-hidden="true" />
        {t('app.notMedicalAdvice')}
      </span>
    </div>
  );
}

export function PageHeader({
  title,
  subtitle,
  audioText,
  rightSlot,
}: {
  title: string;
  subtitle?: string;
  audioText?: string;
  rightSlot?: React.ReactNode;
}) {
  return (
    <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 className="text-2xl font-bold text-primary sm:text-3xl">{title}</h1>
        {subtitle && <p className="mt-1 text-base text-slate-700">{subtitle}</p>}
      </div>
      <div className="flex items-center gap-2">
        {audioText && <AudioLabel text={audioText} />}
        {rightSlot}
      </div>
    </div>
  );
}
