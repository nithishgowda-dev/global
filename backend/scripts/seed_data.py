"""Idempotent synthetic seed script for GRAMHEALTH AI (DEMO DATA ONLY)."""
from datetime import date, datetime, timedelta, timezone
import random
from sqlalchemy.orm import Session
from app.core.crypto import crypto_service
from app.core.security import hash_secret
from app.db.base import Base
from app.db.models import (
    Allergy,
    CaregiverLink,
    ConsentRecord,
    DoctorProfile,
    EmergencyContact,
    GovernmentScheme,
    HealthcareFacility,
    HealthCamp,
    HealthMeasurement,
    HealthRecord,
    HealthWorkerProfile,
    PatientProfile,
    Prescription,
    ReferenceRange,
    User,
)
from app.services.osm_service import KARNATAKA_DISTRICT_CENTROIDS
from app.db.session import SessionLocal, engine
from scripts.scheme_translations import SCHEME_I18N, SCHEME_METADATA


def ensure_multilingual_schemes(db: Session) -> int:
    """Ensure all 5 core GovernmentScheme rows exist and carry 6-language translations."""
    existing_by_slug = {s.slug: s for s in db.query(GovernmentScheme).all()}
    updated = 0
    for slug, t in SCHEME_I18N.items():
        scheme = existing_by_slug.get(slug)
        if not scheme:
            meta = SCHEME_METADATA[slug]
            scheme = GovernmentScheme(
                slug=slug,
                title_i18n=dict(t["title"]),
                summary_i18n=dict(t["summary"]),
                eligibility_i18n=dict(t["eligibility"]),
                benefits_i18n=dict(t["benefits"]),
                level=meta["level"],
                state_name=meta["state_name"],
                official_url=meta["official_url"],
                publisher=meta["publisher"],
                last_checked_at=date(2026, 11, 20),
            )
            db.add(scheme)
        else:
            scheme.title_i18n = dict(t["title"])
            scheme.summary_i18n = dict(t["summary"])
            scheme.eligibility_i18n = dict(t["eligibility"])
            scheme.benefits_i18n = dict(t["benefits"])
        updated += 1
    if updated:
        db.commit()
    return updated


def ensure_karnataka_district_facilities(db: Session) -> int:
    """Ensure every one of the 31 Karnataka districts has baseline seeded facilities."""
    now = datetime.now(timezone.utc)
    existing_districts = {
        (row[0] or "").strip().lower()
        for row in db.query(HealthcareFacility.district).distinct().all()
    }
    added = 0
    for dist_name, (lat, lon, _label) in KARNATAKA_DISTRICT_CENTROIDS.items():
        if dist_name.lower() in existing_districts:
            continue
        db.add_all(
            [
                HealthcareFacility(
                    name=f"{dist_name} District Government Hospital",
                    facility_type="govt_hospital",
                    address=f"District Hospital Road, {dist_name}",
                    district=dist_name,
                    state="Karnataka",
                    latitude=lat,
                    longitude=lon,
                    phone="108",
                    emergency_capable=True,
                    open_24x7=True,
                    services=["Emergency", "General Medicine", "Maternal Care"],
                    verified=True,
                    last_verified_at=now,
                    source="Karnataka State Health Portal (Seed)",
                ),
                HealthcareFacility(
                    name=f"{dist_name} Rural Primary Health Centre (PHC)",
                    facility_type="phc",
                    address=f"Taluk Main Road, {dist_name}",
                    district=dist_name,
                    state="Karnataka",
                    latitude=round(lat + 0.045, 4),
                    longitude=round(lon + 0.045, 4),
                    phone="104",
                    emergency_capable=True,
                    open_24x7=False,
                    services=["OPD", "Immunization", "ANC"],
                    verified=True,
                    last_verified_at=now,
                    source="NHM Facility Registry (Seed)",
                ),
            ]
        )
        added += 2
    if added:
        db.commit()
    return added


def seed_all(db: Session | None = None) -> dict:
    own_session = db is None
    if own_session:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()

    try:
        if db.query(User).filter(User.email == "admin@gramhealth.demo").first():
            added_facilities = ensure_karnataka_district_facilities(db)
            updated_schemes = ensure_multilingual_schemes(db)
            return {
                "status": "already_seeded",
                "patients": db.query(PatientProfile).count(),
                "karnataka_facilities_added": added_facilities,
                "multilingual_schemes_updated": updated_schemes,
            }

        now = datetime.now(timezone.utc)
        rng = random.Random(42)

        # 1. Facilities
        facilities = [
            HealthcareFacility(
                name="Mandya District Hospital",
                facility_type="govt_hospital",
                address="MC Road, Mandya",
                district="Mandya",
                state="Karnataka",
                pincode="571401",
                latitude=12.5218,
                longitude=76.8951,
                phone="08232-220108",
                emergency_capable=True,
                open_24x7=True,
                services=["Emergency", "Maternity", "Lab", "ICU"],
                verified=True,
                last_verified_at=now,
                source="State Health Portal (Seed)",
            ),
            HealthcareFacility(
                name="Kirugavalu Primary Health Centre (PHC)",
                facility_type="phc",
                address="Kirugavalu Main Road, Malavalli Taluk",
                district="Mandya",
                state="Karnataka",
                pincode="571424",
                latitude=12.4412,
                longitude=77.0124,
                phone="08231-245100",
                emergency_capable=True,
                open_24x7=False,
                services=["OPD", "Immunization", "ANC", "Basic Lab"],
                verified=True,
                last_verified_at=now,
                source="NHM Facility Registry (Seed)",
            ),
            HealthcareFacility(
                name="Maddur Community Health Centre (CHC)",
                facility_type="chc",
                address="Maddur Town",
                district="Mandya",
                state="Karnataka",
                pincode="571428",
                latitude=12.5842,
                longitude=77.0449,
                phone="08232-232100",
                emergency_capable=True,
                open_24x7=True,
                services=["Emergency", "OPD", "X-Ray", "Pharmacy"],
                verified=True,
                last_verified_at=now,
                source="NHM Facility Registry (Seed)",
            ),
            HealthcareFacility(
                name="Maddur Jan Aushadhi Pharmacy",
                facility_type="pharmacy",
                address="Bus Stand Road, Maddur",
                district="Mandya",
                state="Karnataka",
                pincode="571428",
                latitude=12.5851,
                longitude=77.0412,
                phone=None,
                emergency_capable=False,
                open_24x7=False,
                services=["Generic Medicines"],
                verified=False,
                last_verified_at=None,
                source="OpenStreetMap Overpass Import (Unverified)",
                external_osm_id="node/seed-9001",
            ),
        ]
        db.add_all(facilities)
        db.flush()

        # 2. Demo Role Accounts (DEMO ONLY)
        admin = User(
            role="admin",
            email="admin@gramhealth.demo",
            password_hash=hash_secret("AdminPass123!"),
            full_name="System Admin (Demo)",
            is_verified=True,
            is_active=True,
        )
        doc_user = User(
            role="doctor",
            email="doctor@gramhealth.demo",
            password_hash=hash_secret("DoctorPass123!"),
            full_name="Dr. Ramesh Rao (Demo)",
            preferred_language="kn-IN",
            is_verified=True,
            is_active=True,
        )
        asha_user = User(
            role="health_worker",
            phone_hash=crypto_service.hash_identifier("+919000000003"),
            phone_enc=crypto_service.encrypt_str("+919000000003"),
            password_hash=hash_secret("1234"),
            full_name="Meena Kumari ASHA (Demo)",
            preferred_language="kn-IN",
            is_verified=True,
            is_active=True,
        )
        cg_user = User(
            role="caregiver",
            phone_hash=crypto_service.hash_identifier("+919000000004"),
            phone_enc=crypto_service.encrypt_str("+919000000004"),
            password_hash=hash_secret("1234"),
            full_name="Suresh Kumar Caregiver (Demo)",
            preferred_language="kn-IN",
            is_verified=True,
            is_active=True,
        )
        pat_user = User(
            role="patient",
            phone_hash=crypto_service.hash_identifier("+919000000001"),
            phone_enc=crypto_service.encrypt_str("+919000000001"),
            password_hash=hash_secret("1234"),
            full_name="Lakshmi Devi (Demo)",
            preferred_language="kn-IN",
            is_verified=True,
            is_active=True,
        )
        db.add_all([admin, doc_user, asha_user, cg_user, pat_user])
        db.flush()

        doc_prof = DoctorProfile(
            user_id=doc_user.id,
            registration_number="KMC-DEMO-1001",
            medical_council="Karnataka Medical Council",
            specialization="Community & Family Medicine",
            languages_spoken=["en-IN", "kn-IN", "hi-IN"],
            facility_id=facilities[1].id,
            is_verified_doctor=True,
            verified_at=now,
        )
        asha_prof = HealthWorkerProfile(
            user_id=asha_user.id,
            worker_type="ASHA",
            employee_code="ASHA-MDY-01",
            assigned_district="Mandya",
            assigned_block="Kirugavalu",
            facility_id=facilities[1].id,
            is_verified=True,
        )
        db.add_all([doc_prof, asha_prof])
        db.flush()

        primary_pat = PatientProfile(
            user_id=pat_user.id,
            assigned_health_worker_id=asha_prof.id,
            age_years=64,
            sex="female",
            blood_group="O+",
            district="Mandya",
            state="Karnataka",
            village_or_town="Kirugavalu",
            chronic_conditions_enc=crypto_service.encrypt_str("Essential hypertension (routine follow-up)"),
        )
        db.add(primary_pat)
        db.flush()

        # Consents for Lakshmi Devi -> Doctor & Caregiver
        db.add(
            ConsentRecord(
                patient_id=primary_pat.id,
                granted_by_user_id=pat_user.id,
                recipient_user_id=doc_user.id,
                purpose="doctor_share",
                scope=["read_records", "write_prescriptions", "write_consultations"],
                status="granted",
                expires_at=now + timedelta(days=180),
            )
        )
        cg_consent = ConsentRecord(
            patient_id=primary_pat.id,
            granted_by_user_id=pat_user.id,
            recipient_user_id=cg_user.id,
            purpose="caregiver_access",
            scope=["read_records", "add_measurements"],
            status="granted",
            expires_at=now + timedelta(days=180),
        )
        db.add(cg_consent)
        db.flush()
        db.add(
            CaregiverLink(
                patient_id=primary_pat.id,
                caregiver_user_id=cg_user.id,
                relationship="son",
                consent_id=cg_consent.id,
                status="active",
                expires_at=now + timedelta(days=180),
            )
        )

        # Sample record, allergy, prescription, emergency contact for primary demo patient
        db.add(
            HealthRecord(
                patient_id=primary_pat.id,
                created_by_user_id=doc_user.id,
                record_type="medical_history",
                title="Hypertension Lifestyle Counselling",
                summary_enc=crypto_service.encrypt_str("Advised low-salt diet (<5g/day) and regular BP monitoring at PHC."),
                recorded_date=date(2026, 10, 12),
                source_facility="Kirugavalu PHC",
            )
        )
        db.add(
            Allergy(
                patient_id=primary_pat.id,
                recorded_by_user_id=doc_user.id,
                allergen_enc=crypto_service.encrypt_str("Sulfonamides"),
                reaction_enc=crypto_service.encrypt_str("Skin rash"),
                severity="moderate",
                verified_by_doctor=True,
            )
        )
        db.add(
            Prescription(
                patient_id=primary_pat.id,
                doctor_id=doc_prof.id,
                medication_name_enc=crypto_service.encrypt_str("Amlodipine"),
                dosage_enc=crypto_service.encrypt_str("5 mg"),
                frequency_code="OD",
                schedule_times=["08:00"],
                duration_days=90,
                instructions_enc=crypto_service.encrypt_str("Take 1 tablet every morning after breakfast."),
                start_date=date(2026, 11, 1),
                end_date=date(2027, 1, 30),
                status="active",
            )
        )
        db.add(
            EmergencyContact(
                patient_id=primary_pat.id,
                contact_name_enc=crypto_service.encrypt_str("Suresh Kumar"),
                relationship="Son",
                phone_enc=crypto_service.encrypt_str("+919000000004"),
                priority_order=1,
            )
        )

        # 3. Create 55 synthetic patients (>= 50 required) with measurements
        districts = ["Mandya", "Maddur", "Hassan", "Tumkur"]
        langs = ["kn-IN", "hi-IN", "ta-IN", "te-IN", "ml-IN", "en-IN"]
        for idx in range(1, 56):
            phone = f"+91900000{1000 + idx}"
            dist = districts[idx % len(districts)]
            u = User(
                role="patient",
                phone_hash=crypto_service.hash_identifier(phone),
                phone_enc=crypto_service.encrypt_str(phone),
                full_name=f"Synthetic Villager {idx:02d}",
                preferred_language=langs[idx % len(langs)],
                is_verified=True,
                is_active=True,
            )
            db.add(u)
            db.flush()
            p = PatientProfile(
                user_id=u.id,
                assigned_health_worker_id=asha_prof.id if dist == "Mandya" else None,
                age_years=rng.randint(22, 82),
                sex=rng.choice(["female", "male"]),
                district=dist,
                state="Karnataka",
            )
            db.add(p)
            db.flush()

            for day_offset in (14, 7, 2):
                sys_val = rng.choice([118, 126, 134, 146, 162, 184])
                dia_val = rng.randint(74, 102)
                flag = "urgent_review" if sys_val >= 180 else ("caution" if sys_val >= 140 else "normal")
                db.add(
                    HealthMeasurement(
                        patient_id=p.id,
                        recorded_by_user_id=u.id,
                        measurement_type="blood_pressure",
                        systolic_mmhg=sys_val,
                        diastolic_mmhg=dia_val,
                        measured_at=now - timedelta(days=day_offset),
                        rule_flag=flag,
                        flag_explanation=f"Synthetic reading {sys_val}/{dia_val} mmHg",
                        flag_source_citation="WHO HEARTS 2021",
                    )
                )
            glu = rng.choice([88.0, 96.0, 114.0, 142.0])
            db.add(
                HealthMeasurement(
                    patient_id=p.id,
                    recorded_by_user_id=u.id,
                    measurement_type="blood_sugar",
                    glucose_mg_dl=glu,
                    glucose_context="fasting",
                    measured_at=now - timedelta(days=3),
                    rule_flag="caution" if glu >= 100 else "normal",
                    flag_explanation=f"Synthetic fasting glucose {glu} mg/dL",
                    flag_source_citation="ICMR Diabetes Guidelines 2018",
                )
            )

        # 4. Versioned Reference Ranges (cited)
        ranges = [
            ReferenceRange(
                test_code="HB",
                test_name="Hemoglobin",
                aliases=["hemoglobin", "hb", "haemoglobin"],
                version=1,
                sex_applicable="female",
                age_min_years=15,
                age_max_years=125,
                canonical_unit="g/dL",
                unit_conversions={"g/l": 0.1},
                low_normal=12.0,
                high_normal=15.5,
                critical_low=7.0,
                critical_high=19.0,
                source_title="WHO Haemoglobin Concentrations for Diagnosis of Anaemia",
                source_publisher="WHO",
                source_url="https://www.who.int/publications/i/item/9789240088542",
                last_reviewed_at=date(2026, 11, 1),
            ),
            ReferenceRange(
                test_code="HB",
                test_name="Hemoglobin",
                aliases=["hemoglobin", "hb", "haemoglobin"],
                version=1,
                sex_applicable="male",
                age_min_years=15,
                age_max_years=125,
                canonical_unit="g/dL",
                unit_conversions={"g/l": 0.1},
                low_normal=13.0,
                high_normal=17.0,
                critical_low=7.0,
                critical_high=20.0,
                source_title="WHO Haemoglobin Concentrations for Diagnosis of Anaemia",
                source_publisher="WHO",
                source_url="https://www.who.int/publications/i/item/9789240088542",
                last_reviewed_at=date(2026, 11, 1),
            ),
            ReferenceRange(
                test_code="GLU_FAST",
                test_name="Fasting Blood Glucose",
                aliases=["fasting blood sugar", "fbs", "fasting glucose", "blood glucose fasting"],
                version=1,
                sex_applicable="all",
                age_min_years=0,
                age_max_years=125,
                canonical_unit="mg/dL",
                unit_conversions={"mmol/l": 18.0182},
                low_normal=70.0,
                high_normal=99.0,
                critical_low=54.0,
                critical_high=250.0,
                source_title="ICMR Guidelines for Management of Type 2 Diabetes",
                source_publisher="ICMR",
                source_url="https://main.icmr.nic.in/",
                last_reviewed_at=date(2026, 11, 1),
            ),
            ReferenceRange(
                test_code="CREAT",
                test_name="Serum Creatinine",
                aliases=["creatinine", "serum creatinine"],
                version=1,
                sex_applicable="all",
                age_min_years=15,
                age_max_years=125,
                canonical_unit="mg/dL",
                unit_conversions={"umol/l": 0.01131},
                low_normal=0.6,
                high_normal=1.2,
                critical_low=None,
                critical_high=4.0,
                source_title="NHP India Standard Laboratory Reference Values",
                source_publisher="NHP India",
                source_url="https://www.nhp.gov.in/",
                last_reviewed_at=date(2026, 11, 1),
            ),
        ]
        db.add_all(ranges)

        # 5. Government Schemes
        schemes = [
            GovernmentScheme(
                slug="pm-jay",
                title_i18n={"en-IN": "Ayushman Bharat - PM-JAY"},
                summary_i18n={"en-IN": "Health cover up to Rs. 5 lakh per family per year for secondary and tertiary hospitalization."},
                eligibility_i18n={"en-IN": "Eligible rural/urban SECC families and senior citizens 70+ under Vaya Vandana extension."},
                benefits_i18n={"en-IN": "Cashless inpatient treatment across empanelled public and private hospitals."},
                level="central",
                official_url="https://pmjay.gov.in/",
                publisher="National Health Authority (NHA)",
                last_checked_at=date(2026, 11, 20),
            ),
            GovernmentScheme(
                slug="jssk",
                title_i18n={"en-IN": "Janani Shishu Suraksha Karyakram (JSSK)"},
                summary_i18n={"en-IN": "Free delivery, C-section, drugs, diagnostics, diet, and transport in public facilities."},
                eligibility_i18n={"en-IN": "Pregnant women delivering in government institutions and sick infants up to 1 year."},
                benefits_i18n={"en-IN": "Zero out-of-pocket expense for maternity and newborn care."},
                level="central",
                official_url="https://nhm.gov.in/",
                publisher="National Health Mission (NHM)",
                last_checked_at=date(2026, 11, 20),
            ),
            GovernmentScheme(
                slug="pmsma",
                title_i18n={"en-IN": "Pradhan Mantri Surakshit Matritva Abhiyan (PMSMA)"},
                summary_i18n={"en-IN": "Assured comprehensive antenatal checkup on the 9th of every month."},
                eligibility_i18n={"en-IN": "Pregnant women in 2nd and 3rd trimesters."},
                benefits_i18n={"en-IN": "Free specialist checkup and high-risk pregnancy identification."},
                level="central",
                official_url="https://pmsma.mohfw.gov.in/",
                publisher="MoHFW",
                last_checked_at=date(2026, 11, 20),
            ),
            GovernmentScheme(
                slug="esanjeevani",
                title_i18n={"en-IN": "e-Sanjeevani National Telemedicine Service"},
                summary_i18n={"en-IN": "Free online outpatient teleconsultation with qualified doctors."},
                eligibility_i18n={"en-IN": "All residents of India."},
                benefits_i18n={"en-IN": "Audio/video teleconsultation and e-prescription from home or AB-HWC."},
                level="central",
                official_url="https://esanjeevani.mohfw.gov.in/",
                publisher="MoHFW / C-DAC",
                last_checked_at=date(2026, 11, 20),
            ),
            GovernmentScheme(
                slug="karnataka-arogya",
                title_i18n={"en-IN": "Suvarna Arogya Suraksha (Karnataka State Co-branded AB-ArK)"},
                summary_i18n={"en-IN": "State-supported tertiary and emergency treatment coverage integrated with PM-JAY."},
                eligibility_i18n={"en-IN": "Eligible Karnataka residents (BPL and APL co-pay categories)."},
                benefits_i18n={"en-IN": "Expanded hospital network across Karnataka districts."},
                level="state",
                state_name="Karnataka",
                official_url="https://arogya.karnataka.gov.in/",
                publisher="Government of Karnataka",
                last_checked_at=date(2026, 11, 20),
            ),
        ]
        db.add_all(schemes)

        # 6. Published Village Health Camps
        camps = [
            HealthCamp(
                title="Kirugavalu BP & Blood Sugar Screening Camp",
                description="Free routine blood pressure, fasting/random sugar checks, and ASHA referrals.",
                organizer_user_id=asha_user.id,
                facility_id=facilities[1].id,
                district="Mandya",
                state="Karnataka",
                location_name="Gram Panchayat Courtyard, Kirugavalu",
                latitude=12.4412,
                longitude=77.0124,
                starts_at=now + timedelta(days=5, hours=9),
                ends_at=now + timedelta(days=5, hours=14),
                services_offered=["BP Check", "Blood Sugar", "Maternal ANC"],
                max_capacity=120,
                status="published",
            ),
            HealthCamp(
                title="Maddur Senior Citizen Wellness & Eye Camp",
                description="Vision screening, mobility check, and PM-JAY card enrollment assistance.",
                organizer_user_id=asha_user.id,
                facility_id=facilities[2].id,
                district="Mandya",
                state="Karnataka",
                location_name="Maddur Community Hall",
                latitude=12.5842,
                longitude=77.0449,
                starts_at=now + timedelta(days=12, hours=9),
                ends_at=now + timedelta(days=12, hours=15),
                services_offered=["Vision Screening", "BP Check", "PM-JAY Desk"],
                max_capacity=150,
                status="published",
            ),
        ]
        db.add_all(camps)
        db.commit()
        ensure_karnataka_district_facilities(db)
        ensure_multilingual_schemes(db)
        return {"status": "seeded", "patients": db.query(PatientProfile).count()}
    finally:
        if own_session:
            db.close()


if __name__ == "__main__":
    print(seed_all())
