import os

os.environ.setdefault("MEDLINEPLUS_LIVE_ENABLED", "false")

from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.audit import register_audit_immutability
from app.core.crypto import crypto_service
from app.core.security import hash_secret, reset_rate_limits
from app.db.base import Base
from app.db.models import (
    CaregiverLink,
    ConsentRecord,
    DoctorProfile,
    HealthWorkerProfile,
    PatientProfile,
    User,
)
from app.db.session import get_db
from app.main import app


@pytest.fixture()
def test_ctx(tmp_path):
    db_path = tmp_path / "test_phase2.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False}, future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    register_audit_immutability()
    reset_rate_limits()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    db = TestingSessionLocal()
    now = datetime.now(timezone.utc)

    # 1. Admin
    admin = User(
        role="admin",
        email="admin@gramhealth.demo",
        password_hash=hash_secret("AdminPass123!"),
        full_name="System Admin",
        is_verified=True,
        is_active=True,
    )
    # 2. Verified Doctor & Unverified Doctor
    doc_user = User(
        role="doctor",
        email="doctor@gramhealth.demo",
        password_hash=hash_secret("DoctorPass123!"),
        full_name="Dr. Ramesh Rao",
        is_verified=True,
        is_active=True,
    )
    unverified_doc_user = User(
        role="doctor",
        email="newdoc@gramhealth.demo",
        password_hash=hash_secret("DoctorPass123!"),
        full_name="Dr. Pending",
        is_verified=False,
        is_active=True,
    )
    # 3. ASHA Health Worker
    asha_user = User(
        role="health_worker",
        phone_hash=crypto_service.hash_identifier("+919000000003"),
        phone_enc=crypto_service.encrypt_str("+919000000003"),
        full_name="Meena ASHA",
        is_verified=True,
        is_active=True,
    )
    # 4. Patients 1 and 2
    pat1_user = User(
        role="patient",
        phone_hash=crypto_service.hash_identifier("+919000000001"),
        phone_enc=crypto_service.encrypt_str("+919000000001"),
        full_name="Lakshmi Devi",
        is_verified=True,
        is_active=True,
    )
    pat2_user = User(
        role="patient",
        phone_hash=crypto_service.hash_identifier("+919000000002"),
        phone_enc=crypto_service.encrypt_str("+919000000002"),
        full_name="Raju Gowda",
        is_verified=True,
        is_active=True,
    )
    # 5. Caregiver
    cg_user = User(
        role="caregiver",
        phone_hash=crypto_service.hash_identifier("+919000000004"),
        phone_enc=crypto_service.encrypt_str("+919000000004"),
        full_name="Suresh Caregiver",
        is_verified=True,
        is_active=True,
    )

    db.add_all([admin, doc_user, unverified_doc_user, asha_user, pat1_user, pat2_user, cg_user])
    db.flush()

    doc_profile = DoctorProfile(
        user_id=doc_user.id,
        registration_number="KMC-1001",
        medical_council="Karnataka Medical Council",
        specialization="Family Medicine",
        is_verified_doctor=True,
    )
    unverified_doc_profile = DoctorProfile(
        user_id=unverified_doc_user.id,
        registration_number="KMC-9999",
        medical_council="Karnataka Medical Council",
        specialization="General",
        is_verified_doctor=False,
    )
    asha_profile = HealthWorkerProfile(
        user_id=asha_user.id,
        worker_type="ASHA",
        assigned_district="Mandya",
        is_verified=True,
    )
    db.add_all([doc_profile, unverified_doc_profile, asha_profile])
    db.flush()

    pat1 = PatientProfile(
        user_id=pat1_user.id,
        assigned_health_worker_id=asha_profile.id,
        district="Mandya",
        state="Karnataka",
        age_years=64,
        sex="female",
    )
    pat2 = PatientProfile(
        user_id=pat2_user.id,
        assigned_health_worker_id=None,
        district="Hassan",
        state="Karnataka",
        age_years=45,
        sex="male",
    )
    db.add_all([pat1, pat2])
    db.flush()

    # Doctor & Caregiver consented ONLY to pat1
    doc_consent = ConsentRecord(
        patient_id=pat1.id,
        granted_by_user_id=pat1_user.id,
        recipient_user_id=doc_user.id,
        purpose="doctor_share",
        status="granted",
        expires_at=now + timedelta(days=30),
    )
    cg_consent = ConsentRecord(
        patient_id=pat1.id,
        granted_by_user_id=pat1_user.id,
        recipient_user_id=cg_user.id,
        purpose="caregiver_access",
        status="granted",
        expires_at=now + timedelta(days=30),
    )
    db.add_all([doc_consent, cg_consent])
    db.flush()

    cg_link = CaregiverLink(
        patient_id=pat1.id,
        caregiver_user_id=cg_user.id,
        relationship="son",
        consent_id=cg_consent.id,
        status="active",
        expires_at=now + timedelta(days=30),
    )
    db.add(cg_link)
    db.commit()

    client = TestClient(app)
    yield {
        "client": client,
        "db": db,
        "admin": admin,
        "doctor": doc_user,
        "unverified_doctor": unverified_doc_user,
        "asha": asha_user,
        "patient1_user": pat1_user,
        "patient2_user": pat2_user,
        "patient1": pat1,
        "patient2": pat2,
        "caregiver": cg_user,
        "cg_consent": cg_consent,
    }

    db.close()
    app.dependency_overrides.clear()
