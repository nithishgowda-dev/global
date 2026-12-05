from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
import pyotp
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.config import get_settings
from app.core.crypto import crypto_service
from app.core.rbac import get_current_user, require_csrf_if_cookie, require_roles
from app.core.security import (
    check_rate_limit,
    clear_auth_cookies,
    generate_totp_secret,
    set_auth_cookies,
    verify_totp_code,
)
from app.db.models import PatientProfile, User
from app.db.session import get_db
from app.schemas.auth import (
    AuthSessionOut,
    OtpRequestIn,
    OtpVerifyIn,
    PatientRegisterIn,
    PhoneLoginIn,
    StaffLoginIn,
    StaffRegisterIn,
    TotpSetupOut,
    TotpVerifyIn,
    UserOut,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


def _user_out(db: Session, user: User) -> UserOut:
    pat_id = None
    if user.role == "patient":
        pat = db.query(PatientProfile).filter(PatientProfile.user_id == user.id).first()
        pat_id = pat.id if pat else None
    return UserOut(
        id=user.id,
        role=user.role,
        full_name=user.full_name,
        preferred_language=user.preferred_language,
        is_verified=user.is_verified,
        is_active=user.is_active,
        totp_enabled=user.totp_enabled,
        shared_device_mode=user.shared_device_mode,
        patient_profile_id=pat_id,
    )


@router.post("/otp/request")
def request_otp(payload: OtpRequestIn, request: Request, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"otp_req:{ip}", limit=10, window_seconds=60)
    return auth_service.request_otp(db, payload.phone, payload.purpose)


@router.post("/otp/verify", response_model=AuthSessionOut)
def verify_otp(payload: OtpVerifyIn, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"otp_ver:{ip}", limit=10, window_seconds=60)
    auth_service.consume_otp(db, payload.phone, payload.otp, payload.purpose)

    phone_hash = crypto_service.hash_identifier(payload.phone)
    user = db.query(User).filter(User.phone_hash == phone_hash, User.is_deleted.is_(False)).first()
    if not user or user.role not in ("patient", "caregiver", "health_worker"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account not found for phone OTP")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")

    access, refresh = auth_service.issue_token_pair(db, user)
    csrf = set_auth_cookies(response, access, refresh)
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="login_otp",
        resource_type="session",
        reason="Phone OTP login",
        outcome="allowed",
        client_ip=ip,
    )
    return AuthSessionOut(
        user=_user_out(db, user),
        csrf_token=csrf,
        demo_mode=get_settings().SMS_PROVIDER == "demo",
    )


@router.post("/register/patient", response_model=AuthSessionOut, status_code=201)
def register_patient(payload: PatientRegisterIn, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"reg:{ip}", limit=10, window_seconds=60)
    user = auth_service.register_patient_or_caregiver(db, payload, ip)
    access, refresh = auth_service.issue_token_pair(db, user)
    csrf = set_auth_cookies(response, access, refresh)
    return AuthSessionOut(
        user=_user_out(db, user),
        csrf_token=csrf,
        demo_mode=get_settings().SMS_PROVIDER == "demo",
    )


@router.post("/register/staff", response_model=UserOut, status_code=201)
def register_staff(payload: StaffRegisterIn, request: Request, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"reg_staff:{ip}", limit=10, window_seconds=60)
    user = auth_service.register_staff(db, payload, ip)
    return _user_out(db, user)


@router.post("/login/phone", response_model=AuthSessionOut)
def phone_password_login(payload: PhoneLoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"login_phone:{ip}", limit=15, window_seconds=60)
    user = auth_service.authenticate_phone_user(db, payload.phone, payload.password)
    access, refresh = auth_service.issue_token_pair(db, user)
    csrf = set_auth_cookies(response, access, refresh)
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="login_phone_pin",
        resource_type="session",
        reason="Phone + PIN login",
        outcome="allowed",
        client_ip=ip,
    )
    return AuthSessionOut(
        user=_user_out(db, user),
        csrf_token=csrf,
        demo_mode=get_settings().LLM_PROVIDER == "demo",
    )


@router.post("/login", response_model=AuthSessionOut)
def staff_login(payload: StaffLoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"login:{ip}", limit=10, window_seconds=60)
    user = auth_service.authenticate_staff(db, payload.email, payload.password, payload.totp_code)
    access, refresh = auth_service.issue_token_pair(db, user)
    csrf = set_auth_cookies(response, access, refresh)
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="login_password",
        resource_type="session",
        reason="Staff email+password login",
        outcome="allowed",
        client_ip=ip,
    )
    return AuthSessionOut(
        user=_user_out(db, user),
        csrf_token=csrf,
        demo_mode=get_settings().LLM_PROVIDER == "demo",
    )


@router.post("/totp/setup", response_model=TotpSetupOut)
def totp_setup(
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    user: User = Depends(require_roles("doctor", "admin")),
    db: Session = Depends(get_db),
):
    secret = generate_totp_secret()
    user.totp_secret_enc = crypto_service.encrypt_str(secret)
    db.commit()
    uri = pyotp.TOTP(secret).provisioning_uri(name=user.email or user.full_name, issuer_name="GRAMHEALTH AI")
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="totp_setup",
        resource_type="user",
        resource_id=user.id,
        reason="Generated TOTP secret",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return TotpSetupOut(secret=secret, provisioning_uri=uri)


@router.post("/totp/verify")
def totp_verify(
    payload: TotpVerifyIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    user: User = Depends(require_roles("doctor", "admin")),
    db: Session = Depends(get_db),
):
    secret = crypto_service.decrypt_str(user.totp_secret_enc)
    if not secret or not verify_totp_code(secret, payload.code):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid TOTP code")
    user.totp_enabled = True
    db.commit()
    record_audit(
        db,
        actor_user_id=user.id,
        actor_role=user.role,
        action="totp_enabled",
        resource_type="user",
        resource_id=user.id,
        reason="Verified and enabled TOTP",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return {"totp_enabled": True}


@router.post("/refresh", response_model=AuthSessionOut)
def refresh_session(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_refresh = request.cookies.get("refresh_token")
    if not raw_refresh:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token")
    user, access, refresh = auth_service.rotate_refresh_token(db, raw_refresh)
    csrf = set_auth_cookies(response, access, refresh)
    return AuthSessionOut(
        user=_user_out(db, user),
        csrf_token=csrf,
        demo_mode=get_settings().LLM_PROVIDER == "demo",
    )


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_refresh = request.cookies.get("refresh_token")
    auth_service.revoke_refresh_family(db, raw_refresh)
    clear_auth_cookies(response)
    return {"logged_out": True}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _user_out(db, user)
