from datetime import datetime, timezone
from fpdf import FPDF
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.db.models import (
    Allergy,
    AuditLog,
    CaregiverLink,
    ConsentRecord,
    Consultation,
    EmergencyContact,
    HealthMeasurement,
    HealthRecord,
    PatientProfile,
    Prescription,
    RefreshToken,
    User,
)


def build_patient_export_dict(db: Session, user: User, patient: PatientProfile) -> dict:
    records = (
        db.query(HealthRecord)
        .filter(HealthRecord.patient_id == patient.id, HealthRecord.is_deleted.is_(False))
        .all()
    )
    allergies = (
        db.query(Allergy)
        .filter(Allergy.patient_id == patient.id, Allergy.is_deleted.is_(False))
        .all()
    )
    prescriptions = (
        db.query(Prescription)
        .filter(Prescription.patient_id == patient.id, Prescription.is_deleted.is_(False))
        .all()
    )
    consultations = (
        db.query(Consultation)
        .filter(Consultation.patient_id == patient.id, Consultation.is_deleted.is_(False))
        .all()
    )
    contacts = db.query(EmergencyContact).filter(EmergencyContact.patient_id == patient.id).all()
    consents = db.query(ConsentRecord).filter(ConsentRecord.patient_id == patient.id).all()
    audits = (
        db.query(AuditLog)
        .filter(AuditLog.patient_id == patient.id)
        .order_by(AuditLog.occurred_at.desc())
        .limit(100)
        .all()
    )

    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "notice": "DPDP Act 2023 Data Principal Export (needs legal review before production).",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "phone": crypto_service.decrypt_str(user.phone_enc),
            "preferred_language": user.preferred_language,
        },
        "profile": {
            "id": patient.id,
            "district": patient.district,
            "state": patient.state,
            "age_years": patient.age_years,
            "sex": patient.sex,
            "blood_group": patient.blood_group,
            "chronic_conditions": crypto_service.decrypt_str(patient.chronic_conditions_enc),
            "nominee_name": crypto_service.decrypt_str(patient.nominee_name_enc),
            "nominee_contact": crypto_service.decrypt_str(patient.nominee_contact_enc),
        },
        "health_records": [
            {
                "id": r.id,
                "type": r.record_type,
                "title": r.title,
                "summary": crypto_service.decrypt_str(r.summary_enc),
                "recorded_date": r.recorded_date.isoformat(),
            }
            for r in records
        ],
        "allergies": [
            {
                "id": a.id,
                "allergen": crypto_service.decrypt_str(a.allergen_enc),
                "reaction": crypto_service.decrypt_str(a.reaction_enc),
                "severity": a.severity,
            }
            for a in allergies
        ],
        "prescriptions": [
            {
                "id": p.id,
                "medication": crypto_service.decrypt_str(p.medication_name_enc),
                "dosage": crypto_service.decrypt_str(p.dosage_enc),
                "frequency": p.frequency_code,
                "start_date": p.start_date.isoformat(),
                "end_date": p.end_date.isoformat(),
            }
            for p in prescriptions
        ],
        "consultations": [
            {
                "id": c.id,
                "mode": c.consultation_mode,
                "chief_complaint": crypto_service.decrypt_str(c.chief_complaint_enc),
                "consulted_at": c.consulted_at.isoformat(),
            }
            for c in consultations
        ],
        "emergency_contacts": [
            {
                "id": ec.id,
                "name": crypto_service.decrypt_str(ec.contact_name_enc),
                "relationship": ec.relationship,
                "phone": crypto_service.decrypt_str(ec.phone_enc),
            }
            for ec in contacts
        ],
        "consents": [
            {
                "id": c.id,
                "purpose": c.purpose,
                "status": c.status,
                "granted_at": c.granted_at.isoformat(),
                "expires_at": c.expires_at.isoformat() if c.expires_at else None,
            }
            for c in consents
        ],
        "access_audit_log": [
            {
                "actor_role": a.actor_role,
                "action": a.action,
                "outcome": a.outcome,
                "reason": a.reason,
                "occurred_at": a.occurred_at.isoformat(),
            }
            for a in audits
        ],
    }


def render_export_pdf(export_dict: dict) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "GRAMHEALTH AI - Personal Health Data Export", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, f"Exported: {export_dict['exported_at']}", ln=True)
    pdf.cell(0, 7, f"Name: {export_dict['user']['full_name']} | District: {export_dict['profile']['district']}", ln=True)
    pdf.ln(4)

    for section in ("health_records", "allergies", "prescriptions"):
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, section.replace("_", " ").title(), ln=True)
        pdf.set_font("Helvetica", "", 10)
        items = export_dict.get(section, [])
        if not items:
            pdf.cell(0, 6, "  (none)", ln=True)
        for item in items:
            line = " | ".join(f"{k}: {v}" for k, v in item.items() if k != "id" and v is not None)
            safe_line = line.encode("latin-1", "replace").decode("latin-1")
            pdf.multi_cell(0, 6, f"  - {safe_line}")
        pdf.ln(2)

    return bytes(pdf.output())


def erase_patient_account(db: Session, *, user: User, patient: PatientProfile | None, client_ip: str | None) -> None:
    now = datetime.now(timezone.utc)
    if patient:
        db.query(HealthRecord).filter(HealthRecord.patient_id == patient.id).update(
            {"is_deleted": True, "deleted_at": now, "summary_enc": "[ERASED]", "clinical_notes_enc": None}
        )
        db.query(Allergy).filter(Allergy.patient_id == patient.id).update(
            {"is_deleted": True, "deleted_at": now, "allergen_enc": "[ERASED]", "reaction_enc": None}
        )
        db.query(HealthMeasurement).filter(HealthMeasurement.patient_id == patient.id).update(
            {"is_deleted": True, "deleted_at": now, "notes_enc": None}
        )
        db.query(EmergencyContact).filter(EmergencyContact.patient_id == patient.id).delete()
        db.query(ConsentRecord).filter(ConsentRecord.patient_id == patient.id).update(
            {"status": "revoked", "revoked_at": now, "revocation_reason": "Account erased by data principal"}
        )
        db.query(CaregiverLink).filter(CaregiverLink.patient_id == patient.id).update(
            {"status": "revoked", "revoked_at": now}
        )
        patient.is_deleted = True
        patient.deleted_at = now
        patient.nominee_name_enc = None
        patient.nominee_contact_enc = None
        patient.chronic_conditions_enc = None

    db.query(RefreshToken).filter(RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)).update(
        {"revoked_at": now}
    )
    user.is_deleted = True
    user.deleted_at = now
    user.is_active = False
    user.phone_hash = None
    user.phone_enc = None
    user.email = None
    user.full_name = "Erased User"
    db.commit()

    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="dpdp_erase_account",
        resource_type="user",
        resource_id=user.id,
        patient_id=patient.id if patient else None,
        reason="Data principal requested account & PHI erasure",
        outcome="allowed",
        client_ip=client_ip,
    )
