from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import HealthcareFacility, User
from app.db.session import get_db
from app.schemas.community import (
    FacilityCreateIn,
    FacilityOut,
    GeocodeResultOut,
    OverpassImportIn,
)
from app.services.osm_service import (
    DISTRICT_CENTROIDS,
    KARNATAKA_DISTRICT_CENTROIDS,
    canonical_district_name,
    fetch_overpass_facilities,
    geocode_place,
    haversine_km,
)

router = APIRouter(prefix="/facilities", tags=["facilities"])


def _to_out(f: HealthcareFacility, ref_lat: float | None, ref_lng: float | None) -> FacilityOut:
    dist = haversine_km(ref_lat, ref_lng, f.latitude, f.longitude) if (ref_lat is not None and ref_lng is not None) else None
    return FacilityOut(
        id=f.id,
        name=f.name,
        facility_type=f.facility_type,
        address=f.address,
        district=f.district,
        state=f.state,
        pincode=f.pincode,
        latitude=f.latitude,
        longitude=f.longitude,
        phone=f.phone,
        emergency_capable=f.emergency_capable,
        open_24x7=f.open_24x7,
        services=f.services or [],
        verified=f.verified,
        last_verified_at=f.last_verified_at,
        source=f.source,
        external_osm_id=f.external_osm_id,
        distance_km=dist,
        osm_directions_url=f"https://www.openstreetmap.org/?mlat={f.latitude}&mlon={f.longitude}#map=15/{f.latitude}/{f.longitude}",
    )


@router.get("/districts")
def list_karnataka_districts():
    """Return all 31 official districts of Karnataka with reference coordinates."""
    return [
        {"name": name, "state": "Karnataka", "latitude": lat, "longitude": lon}
        for name, (lat, lon, _label) in KARNATAKA_DISTRICT_CENTROIDS.items()
    ]


@router.get("", response_model=list[FacilityOut])
def list_facilities(
    district: str | None = Query(default=None),
    facility_type: str | None = Query(default=None),
    emergency_only: bool = Query(default=False),
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lng: float | None = Query(default=None, ge=-180.0, le=180.0),
    db: Session = Depends(get_db),
):
    q = db.query(HealthcareFacility)
    canonical_dist: str | None = None
    if district and district.lower() != "all":
        canonical_dist = canonical_district_name(district)
        q = q.filter(HealthcareFacility.district.ilike(f"%{canonical_dist}%"))
    if facility_type and facility_type.lower() != "all":
        q = q.filter(HealthcareFacility.facility_type == facility_type)
    if emergency_only:
        q = q.filter(HealthcareFacility.emergency_capable.is_(True))

    ref_lat, ref_lng = lat, lng
    if ref_lat is None and ref_lng is None:
        key = (canonical_dist or district or "mandya").strip().lower()
        centroid = DISTRICT_CENTROIDS.get(key) or DISTRICT_CENTROIDS["mandya"]
        ref_lat, ref_lng = centroid[0], centroid[1]

    rows = q.all()
    out = [_to_out(r, ref_lat, ref_lng) for r in rows]
    out.sort(key=lambda x: (x.distance_km if x.distance_km is not None else 99999.0))
    return out


@router.get("/geocode", response_model=GeocodeResultOut)
def geocode_manual_location(q: str = Query(min_length=2, max_length=120)):
    result = geocode_place(q)
    return GeocodeResultOut(**result)


@router.post("", response_model=FacilityOut, status_code=201)
def create_facility(
    payload: FacilityCreateIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    fac = HealthcareFacility(
        name=payload.name,
        facility_type=payload.facility_type,
        address=payload.address,
        district=payload.district,
        state=payload.state,
        pincode=payload.pincode,
        latitude=payload.latitude,
        longitude=payload.longitude,
        phone=payload.phone,
        emergency_capable=payload.emergency_capable,
        open_24x7=payload.open_24x7,
        services=payload.services,
        verified=payload.verified,
        last_verified_at=now if payload.verified else None,
        source=payload.source,
    )
    db.add(fac)
    db.commit()
    db.refresh(fac)

    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_create_facility",
        resource_type="healthcare_facility",
        resource_id=fac.id,
        reason=f"Added facility {fac.name}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_out(fac, None, None)


@router.patch("/{facility_id}/verify", response_model=FacilityOut)
def verify_facility(
    facility_id: str,
    request: Request,
    verified: bool = True,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    fac = db.query(HealthcareFacility).filter(HealthcareFacility.id == facility_id).first()
    if not fac:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Facility not found")

    fac.verified = verified
    fac.last_verified_at = datetime.now(timezone.utc) if verified else None
    db.commit()
    db.refresh(fac)

    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_verify_facility",
        resource_type="healthcare_facility",
        resource_id=fac.id,
        reason=f"Set verified={verified}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_out(fac, None, None)


@router.post("/import-overpass")
def import_overpass_facilities(
    payload: OverpassImportIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    try:
        items = fetch_overpass_facilities(payload.latitude, payload.longitude, payload.radius_m)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Overpass API request failed: {exc}",
        ) from exc

    imported = 0
    skipped = 0
    for item in items:
        existing = (
            db.query(HealthcareFacility)
            .filter(HealthcareFacility.external_osm_id == item["external_osm_id"])
            .first()
        )
        if existing:
            skipped += 1
            continue
        db.add(
            HealthcareFacility(
                name=item["name"],
                facility_type=item["facility_type"],
                address=item["address"],
                district=payload.district,
                state=payload.state,
                latitude=item["latitude"],
                longitude=item["longitude"],
                phone=item["phone"],
                emergency_capable=item["emergency_capable"],
                open_24x7=item["open_24x7"],
                services=item["services"],
                verified=False,
                last_verified_at=None,
                source="OpenStreetMap Overpass API",
                external_osm_id=item["external_osm_id"],
            )
        )
        imported += 1

    db.commit()
    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_import_overpass",
        resource_type="healthcare_facility",
        reason=f"Imported {imported} unverified OSM facilities ({skipped} skipped)",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return {"imported_count": imported, "skipped_count": skipped, "verified_default": False}
