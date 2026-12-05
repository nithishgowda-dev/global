from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles, verify_patient_access
from app.db.models import (
    Allergy,
    ConsentRecord,
    Consultation,
    DoctorProfile,
    EmergencyContact,
    HealthRecord,
    HealthWorkerProfile,
    PatientProfile,
    Prescription,
    User,
)
from app.db.session import get_db
from app.schemas.auth import PatientSummaryOut
from app.schemas.records import (
    AllergyIn,
    AllergyOut,
    AssistedPatientCreateIn,
    ConsultationIn,
    ConsultationOut,
    EmergencyContactIn,
    EmergencyContactOut,
    HealthRecordIn,
    HealthRecordOut,
    PatientProfilePatchIn,
    PrescriptionIn,
    PrescriptionOut,
)

router = APIRouter(prefix="/patients", tags=["health-records"])


@router.post("/register-assisted", response_model=PatientSummaryOut, status_code=201)
def register_patient_assisted(
    payload: AssistedPatientCreateIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("health_worker")),
    db: Session = Depends(get_db),
):
    if not payload.dpdp_consent_accepted:
        raise HTTPException(status_code=400, detail="Patient consent must be recorded before registration")
    hw = db.query(HealthWorkerProfile).filter(HealthWorkerProfile.user_id == actor.id).first()
    if not hw or not hw.is_verified:
        raise HTTPException(status_code=403, detail="Verified ASHA/ANM profile required")

    phone_hash = crypto_service.hash_identifier(payload.phone)
    if db.query(User).filter(User.phone_hash == phone_hash).first():
        raise HTTPException(status_code=409, detail="Phone already registered")

    pat_user = User(
        role="patient",
        phone_hash=phone_hash,
        phone_enc=crypto_service.encrypt_str(payload.phone),
        full_name=payload.full_name,
        preferred_language=payload.preferred_language,
        is_verified=True,
        is_active=True,
    )
    db.add(pat_user)
    db.flush()

    pat = PatientProfile(
        user_id=pat_user.id,
        assigned_health_worker_id=hw.id,
        district=payload.district,
        state=payload.state,
        age_years=payload.age_years,
        sex=payload.sex,
    )
    db.add(pat)
    db.flush()

    db.add(
        ConsentRecord(
            patient_id=pat.id,
            granted_by_user_id=actor.id,
            recipient_user_id=actor.id,
            purpose="health_worker_assist",
            notice_language=payload.preferred_language,
            status="granted",
        )
    )
    db.commit()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="assisted_register_patient",
        resource_type="patient_profile",
        resource_id=pat.id,
        patient_id=pat.id,
        reason="ASHA assisted patient registration with consent",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return PatientSummaryOut(
        id=pat.id,
        user_id=pat.user_id,
        full_name=pat_user.full_name,
        district=pat.district,
        state=pat.state,
        age_years=pat.age_years,
        sex=pat.sex,
        blood_group=pat.blood_group,
    )


@router.patch("/{patient_id}/profile", response_model=PatientSummaryOut)
def patch_patient_profile(
    patient_id: str,
    payload: PatientProfilePatchIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    pat = verify_patient_access(db, actor, patient_id, action="update_patient_profile", request=request)
    for field in ("age_years", "sex", "blood_group", "district", "state", "village_or_town"):
        val = getattr(payload, field)
        if val is not None:
            setattr(pat, field, val)
    if payload.chronic_conditions is not None:
        pat.chronic_conditions_enc = crypto_service.encrypt_str(payload.chronic_conditions)
    db.commit()
    u = db.query(User).filter(User.id == pat.user_id).first()
    return PatientSummaryOut(
        id=pat.id,
        user_id=pat.user_id,
        full_name=u.full_name if u else "Unknown",
        district=pat.district,
        state=pat.state,
        age_years=pat.age_years,
        sex=pat.sex,
        blood_group=pat.blood_group,
    )


@router.get("/{patient_id}/records", response_model=list[HealthRecordOut])
def list_records(
    patient_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="read_health_records", request=request)
    rows = (
        db.query(HealthRecord)
        .filter(HealthRecord.patient_id == patient_id, HealthRecord.is_deleted.is_(False))
        .order_by(HealthRecord.recorded_date.desc())
        .all()
    )
    return [
        HealthRecordOut(
            id=r.id,
            patient_id=r.patient_id,
            record_type=r.record_type,
            title=r.title,
            summary=crypto_service.decrypt_str(r.summary_enc) or "",
            clinical_notes=crypto_service.decrypt_str(r.clinical_notes_enc),
            recorded_date=r.recorded_date,
            source_facility=r.source_facility,
        )
        for r in rows
    ]


@router.post("/{patient_id}/records", response_model=HealthRecordOut, status_code=201)
def create_record(
    patient_id: str,
    payload: HealthRecordIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="create_health_record", request=request)
    rec = HealthRecord(
        patient_id=patient_id,
        created_by_user_id=actor.id,
        record_type=payload.record_type,
        title=payload.title,
        summary_enc=crypto_service.encrypt_str(payload.summary) or "",
        clinical_notes_enc=crypto_service.encrypt_str(payload.clinical_notes),
        recorded_date=payload.recorded_date,
        source_facility=payload.source_facility,
    )
    db.add(rec)
    db.commit()
    return HealthRecordOut(
        id=rec.id,
        patient_id=rec.patient_id,
        record_type=rec.record_type,
        title=rec.title,
        summary=payload.summary,
        clinical_notes=payload.clinical_notes,
        recorded_date=rec.recorded_date,
        source_facility=rec.source_facility,
    )


@router.delete("/{patient_id}/records/{record_id}", status_code=204)
def delete_record(
    patient_id: str,
    record_id: str,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="delete_health_record", request=request)
    rec = (
        db.query(HealthRecord)
        .filter(HealthRecord.id == record_id, HealthRecord.patient_id == patient_id, HealthRecord.is_deleted.is_(False))
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Record not found")
    rec.is_deleted = True
    rec.deleted_at = datetime.now(timezone.utc)
    db.commit()


@router.get("/{patient_id}/allergies", response_model=list[AllergyOut])
def list_allergies(
    patient_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="read_allergies", request=request)
    rows = (
        db.query(Allergy)
        .filter(Allergy.patient_id == patient_id, Allergy.is_deleted.is_(False))
        .all()
    )
    return [
        AllergyOut(
            id=a.id,
            patient_id=a.patient_id,
            allergen=crypto_service.decrypt_str(a.allergen_enc) or "",
            reaction=crypto_service.decrypt_str(a.reaction_enc),
            severity=a.severity,
            verified_by_doctor=a.verified_by_doctor,
        )
        for a in rows
    ]


@router.post("/{patient_id}/allergies", response_model=AllergyOut, status_code=201)
def create_allergy(
    patient_id: str,
    payload: AllergyIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="create_allergy", request=request)
    row = Allergy(
        patient_id=patient_id,
        recorded_by_user_id=actor.id,
        allergen_enc=crypto_service.encrypt_str(payload.allergen) or "",
        reaction_enc=crypto_service.encrypt_str(payload.reaction),
        severity=payload.severity,
        verified_by_doctor=(actor.role == "doctor"),
    )
    db.add(row)
    db.commit()
    return AllergyOut(
        id=row.id,
        patient_id=row.patient_id,
        allergen=payload.allergen,
        reaction=payload.reaction,
        severity=row.severity,
        verified_by_doctor=row.verified_by_doctor,
    )


@router.get("/{patient_id}/prescriptions", response_model=list[PrescriptionOut])
def list_prescriptions(
    patient_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="read_prescriptions", request=request)
    rows = (
        db.query(Prescription)
        .filter(Prescription.patient_id == patient_id, Prescription.is_deleted.is_(False))
        .order_by(Prescription.start_date.desc())
        .all()
    )
    return [
        PrescriptionOut(
            id=p.id,
            patient_id=p.patient_id,
            doctor_id=p.doctor_id,
            medication_name=crypto_service.decrypt_str(p.medication_name_enc) or "",
            dosage=crypto_service.decrypt_str(p.dosage_enc) or "",
            frequency_code=p.frequency_code,
            schedule_times=p.schedule_times,
            duration_days=p.duration_days,
            instructions=crypto_service.decrypt_str(p.instructions_enc),
            start_date=p.start_date,
            end_date=p.end_date,
            status=p.status,
        )
        for p in rows
    ]


@router.post("/{patient_id}/prescriptions", response_model=PrescriptionOut, status_code=201)
def create_prescription(
    patient_id: str,
    payload: PrescriptionIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="create_prescription", request=request)
    doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == actor.id).first()
    if not doc or not doc.is_verified_doctor:
        raise HTTPException(status_code=403, detail="Verified doctor profile required")

    rx = Prescription(
        patient_id=patient_id,
        doctor_id=doc.id,
        medication_name_enc=crypto_service.encrypt_str(payload.medication_name) or "",
        dosage_enc=crypto_service.encrypt_str(payload.dosage) or "",
        frequency_code=payload.frequency_code,
        schedule_times=payload.schedule_times,
        duration_days=payload.duration_days,
        instructions_enc=crypto_service.encrypt_str(payload.instructions),
        start_date=payload.start_date,
        end_date=payload.end_date,
        status="active",
    )
    db.add(rx)
    db.commit()
    return PrescriptionOut(
        id=rx.id,
        patient_id=rx.patient_id,
        doctor_id=rx.doctor_id,
        medication_name=payload.medication_name,
        dosage=payload.dosage,
        frequency_code=rx.frequency_code,
        schedule_times=rx.schedule_times,
        duration_days=rx.duration_days,
        instructions=payload.instructions,
        start_date=rx.start_date,
        end_date=rx.end_date,
        status=rx.status,
    )


@router.get("/{patient_id}/consultations", response_model=list[ConsultationOut])
def list_consultations(
    patient_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="read_consultations", request=request)
    rows = (
        db.query(Consultation)
        .filter(Consultation.patient_id == patient_id, Consultation.is_deleted.is_(False))
        .order_by(Consultation.consulted_at.desc())
        .all()
    )
    return [
        ConsultationOut(
            id=c.id,
            patient_id=c.patient_id,
            doctor_id=c.doctor_id,
            consultation_mode=c.consultation_mode,
            chief_complaint=crypto_service.decrypt_str(c.chief_complaint_enc) or "",
            clinical_notes=crypto_service.decrypt_str(c.clinical_notes_enc) or "",
            assessment=crypto_service.decrypt_str(c.assessment_enc),
            follow_up_date=c.follow_up_date,
            follow_up_instructions=crypto_service.decrypt_str(c.follow_up_instructions_enc),
            consulted_at=c.consulted_at,
        )
        for c in rows
    ]


@router.post("/{patient_id}/consultations", response_model=ConsultationOut, status_code=201)
def create_consultation(
    patient_id: str,
    payload: ConsultationIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="create_consultation", request=request)
    doc = db.query(DoctorProfile).filter(DoctorProfile.user_id == actor.id).first()
    if not doc or not doc.is_verified_doctor:
        raise HTTPException(status_code=403, detail="Verified doctor profile required")

    row = Consultation(
        patient_id=patient_id,
        doctor_id=doc.id,
        consultation_mode=payload.consultation_mode,
        chief_complaint_enc=crypto_service.encrypt_str(payload.chief_complaint) or "",
        clinical_notes_enc=crypto_service.encrypt_str(payload.clinical_notes) or "",
        assessment_enc=crypto_service.encrypt_str(payload.assessment),
        follow_up_date=payload.follow_up_date,
        follow_up_instructions_enc=crypto_service.encrypt_str(payload.follow_up_instructions),
    )
    db.add(row)
    db.commit()
    return ConsultationOut(
        id=row.id,
        patient_id=row.patient_id,
        doctor_id=row.doctor_id,
        consultation_mode=row.consultation_mode,
        chief_complaint=payload.chief_complaint,
        clinical_notes=payload.clinical_notes,
        assessment=payload.assessment,
        follow_up_date=row.follow_up_date,
        follow_up_instructions=payload.follow_up_instructions,
        consulted_at=row.consulted_at,
    )


@router.get("/{patient_id}/emergency-contacts", response_model=list[EmergencyContactOut])
def list_emergency_contacts(
    patient_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="read_emergency_contacts", request=request)
    rows = (
        db.query(EmergencyContact)
        .filter(EmergencyContact.patient_id == patient_id)
        .order_by(EmergencyContact.priority_order.asc())
        .all()
    )
    return [
        EmergencyContactOut(
            id=ec.id,
            patient_id=ec.patient_id,
            contact_name=crypto_service.decrypt_str(ec.contact_name_enc) or "",
            relationship=ec.relationship,
            phone=crypto_service.decrypt_str(ec.phone_enc) or "",
            priority_order=ec.priority_order,
        )
        for ec in rows
    ]


@router.post("/{patient_id}/emergency-contacts", response_model=EmergencyContactOut, status_code=201)
def create_emergency_contact(
    patient_id: str,
    payload: EmergencyContactIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="create_emergency_contact", request=request)
    row = EmergencyContact(
        patient_id=patient_id,
        contact_name_enc=crypto_service.encrypt_str(payload.contact_name) or "",
        relationship=payload.relationship,
        phone_enc=crypto_service.encrypt_str(payload.phone) or "",
        priority_order=payload.priority_order,
    )
    db.add(row)
    db.commit()
    return EmergencyContactOut(
        id=row.id,
        patient_id=row.patient_id,
        contact_name=payload.contact_name,
        relationship=row.relationship,
        phone=payload.phone,
        priority_order=row.priority_order,
    )


@router.delete("/{patient_id}/emergency-contacts/{contact_id}", status_code=204)
def delete_emergency_contact(
    patient_id: str,
    contact_id: str,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient")),
    db: Session = Depends(get_db),
):
    verify_patient_access(db, actor, patient_id, action="delete_emergency_contact", request=request)
    row = (
        db.query(EmergencyContact)
        .filter(EmergencyContact.id == contact_id, EmergencyContact.patient_id == patient_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Emergency contact not found")
    db.delete(row)
    db.commit()
