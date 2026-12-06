import { useEffect, useRef, useState } from 'react';
import { ExternalLink, MapPin, Phone, Search } from 'lucide-react';
import { Badge, BigActionButton, Card, PageHeader } from '../components/ui/DesignSystem';
import { KARNATAKA_DISTRICTS, MOCK_FACILITIES } from '../data/mockData';
import { useApp } from '../context/AppContext';
import { apiFetch } from '../api/client';

interface FacilityItem {
  id: string;
  name: string;
  facility_type: string;
  address: string;
  district: string;
  state: string;
  latitude: number;
  longitude: number;
  phone: string | null;
  emergency_capable: boolean;
  open_24x7: boolean;
  services: string[];
  verified: boolean;
  last_verified_at: string | null;
  source: string;
  distance_km: number | null;
  osm_directions_url: string;
}

export default function FacilityFinderPage() {
  const { lowDataMode, isOffline } = useApp();
  const [district, setDistrict] = useState('All');
  const [typeFilter, setTypeFilter] = useState('All');
  const [emergencyOnly, setEmergencyOnly] = useState(false);
  const [placeQuery, setPlaceQuery] = useState('');
  const [refCoords, setRefCoords] = useState<{ lat: number; lng: number; label: string } | null>(null);
  const [items, setItems] = useState<FacilityItem[]>(() =>
    MOCK_FACILITIES.map((f) => ({
      id: f.id,
      name: f.name,
      facility_type: f.type,
      address: `${f.district}, Karnataka`,
      district: f.district,
      state: 'Karnataka',
      latitude: f.lat,
      longitude: f.lng,
      phone: f.phone || null,
      emergency_capable: f.emergency,
      open_24x7: f.emergency,
      services: [],
      verified: f.verified,
      last_verified_at: f.lastVerified || null,
      source: f.source,
      distance_km: f.distanceKm,
      osm_directions_url: `https://www.openstreetmap.org/?mlat=${f.lat}&mlon=${f.lng}#map=15/${f.lat}/${f.lng}`,
    }))
  );
  const [usingFallback, setUsingFallback] = useState(false);
  const mapContainerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (isOffline) return;
    const params = new URLSearchParams();
    if (district !== 'All') params.set('district', district);
    if (typeFilter !== 'All') params.set('facility_type', typeFilter);
    if (emergencyOnly) params.set('emergency_only', 'true');
    if (refCoords) {
      params.set('lat', String(refCoords.lat));
      params.set('lng', String(refCoords.lng));
    }

    apiFetch<FacilityItem[]>(`/api/v1/facilities?${params.toString()}`)
      .then((res) => {
        setItems(res);
        setUsingFallback(false);
      })
      .catch(() => setUsingFallback(true));
  }, [district, typeFilter, emergencyOnly, refCoords, isOffline]);

  const filtered = usingFallback
    ? items.filter(
        (f) =>
          (district === 'All' || f.district.toLowerCase() === district.toLowerCase()) &&
          (typeFilter === 'All' || f.facility_type === typeFilter) &&
          (!emergencyOnly || f.emergency_capable)
      )
    : items;

  const searchVillageOrTown = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!placeQuery.trim()) return;
    try {
      const geo = await apiFetch<{ latitude: number; longitude: number; display_name: string }>(
        `/api/v1/facilities/geocode?q=${encodeURIComponent(placeQuery.trim())}`
      );
      setRefCoords({ lat: geo.latitude, lng: geo.longitude, label: geo.display_name });
    } catch {
      setRefCoords(null);
    }
  };

  useEffect(() => {
    if (lowDataMode || !mapContainerRef.current) return;
    let mapInstance: import('leaflet').Map | null = null;
    let cancelled = false;

    (async () => {
      const L = await import('leaflet');
      await import('leaflet/dist/leaflet.css');
      if (cancelled || !mapContainerRef.current) return;
      const centerLat = refCoords?.lat ?? filtered[0]?.latitude ?? 14.5204;
      const centerLng = refCoords?.lng ?? filtered[0]?.longitude ?? 75.7224;
      const zoomLevel = district !== 'All' || refCoords ? 11 : 7;
      mapInstance = L.map(mapContainerRef.current).setView([centerLat, centerLng], zoomLevel);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
      }).addTo(mapInstance);
      filtered.forEach((f) => {
        L.circleMarker([f.latitude, f.longitude], {
          radius: 8,
          color: f.verified ? '#1B5E20' : '#B45309',
        })
          .addTo(mapInstance!)
          .bindPopup(
            `<b>${f.name}</b><br/>${f.facility_type} (${f.distance_km ?? '?'} km)<br/>${f.verified ? 'Verified' : 'Unverified'}`
          );
      });
    })();

    return () => {
      cancelled = true;
      mapInstance?.remove();
    };
  }, [lowDataMode, filtered, refCoords, district]);

  return (
    <div className="space-y-6">
      <Card className="space-y-4">
        <PageHeader
          title="Nearby Healthcare Facilities"
          subtitle="Manual district/village selection (no GPS required). Every facility displays its verification status and source."
          rightSlot={usingFallback ? <Badge tone="amber">Offline Cached Registry</Badge> : undefined}
        />

        <form onSubmit={searchVillageOrTown} className="flex flex-wrap gap-2">
          <input
            aria-label="Enter village, town, or district"
            value={placeQuery}
            onChange={(e) => setPlaceQuery(e.target.value)}
            placeholder="Search village/town or Karnataka district (e.g., Mandya, Mysuru, Belagavi, Kalaburagi)"
            className="flex-1 min-w-[220px] rounded-xl border border-slate-300 px-4 py-3"
          />
          <BigActionButton type="submit" icon={<Search className="h-4 w-4" />} label="Set Reference Location" />
        </form>

        {refCoords && (
          <p className="text-sm font-semibold text-primary">
            Distances calculated from: {refCoords.label}
          </p>
        )}

        <div className="grid gap-3 sm:grid-cols-3">
          <select
            aria-label="Select district"
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            className="rounded-xl border border-slate-300 px-4 py-3"
          >
            <option value="All">All Districts (Karnataka - 31 Districts)</option>
            {KARNATAKA_DISTRICTS.map((distName) => (
              <option key={distName} value={distName}>
                {distName}
              </option>
            ))}
          </select>
          <select
            aria-label="Filter facility type"
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="rounded-xl border border-slate-300 px-4 py-3"
          >
            <option value="All">All Facility Types</option>
            <option value="govt_hospital">Government Hospital</option>
            <option value="phc">PHC</option>
            <option value="chc">CHC</option>
            <option value="private_hospital">Private Hospital</option>
            <option value="clinic">Clinic</option>
            <option value="pharmacy">Pharmacy</option>
            <option value="lab">Lab</option>
          </select>
          <label className="flex items-center gap-2 rounded-xl border border-slate-300 px-4 py-3 font-semibold">
            <input
              type="checkbox"
              checked={emergencyOnly}
              onChange={(e) => setEmergencyOnly(e.target.checked)}
              className="h-5 w-5"
            />
            <span>Emergency Capable Only</span>
          </label>
        </div>
      </Card>

      {!lowDataMode ? (
        <Card>
          <div ref={mapContainerRef} className="h-64 w-full rounded-xl" aria-label="Facility Map" />
        </Card>
      ) : (
        <Card>
          <p className="font-semibold text-primary">Low-Data Mode ON: Map tiles disabled. Using text list & OSM links.</p>
        </Card>
      )}

      <div className="space-y-3">
        {filtered.length === 0 && (
          <Card>
            <p className="text-slate-600">No facilities found matching the selected filters.</p>
          </Card>
        )}
        {filtered.map((f) => (
          <Card key={f.id}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="text-xl font-bold text-primary">{f.name}</h2>
                <p className="text-sm text-slate-700">
                  {f.district}, {f.state} · {f.distance_km != null ? `${f.distance_km} km away` : 'Distance N/A'} · Source: {f.source}
                </p>
                <div className="mt-2 flex flex-wrap gap-2">
                  <Badge tone={f.verified ? 'green' : 'amber'}>
                    {f.verified
                      ? `Verified${f.last_verified_at ? ` (${f.last_verified_at.slice(0, 10)})` : ''}`
                      : 'Unverified'}
                  </Badge>
                  {f.emergency_capable && <Badge tone="red">Emergency Capable</Badge>}
                  {f.open_24x7 && <Badge tone="teal">24x7</Badge>}
                </div>
              </div>
              <div className="flex flex-wrap gap-2">
                {f.phone && (
                  <a
                    href={`tel:${f.phone}`}
                    className="inline-flex min-h-[48px] items-center gap-2 rounded-xl bg-primary px-4 py-2 font-bold text-white"
                  >
                    <Phone className="h-4 w-4" /> Call
                  </a>
                )}
                <a
                  href={f.osm_directions_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex min-h-[48px] items-center gap-2 rounded-xl border border-primary px-4 py-2 font-bold text-primary"
                >
                  <MapPin className="h-4 w-4" /> Directions <ExternalLink className="h-4 w-4" />
                </a>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
