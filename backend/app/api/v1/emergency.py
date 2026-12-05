from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import verify_patient_access
from app.core.security import decode_token
from app.db.models import EmergencyContact, HealthcareFacility, PatientProfile, User
from app.db.session import get_db
from app.schemas.phase9 import EmergencyContactSummaryOut, EmergencyFacilityOut, EmergencyInfoOut
from app.services.osm_service import DISTRICT_CENTROIDS, haversine_km

router = APIRouter(prefix="/emergency", tags=["emergency"])

NATIONAL_HELPLINES = [
    {"number": "112", "label": "National Emergency Number (112)", "tel": "tel:112"},
    {"number": "108", "label": "Free Ambulance Service (108)", "tel": "tel:108"},
    {"number": "102", "label": "Maternal & Child Ambulance (102)", "tel": "tel:102"},
]


def _optional_user(request: Request, db: Session) -> User | None:
    token = request.cookies.get("access_token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()
    if not token:
        return None
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            return None
        return db.query(User).filter(User.id == payload["sub"], User.is_deleted.is_(False), User.is_active.is_(True)).first()
    except Exception:
        return None


@router.get("/info", response_model=EmergencyInfoOut)
def get_emergency_info(
    request: Request,
    district: str | None = Query(default=None),
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lng: float | None = Query(default=None, ge=-180.0, le=180.0),
    patient_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    actor = _optional_user(request, db)
    contacts_out: list[EmergencyContactSummaryOut] = []
    patient_district = district

    if actor is not None:
        target_patient: PatientProfile | None = None
        if patient_id:
            target_patient = verify_patient_access(db, actor, patient_id, "read_emergency_contacts", request=request)
        elif actor.role == "patient":
            target_patient = (
                db.query(PatientProfile)
                .filter(PatientProfile.user_id == actor.id, PatientProfile.is_deleted.is_(False))
                .first()
            )
            if target_patient:
                record_audit(
                    db,
                    actor_user_id=actor.id,
                    actor_role=actor.role,
                    action="read_emergency_info",
                    resource_type="emergency_contact",
                    patient_id=target_patient.id,
                    reason="Loaded SOS emergency contacts",
                    outcome="allowed",
                    client_ip=request.client.host if request.client else None,
                )

        if target_patient:
            if not patient_district:
                patient_district = target_patient.district
            ec_rows = (
                db.query(EmergencyContact)
                .filter(EmergencyContact.patient_id == target_patient.id)
                .order_by(EmergencyContact.priority_order.asc())
                .all()
            )
            contacts_out = [
                EmergencyContactSummaryOut(
                    id=c.id,
                    contact_name=crypto_service.decrypt_str(c.contact_name_enc),
                    relationship=c.relationship,
                    phone=crypto_service.decrypt_str(c.phone_enc),
                    priority_order=c.priority_order,
                )
                for c in ec_rows
            ]

    ref_lat, ref_lng = lat, lng
    if ref_lat is None and ref_lng is None:
        key = (patient_district or "mandya").strip().lower()
        centroid = DISTRICT_CENTROIDS.get(key) or DISTRICT_CENTROIDS["mandya"]
        ref_lat, ref_lng = centroid[0], centroid[1]

    fac_q = db.query(HealthcareFacility).filter(HealthcareFacility.emergency_capable.is_(True))
    fac_rows = fac_q.all()
    nearest = []
    for f in fac_rows:
        dist = haversine_km(ref_lat, ref_lng, f.latitude, f.longitude) if (ref_lat is not None and ref_lng is not None) else None
        nearest.append(
            EmergencyFacilityOut(
                id=f.id,
                name=f.name,
                facility_type=f.facility_type,
                district=f.district,
                phone=f.phone,
                open_24x7=f.open_24x7,
                distance_km=dist,
                osm_directions_url=f"https://www.openstreetmap.org/?mlat={f.latitude}&mlon={f.longitude}#map=15/{f.latitude}/{f.longitude}",
            )
        )
    nearest.sort(key=lambda x: (x.distance_km if x.distance_km is not None else 99999.0))

    return EmergencyInfoOut(
        warning_banner="Call emergency services now. This app cannot dispatch help.",
        dispatch_supported=False,
        helplines=NATIONAL_HELPLINES,
        emergency_contacts=contacts_out,
        nearest_facilities=nearest[:5],
    )
