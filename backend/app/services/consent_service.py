from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.db.models import CaregiverLink, ConsentRecord, PatientProfile, User

# NEEDS_REVIEW: Non-English DPDP consent notices require legal & native speaker review before production.
DPDP_NOTICES: dict[str, dict] = {
    "en-IN": {
        "version": "2026.1",
        "title": "Plain-Language Privacy & Consent Notice (DPDP Support)",
        "summary": "We collect only the health details you choose to save (records, vitals, reports). Doctors and caregivers can view your data ONLY if you grant time-limited consent, and you can withdraw consent, export, or erase your data anytime. Designed to support DPDP Act 2023 principles; needs legal review before production.",
        "grievance_contact": "grievance-demo@gramhealth.example",
    },
    "hi-IN": {
        "version": "2026.1",
        "title": "सरल भाषा गोपनीयता और सहमति सूचना",  # NEEDS_REVIEW
        "summary": "हम केवल वही स्वास्थ्य विवरण सहेजते हैं जिन्हें आप सहेजना चुनते हैं। डॉक्टर और देखभालकर्ता आपका डेटा केवल आपकी समय-सीमित सहमति से ही देख सकते हैं, और आप कभी भी सहमति वापस ले सकते हैं, डेटा डाउनलोड कर सकते हैं या खाता हटा सकते हैं।",  # NEEDS_REVIEW
        "grievance_contact": "grievance-demo@gramhealth.example",
    },
    "kn-IN": {
        "version": "2026.1",
        "title": "ಸರಳ ಭಾಷೆ ಗೌಪ್ಯತೆ ಮತ್ತು ಒಪ್ಪಿಗೆ ಸೂಚನೆ",  # NEEDS_REVIEW
        "summary": "ನೀವು ಉಳಿಸಲು ಆಯ್ಕೆ ಮಾಡಿದ ಆರೋಗ್ಯ ವಿವರಗಳನ್ನು ಮಾತ್ರ ನಾವು ಸಂಗ್ರಹಿಸುತ್ತೇವೆ. ನಿಮ್ಮ ಸಮಯ-ಸೀಮಿತ ಒಪ್ಪಿಗೆಯಿಂದ ಮಾತ್ರ ವೈದ್ಯರು ಮತ್ತು ಆರೈಕೆದಾರರು ನಿಮ್ಮ ಡೇಟಾವನ್ನು ನೋಡಬಹುದು.",  # NEEDS_REVIEW
        "grievance_contact": "grievance-demo@gramhealth.example",
    },
    "ta-IN": {
        "version": "2026.1",
        "title": "எளிய மொழி தனியுரிமை மற்றும் ஒப்புதல் அறிவிப்பு",  # NEEDS_REVIEW
        "summary": "நீங்கள் சேமிக்க விரும்பும் சுகாதார விவரங்களை மட்டுமே நாங்கள் சேமிக்கிறோம். உங்கள் நேர-வரையறுக்கப்பட்ட ஒப்புதலுடன் மட்டுமே மருத்துவர்களும் பராமரிப்பாளர்களும் உங்கள் தரவைப் பார்க்க முடியும்.",  # NEEDS_REVIEW
        "grievance_contact": "grievance-demo@gramhealth.example",
    },
    "te-IN": {
        "version": "2026.1",
        "title": "సరళ భాష గోప్యత మరియు సమ్మతి నోటీసు",  # NEEDS_REVIEW
        "summary": "మీరు సేవ్ చేయాలనుకునే ఆరోగ్య వివరాలను మాత్రమే మేము సేకరిస్తాము. మీ సమయ-పరిమిత సమ్మతితో మాత్రమే వైద్యులు మరియు సంరక్షకులు మీ డేటాను చూడగలరు.",  # NEEDS_REVIEW
        "grievance_contact": "grievance-demo@gramhealth.example",
    },
    "ml-IN": {
        "version": "2026.1",
        "title": "ലളിതമായ സ്വകാര്യതാ സമ്മത അറിയിപ്പ്",  # NEEDS_REVIEW
        "summary": "നിങ്ങൾ സംരക്ഷിക്കാൻ തിരഞ്ഞെടുക്കുന്ന ആരോഗ്യ വിവരങ്ങൾ മാത്രമേ ഞങ്ങൾ ശേഖരിക്കൂ. നിങ്ങളുടെ സമയപരിധിയുള്ള സമ്മതത്തോടെ മാത്രമേ ഡോക്ടർമാർക്കും പരിചാരകർക്കും നിങ്ങളുടെ ഡാറ്റ കാണാൻ കഴിയൂ.",  # NEEDS_REVIEW
        "grievance_contact": "grievance-demo@gramhealth.example",
    },
}


def get_notice(lang: str) -> dict:
    return DPDP_NOTICES.get(lang, DPDP_NOTICES["en-IN"])


def resolve_recipient(db: Session, *, user_id: str | None, email: str | None, phone: str | None) -> User | None:
    if user_id:
        return db.query(User).filter(User.id == user_id, User.is_deleted.is_(False)).first()
    if email:
        return db.query(User).filter(User.email == email.strip().lower(), User.is_deleted.is_(False)).first()
    if phone:
        ph = crypto_service.hash_identifier(phone)
        return db.query(User).filter(User.phone_hash == ph, User.is_deleted.is_(False)).first()
    return None


def grant_consent(db: Session, *, actor: User, patient: PatientProfile, payload, client_ip: str | None) -> ConsentRecord:
    recipient = resolve_recipient(
        db,
        user_id=payload.recipient_user_id,
        email=payload.recipient_email,
        phone=payload.recipient_phone,
    )
    if (payload.recipient_user_id or payload.recipient_email or payload.recipient_phone) and not recipient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipient user not found")

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=payload.expires_in_days)
    consent = ConsentRecord(
        patient_id=patient.id,
        granted_by_user_id=actor.id,
        recipient_user_id=recipient.id if recipient else None,
        purpose=payload.purpose,
        scope=payload.scope,
        notice_version="2026.1",
        notice_language=payload.notice_language,
        status="granted",
        granted_at=now,
        expires_at=expires_at,
    )
    db.add(consent)
    db.commit()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="grant_consent",
        resource_type="consent_record",
        resource_id=consent.id,
        patient_id=patient.id,
        reason=f"Granted {payload.purpose}",
        outcome="allowed",
        client_ip=client_ip,
    )
    return consent


def revoke_consent(db: Session, *, actor: User, consent_id: str, reason: str, client_ip: str | None) -> ConsentRecord:
    consent = db.query(ConsentRecord).filter(ConsentRecord.id == consent_id).first()
    if not consent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consent record not found")

    patient = db.query(PatientProfile).filter(PatientProfile.id == consent.patient_id).first()
    if not patient or (patient.user_id != actor.id and consent.granted_by_user_id != actor.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the patient/grantor can revoke consent")

    now = datetime.now(timezone.utc)
    consent.status = "revoked"
    consent.revoked_at = now
    consent.revocation_reason = reason[:255]

    # Immediately revoke any linked CaregiverLink
    db.query(CaregiverLink).filter(
        CaregiverLink.consent_id == consent.id,
        CaregiverLink.status == "active",
    ).update({"status": "revoked", "revoked_at": now})

    db.commit()
    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="revoke_consent",
        resource_type="consent_record",
        resource_id=consent.id,
        patient_id=consent.patient_id,
        reason=reason,
        outcome="allowed",
        client_ip=client_ip,
    )
    return consent
