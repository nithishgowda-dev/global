import math
import time
from threading import Lock
import httpx
from app.core.config import get_settings

DISTRICT_CENTROIDS: dict[str, tuple[float, float, str]] = {
    "mandya": (12.5218, 76.8951, "Mandya, Karnataka, India"),
    "maddur": (12.5842, 77.0449, "Maddur, Mandya, Karnataka, India"),
    "hassan": (13.0072, 76.0962, "Hassan, Karnataka, India"),
    "tumkur": (13.3392, 77.1140, "Tumkur, Karnataka, India"),
    "mysuru": (12.2958, 76.6394, "Mysuru, Karnataka, India"),
    "bengaluru rural": (13.2846, 77.5290, "Bengaluru Rural, Karnataka, India"),
    "lucknow": (26.8467, 80.9462, "Lucknow, Uttar Pradesh, India"),
    "varanasi": (25.3176, 82.9739, "Varanasi, Uttar Pradesh, India"),
}

_GEOCODE_CACHE: dict[str, tuple[float, dict]] = {}
_CACHE_TTL_SECONDS = 3600.0
_RATE_LOCK = Lock()
_LAST_NOMINATIM_TS = 0.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r_earth = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(r_earth * c, 2)


def clear_nominatim_cache() -> None:
    _GEOCODE_CACHE.clear()


def geocode_place(query: str) -> dict:
    """
    Nominatim geocoder with strict OSM usage policy:
    - Descriptive User-Agent
    - Result cache (1 hour TTL)
    - Rate-limit >= 1.1s between outbound calls
    - Local rural district centroids fallback when OSM_LIVE_REQUESTS_ENABLED=false or unreachable
    """
    norm = query.strip().lower()
    now = time.monotonic()
    cached = _GEOCODE_CACHE.get(norm)
    if cached and (now - cached[0]) < _CACHE_TTL_SECONDS:
        return {**cached[1], "cached": True}

    settings = get_settings()
    if settings.OSM_LIVE_REQUESTS_ENABLED:
        with _RATE_LOCK:
            global _LAST_NOMINATIM_TS
            elapsed = time.monotonic() - _LAST_NOMINATIM_TS
            if elapsed < 1.1:
                time.sleep(1.1 - elapsed)
            try:
                resp = httpx.get(
                    "https://nominatim.openstreetmap.org/search",
                    params={"q": query, "format": "jsonv2", "limit": 1, "countrycodes": "in"},
                    headers={"User-Agent": settings.OSM_USER_AGENT},
                    timeout=5.0,
                )
                _LAST_NOMINATIM_TS = time.monotonic()
                if resp.status_code == 200 and resp.json():
                    item = resp.json()[0]
                    result = {
                        "query": query,
                        "display_name": item.get("display_name", query),
                        "latitude": float(item["lat"]),
                        "longitude": float(item["lon"]),
                        "source": "OpenStreetMap Nominatim API",
                        "cached": False,
                    }
                    _GEOCODE_CACHE[norm] = (time.monotonic(), result)
                    return result
            except Exception:
                _LAST_NOMINATIM_TS = time.monotonic()

    # Deterministic fallback lookup for rural districts without requiring external calls
    for key, (lat, lon, label) in DISTRICT_CENTROIDS.items():
        if key in norm or norm in key:
            result = {
                "query": query,
                "display_name": label,
                "latitude": lat,
                "longitude": lon,
                "source": "Local District Centroid Fallback",
                "cached": False,
            }
            _GEOCODE_CACHE[norm] = (time.monotonic(), result)
            return result

    default_lat, default_lon, default_label = DISTRICT_CENTROIDS["mandya"]
    result = {
        "query": query,
        "display_name": f"{query} (Default Reference: {default_label})",
        "latitude": default_lat,
        "longitude": default_lon,
        "source": "Default Reference Coordinate",
        "cached": False,
    }
    _GEOCODE_CACHE[norm] = (time.monotonic(), result)
    return result


def fetch_overpass_facilities(lat: float, lon: float, radius_m: int) -> list[dict]:
    """
    Fetch clinics/hospitals/pharmacies via OpenStreetMap Overpass API.
    All imported entries are marked unverified (`verified=False`) until admin review.
    """
    settings = get_settings()
    if not settings.OSM_LIVE_REQUESTS_ENABLED:
        return []

    ql = (
        f"[out:json][timeout:10];"
        f'(node["amenity"~"hospital|clinic|doctors|pharmacy"](around:{radius_m},{lat},{lon});'
        f'way["amenity"~"hospital|clinic|doctors|pharmacy"](around:{radius_m},{lat},{lon}););'
        f"out center 20;"
    )
    resp = httpx.post(
        "https://overpass-api.de/api/interpreter",
        data={"data": ql},
        headers={"User-Agent": settings.OSM_USER_AGENT},
        timeout=12.0,
    )
    resp.raise_for_status()
    elements = resp.json().get("elements", [])
    results = []
    amenity_map = {
        "hospital": "govt_hospital",
        "clinic": "clinic",
        "doctors": "clinic",
        "pharmacy": "pharmacy",
    }
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        el_lat = el.get("lat") or el.get("center", {}).get("lat")
        el_lon = el.get("lon") or el.get("center", {}).get("lon")
        if el_lat is None or el_lon is None:
            continue
        amenity = tags.get("amenity", "clinic")
        results.append(
            {
                "external_osm_id": f"{el.get('type', 'node')}/{el.get('id')}",
                "name": name[:200],
                "facility_type": amenity_map.get(amenity, "clinic"),
                "address": tags.get("addr:full") or tags.get("addr:street") or "Imported from OpenStreetMap",
                "latitude": float(el_lat),
                "longitude": float(el_lon),
                "phone": tags.get("phone") or tags.get("contact:phone"),
                "emergency_capable": tags.get("emergency") == "yes",
                "open_24x7": tags.get("opening_hours") == "24/7",
                "services": [amenity],
            }
        )
    return results
