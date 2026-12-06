import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.config import get_settings
from app.core.crypto import crypto_service
from app.core.logging import get_logger
from app.core.security import (
    create_access_token,
    hash_secret,
    verify_secret,
    verify_totp_code,
)
from app.db.models import (
    ConsentRecord,
    DoctorProfile,
    HealthWorkerProfile,
    OtpCode,
    PatientProfile,
    RefreshToken,
    User,
)

logger = get_logger("auth_service")


def normalize_phone(phone: str) -> str:
    """Normalize common Indian mobile inputs (10-digit, 0-prefix, 91-prefix, spaces) to +91XXXXXXXXXX."""
    stripped = re.sub(r"[\s\-()]+", "", phone.strip())
    digits = re.sub(r"\D", "", stripped)
    if len(digits) == 10 and digits[0] in "6789":
        return f"+91{digits}"
    if len(digits) == 11 and digits.startswith("0") and digits[1] in "6789":
        return f"+91{digits[1:]}"
    if len(digits) == 12 and digits.startswith("91") and digits[2] in "6789":
        return f"+{digits}"
    return stripped


def phone_lookup_hashes(phone: str) -> list[str]:
    """Return all plausible lookup hashes (canonical + raw + 10-digit bare) for a phone input."""
    stripped = re.sub(r"[\s\-()]+", "", phone.strip())
    canonical = normalize_phone(phone)
    candidates = {phone.strip(), stripped, canonical}
    digits = re.sub(r"\D", "", canonical)
    if len(digits) == 12 and digits.startswith("91"):
        candidates.add(digits[2:])
    return [crypto_service.hash_identifier(c) for c in candidates if c]


def _send_sms_otp(phone: str, code: str, purpose: str) -> bool:
    settings = get_settings()
    if settings.SMS_PROVIDER == "demo":
        # Deliberately print demo OTP to server log clearly labelled DEMO ONLY (no PHI logged)
        print(f"[DEMO OTP] purpose={purpose} phone_last4={phone[-4:]} code={code}")
        logger.info("Demo OTP generated", extra={"extra_fields": {"purpose": purpose, "sms_provider": "demo"}})
        return True
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=f"SMS_PROVIDER={settings.SMS_PROVIDER} adapter not configured",
    )


def request_otp(db: Session, phone: str, purpose: str) -> dict:
    settings = get_settings()
    canonical_phone = normalize_phone(phone)
    phone_hash = crypto_service.hash_identifier(canonical_phone)
    code = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)

    otp_row = OtpCode(
        phone_hash=phone_hash,
        purpose=purpose,
        code_hash=hash_secret(code),
        attempts=0,
        expires_at=expires_at,
    )
    db.add(otp_row)
    db.commit()
    _send_sms_otp(canonical_phone, code, purpose)
    return {
        "sent": True,
        "demo_mode": settings.SMS_PROVIDER == "demo",
        "expires_in_seconds": settings.OTP_EXPIRE_MINUTES * 60,
    }


def consume_otp(db: Session, phone: str, otp: str, purpose: str) -> None:
    hashes = phone_lookup_hashes(phone)
    now = datetime.now(timezone.utc)
    record = (
        db.query(OtpCode)
        .filter(
            OtpCode.phone_hash.in_(hashes),
            OtpCode.purpose == purpose,
            OtpCode.consumed_at.is_(None),
        )
        .order_by(OtpCode.created_at.desc())
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="OTP not found or already used")

    exp = record.expires_at.replace(tzinfo=timezone.utc) if record.expires_at.tzinfo is None else record.expires_at
    if exp < now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="OTP expired")

    if record.attempts >= 5:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Max OTP attempts exceeded")

    if not verify_secret(record.code_hash, otp):
        record.attempts += 1
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid OTP")

    record.consumed_at = now
    db.commit()


def issue_token_pair(db: Session, user: User, family_id: str | None = None) -> tuple[str, str]:
    settings = get_settings()
    access = create_access_token(user.id, user.role)
    raw_refresh = secrets.token_urlsafe(48)
    fam = family_id or str(uuid.uuid4())
    rt = RefreshToken(
        user_id=user.id,
        token_hash=crypto_service.sha256_hex(raw_refresh),
        family_id=fam,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_EXPIRE_DAYS),
    )
    user.last_login_at = datetime.now(timezone.utc)
    db.add(rt)
    db.commit()
    return access, raw_refresh


def rotate_refresh_token(db: Session, raw_refresh: str) -> tuple[User, str, str]:
    token_hash = crypto_service.sha256_hex(raw_refresh)
    rt = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    if not rt:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    now = datetime.now(timezone.utc)
    if rt.revoked_at is not None:
        # Token reuse detected: revoke entire family
        db.query(RefreshToken).filter(
            RefreshToken.family_id == rt.family_id,
            RefreshToken.revoked_at.is_(None),
        ).update({"revoked_at": now})
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token reuse detected")

    exp = rt.expires_at.replace(tzinfo=timezone.utc) if rt.expires_at.tzinfo is None else rt.expires_at
    if exp < now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired")

    user = db.query(User).filter(User.id == rt.user_id, User.is_deleted.is_(False), User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User unavailable")

    new_access, new_refresh = issue_token_pair(db, user, family_id=rt.family_id)
    new_rt = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == crypto_service.sha256_hex(new_refresh))
        .first()
    )
    rt.revoked_at = now
    rt.replaced_by_token_id = new_rt.id if new_rt else None
    db.commit()
    return user, new_access, new_refresh


def revoke_refresh_family(db: Session, raw_refresh: str | None) -> None:
    if not raw_refresh:
        return
    token_hash = crypto_service.sha256_hex(raw_refresh)
    rt = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    if rt:
        now = datetime.now(timezone.utc)
        db.query(RefreshToken).filter(
            RefreshToken.family_id == rt.family_id,
            RefreshToken.revoked_at.is_(None),
        ).update({"revoked_at": now})
        db.commit()


def authenticate_staff(db: Session, email: str, password: str, totp_code: str | None) -> User:
    user = (
        db.query(User)
        .filter(User.email == email.strip().lower(), User.is_deleted.is_(False))
        .first()
    )
    if not user or not user.password_hash or not verify_secret(user.password_hash, password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if user.role not in ("doctor", "admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Staff account required")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    if user.totp_enabled:
        if not totp_code or not user.totp_secret_enc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="TOTP code required")
        secret = crypto_service.decrypt_str(user.totp_secret_enc)
        if not secret or not verify_totp_code(secret, totp_code):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid TOTP code")
    return user


def authenticate_phone_user(db: Session, phone: str, password: str) -> User:
    hashes = phone_lookup_hashes(phone)
    user = (
        db.query(User)
        .filter(User.phone_hash.in_(hashes), User.is_deleted.is_(False))
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No account found for this mobile number. Please register first or use a demo account.",
        )
    if not user.password_hash or not verify_secret(user.password_hash, password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect PIN or password")
    if user.role not in ("patient", "caregiver", "health_worker"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid role for phone login")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    return user


def register_patient_or_caregiver(db: Session, payload, client_ip: str | None) -> User:
    if not payload.dpdp_consent_accepted:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="DPDP consent must be accepted")
    if payload.is_minor and not payload.guardian_phone:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Guardian phone required for minor")

    if payload.otp:
        consume_otp(db, payload.phone, payload.otp, "register")
    elif not payload.password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="PIN or password is required")

    canonical_phone = normalize_phone(payload.phone)
    lookup_hashes = phone_lookup_hashes(payload.phone)
    if db.query(User).filter(User.phone_hash.in_(lookup_hashes)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone already registered")

    phone_hash = crypto_service.hash_identifier(canonical_phone)
    user = User(
        role=payload.role,
        phone_hash=phone_hash,
        phone_enc=crypto_service.encrypt_str(canonical_phone),
        password_hash=hash_secret(payload.password) if payload.password else None,
        full_name=payload.full_name,
        preferred_language=payload.preferred_language,
        is_verified=True,
        is_active=True,
    )
    db.add(user)
    db.flush()

    if payload.role == "patient":
        profile = PatientProfile(
            user_id=user.id,
            district=payload.district,
            state=payload.state,
            age_years=payload.age_years,
            sex=payload.sex,
            is_minor=payload.is_minor,
        )
        db.add(profile)
        db.flush()
        consent = ConsentRecord(
            patient_id=profile.id,
            granted_by_user_id=user.id,
            purpose="platform_core_phi",
            notice_language=payload.preferred_language,
            status="granted",
        )
        db.add(consent)

    db.commit()
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="register",
        resource_type="user",
        resource_id=user.id,
        reason="Self-registration with DPDP consent",
        outcome="allowed",
        client_ip=client_ip,
    )
    return user


def register_staff(db: Session, payload, client_ip: str | None) -> User:
    if payload.role == "doctor":
        if not payload.email or not payload.password or not payload.registration_number:
            raise HTTPException(status_code=400, detail="Doctor requires email, password, and registration_number")
        email_norm = payload.email.strip().lower()
        if db.query(User).filter(User.email == email_norm).first():
            raise HTTPException(status_code=409, detail="Email already registered")
        user = User(
            role="doctor",
            email=email_norm,
            password_hash=hash_secret(payload.password),
            full_name=payload.full_name,
            preferred_language=payload.preferred_language,
            is_verified=False,
            is_active=True,
        )
        db.add(user)
        db.flush()
        db.add(
            DoctorProfile(
                user_id=user.id,
                registration_number=payload.registration_number,
                medical_council=payload.medical_council or "State Medical Council",
                specialization=payload.specialization or "General Medicine",
                languages_spoken=[payload.preferred_language],
                is_verified_doctor=False,
            )
        )
    else:
        if not payload.phone:
            raise HTTPException(status_code=400, detail="Health worker requires phone")
        phone_hash = crypto_service.hash_identifier(payload.phone)
        if db.query(User).filter(User.phone_hash == phone_hash).first():
            raise HTTPException(status_code=409, detail="Phone already registered")
        user = User(
            role="health_worker",
            phone_hash=phone_hash,
            phone_enc=crypto_service.encrypt_str(payload.phone),
            full_name=payload.full_name,
            preferred_language=payload.preferred_language,
            is_verified=False,
            is_active=True,
        )
        db.add(user)
        db.flush()
        db.add(
            HealthWorkerProfile(
                user_id=user.id,
                worker_type=payload.worker_type,
                assigned_district=payload.district,
                is_verified=False,
            )
        )

    db.commit()
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="staff_register",
        resource_type="user",
        resource_id=user.id,
        reason="Staff registration pending admin verification",
        outcome="allowed",
        client_ip=client_ip,
    )
    return user
