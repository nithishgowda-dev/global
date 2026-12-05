import { useEffect, useState } from 'react';
import { PhoneCall, MessageSquare, AlertOctagon, ExternalLink } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Badge, Card, PageHeader } from '../components/ui/DesignSystem';
import { MOCK_FACILITIES, MOCK_PATIENT } from '../data/mockData';
import { apiFetch } from '../api/client';
import { useApp } from '../context/AppContext';

interface EmergencyContactItem {
  id: string;
  contact_name: string;
  relationship: string;
  phone: string;
  priority_order: number;
}

interface EmergencyFacilityItem {
  id: string;
  name: string;
  facility_type: string;
  district: string;
  phone: string | null;
  open_24x7: boolean;
  distance_km: number | null;
  osm_directions_url: string;
}

interface EmergencyInfoResponse {
  warning_banner: string;
  dispatch_supported: boolean;
  emergency_contacts: EmergencyContactItem[];
  nearest_facilities: EmergencyFacilityItem[];
}

export default function EmergencyPage() {
  const { t } = useTranslation();
  const { isOffline } = useApp();
  const [includeLocation, setIncludeLocation] = useState(false);
  const [info, setInfo] = useState<EmergencyInfoResponse | null>(null);

  useEffect(() => {
    if (isOffline) return;
    apiFetch<EmergencyInfoResponse>('/api/v1/emergency/info')
      .then(setInfo)
      .catch(() => {});
  }, [isOffline]);

  const contacts: EmergencyContactItem[] =
    info && info.emergency_contacts.length > 0
      ? info.emergency_contacts
      : [
          {
            id: 'ec-demo',
            contact_name: 'Suresh Kumar (Demo)',
            relationship: 'Son',
            phone: '+919800000001',
            priority_order: 1,
          },
        ];

  const emergencyFacilities: EmergencyFacilityItem[] =
    info && info.nearest_facilities.length > 0
      ? info.nearest_facilities
      : MOCK_FACILITIES.filter((f) => f.emergency).map((f) => ({
          id: f.id,
          name: f.name,
          facility_type: f.type,
          district: f.district,
          phone: f.phone || null,
          open_24x7: true,
          distance_km: f.distanceKm,
          osm_directions_url: `https://www.openstreetmap.org/?mlat=${f.lat}&mlon=${f.lng}#map=15/${f.lat}/${f.lng}`,
        }));

  const smsBody = encodeURIComponent(
    includeLocation
      ? `EMERGENCY: Please help ${MOCK_PATIENT.name}. District: ${MOCK_PATIENT.district}, ${MOCK_PATIENT.state}.`
      : 'EMERGENCY: Please call me immediately. Sent from GRAMHEALTH AI.'
  );

  return (
    <div className="space-y-6">
      <Card className="border-2 border-red-700 bg-red-50">
        <PageHeader
          title={t('emergency.title')}
          subtitle={info?.warning_banner || t('emergency.warning')}
          audioText={`${t('emergency.warning')} ${t('emergency.redFlagsList')}`}
          rightSlot={<AlertOctagon className="h-10 w-10 text-red-700" />}
        />

        <div className="grid gap-3 sm:grid-cols-3">
          <a
            href="tel:112"
            className="flex min-h-[64px] items-center justify-center gap-2 rounded-2xl bg-red-700 px-4 py-4 text-center text-lg font-bold text-white shadow hover:bg-red-800"
          >
            <PhoneCall className="h-6 w-6 shrink-0" />
            <span>{t('emergency.call112')}</span>
          </a>
          <a
            href="tel:108"
            className="flex min-h-[64px] items-center justify-center gap-2 rounded-2xl bg-red-700 px-4 py-4 text-center text-lg font-bold text-white shadow hover:bg-red-800"
          >
            <PhoneCall className="h-6 w-6 shrink-0" />
            <span>{t('emergency.call108')}</span>
          </a>
          <a
            href="tel:102"
            className="flex min-h-[64px] items-center justify-center gap-2 rounded-2xl bg-red-800 px-4 py-4 text-center text-lg font-bold text-white shadow hover:bg-red-900"
          >
            <PhoneCall className="h-6 w-6 shrink-0" />
            <span>{t('emergency.call102')}</span>
          </a>
        </div>

        <div className="mt-5 rounded-xl bg-white p-4 border border-red-200">
          <h2 className="font-bold text-red-900">{t('emergency.redFlagsTitle')}</h2>
          <p className="mt-1 text-slate-900">{t('emergency.redFlagsList')}</p>
        </div>
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary">{t('emergency.contactsTitle')}</h2>
        <label className="mt-3 flex items-start gap-3 rounded-xl bg-mint p-3">
          <input
            type="checkbox"
            checked={includeLocation}
            onChange={(e) => setIncludeLocation(e.target.checked)}
            className="mt-1 h-6 w-6"
          />
          <span className="text-sm font-semibold">{t('emergency.smsConsentNote')}</span>
        </label>
        <div className="mt-3 space-y-2">
          {contacts.map((c) => (
            <div key={c.id} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 p-4">
              <div>
                <p className="font-bold">{c.contact_name} ({c.relationship})</p>
                <p className="text-sm text-slate-700">{c.phone}</p>
              </div>
              <div className="flex gap-2">
                <a
                  href={`tel:${c.phone}`}
                  className="inline-flex min-h-[48px] items-center gap-2 rounded-xl bg-primary px-4 py-2 font-bold text-white"
                >
                  <PhoneCall className="h-4 w-4" /> Call
                </a>
                <a
                  href={`sms:${c.phone}?body=${smsBody}`}
                  className="inline-flex min-h-[48px] items-center gap-2 rounded-xl bg-teal-dark px-4 py-2 font-bold text-white"
                >
                  <MessageSquare className="h-4 w-4" /> Send SMS
                </a>
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card>
        <h2 className="text-xl font-bold text-primary mb-3">{t('emergency.nearestFacilities')}</h2>
        <div className="space-y-2">
          {emergencyFacilities.map((f) => (
            <div key={f.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
              <div>
                <p className="font-bold">{f.name}</p>
                <p className="text-sm text-slate-700">
                  {f.distance_km != null ? `${f.distance_km} km · ` : ''}
                  {f.district}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone="green">Emergency Capable</Badge>
                <a
                  href={f.osm_directions_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 rounded-xl border border-primary px-3 py-2 text-sm font-bold text-primary"
                >
                  Directions <ExternalLink className="h-4 w-4" />
                </a>
              </div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
