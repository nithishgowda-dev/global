import json
from datetime import datetime, timezone
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session, sessionmaker
from app.core.audit import record_audit
from app.core.crypto import crypto_service
from app.core.rbac import require_csrf_if_cookie, require_roles, verify_patient_access
from app.core.security import check_rate_limit
from app.db.models import MedicalReport, PatientProfile, ReferenceRange, ReportResult, User
from app.db.session import get_db
from app.schemas.reports import (
    ReferenceRangeOut,
    ReportConfirmIn,
    ReportDetailOut,
    ReportResultItemOut,
    ReportStatusOut,
)
from app.services.ocr_service import run_ocr_job
from app.services.report_parser import build_doctor_questions, evaluate_against_range
from app.services.storage_service import blob_store, validate_and_sanitize_upload

router = APIRouter(tags=["reports"])


def _resolve_patient_id(db: Session, actor: User, patient_id: str | None) -> str:
    if patient_id:
        return patient_id
    if actor.role == "patient":
        pat = (
            db.query(PatientProfile)
            .filter(PatientProfile.user_id == actor.id, PatientProfile.is_deleted.is_(False))
            .first()
        )
        if pat:
            return pat.id
    raise HTTPException(status_code=400, detail="patient_id is required")


def _to_detail(db: Session, rep: MedicalReport) -> ReportDetailOut:
    rows = db.query(ReportResult).filter(ReportResult.report_id == rep.id).all()
    exp_lines: list[str] = []
    questions: list[str] = []
    if rep.explanation_enc:
        exp_lines = json.loads(crypto_service.decrypt_str(rep.explanation_enc) or "[]")
    if rep.suggested_questions_enc:
        questions = json.loads(crypto_service.decrypt_str(rep.suggested_questions_enc) or "[]")
    return ReportDetailOut(
        id=rep.id,
        patient_id=rep.patient_id,
        original_filename_sanitized=rep.original_filename_sanitized,
        mime_type=rep.mime_type,
        file_size_bytes=rep.file_size_bytes,
        page_count=rep.page_count,
        ocr_status=rep.ocr_status,
        ocr_progress_pct=rep.ocr_progress_pct,
        user_confirmed_at=rep.user_confirmed_at,
        explanation_lines=exp_lines,
        suggested_questions=questions,
        results=[
            ReportResultItemOut(
                id=r.id,
                raw_test_name=r.raw_test_name,
                canonical_test_code=r.canonical_test_code,
                extracted_value_raw=r.extracted_value_raw,
                numeric_value=r.numeric_value,
                unit=r.unit,
                normalized_value=r.normalized_value,
                normalized_unit=r.normalized_unit,
                ocr_confidence=r.ocr_confidence,
                is_user_confirmed=r.is_user_confirmed,
                interpretation_status=r.interpretation_status,
                plain_language_note=crypto_service.decrypt_str(r.plain_language_note_enc),
            )
            for r in rows
        ],
        created_at=rep.created_at,
    )


@router.post("/reports/upload", response_model=ReportStatusOut, status_code=202)
async def upload_report(
    request: Request,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    patient_id: str | None = Form(default=None),
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    check_rate_limit(f"upload:{actor.id}", limit=15, window_seconds=60)
    target_pid = _resolve_patient_id(db, actor, patient_id)
    verify_patient_access(db, actor, target_pid, action="upload_medical_report", request=request)

    raw_bytes = await file.read()
    validated = validate_and_sanitize_upload(file.filename or "report", raw_bytes)
    storage_key = blob_store.save_encrypted(validated["sanitized_bytes"])

    report = MedicalReport(
        patient_id=target_pid,
        uploaded_by_user_id=actor.id,
        original_filename_sanitized=validated["sanitized_filename"],
        mime_type=validated["mime_type"],
        file_size_bytes=validated["file_size_bytes"],
        page_count=validated["page_count"],
        storage_key=storage_key,
        file_sha256=validated["sha256"],
        ocr_status="queued",
        ocr_progress_pct=0,
    )
    db.add(report)
    db.commit()

    record_audit(
        db,
        actor_user_id=actor.id,
        actor_role=actor.role,
        action="report_upload",
        resource_type="medical_report",
        resource_id=report.id,
        patient_id=target_pid,
        reason="Uploaded lab report for OCR",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )

    job_session_factory = sessionmaker(bind=db.get_bind(), autoflush=False, autocommit=False, expire_on_commit=False)
    background_tasks.add_task(run_ocr_job, report.id, job_session_factory)
    return ReportStatusOut(
        id=report.id,
        ocr_status=report.ocr_status,
        ocr_progress_pct=report.ocr_progress_pct,
        ocr_error_code=report.ocr_error_code,
    )


@router.get("/reports", response_model=list[ReportDetailOut])
def list_reports(
    request: Request,
    patient_id: str | None = None,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    target_pid = _resolve_patient_id(db, actor, patient_id)
    verify_patient_access(db, actor, target_pid, action="list_medical_reports", request=request)
    rows = (
        db.query(MedicalReport)
        .filter(MedicalReport.patient_id == target_pid, MedicalReport.is_deleted.is_(False))
        .order_by(MedicalReport.created_at.desc())
        .all()
    )
    return [_to_detail(db, r) for r in rows]


@router.get("/reports/{report_id}/status", response_model=ReportStatusOut)
def get_report_status(
    report_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    rep = db.query(MedicalReport).filter(MedicalReport.id == report_id, MedicalReport.is_deleted.is_(False)).first()
    if not rep:
        raise HTTPException(status_code=404, detail="Report not found")
    verify_patient_access(db, actor, rep.patient_id, action="poll_report_status", request=request)
    return ReportStatusOut(
        id=rep.id,
        ocr_status=rep.ocr_status,
        ocr_progress_pct=rep.ocr_progress_pct,
        ocr_error_code=rep.ocr_error_code,
    )


@router.get("/reports/{report_id}", response_model=ReportDetailOut)
def get_report_detail(
    report_id: str,
    request: Request,
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    rep = db.query(MedicalReport).filter(MedicalReport.id == report_id, MedicalReport.is_deleted.is_(False)).first()
    if not rep:
        raise HTTPException(status_code=404, detail="Report not found")
    verify_patient_access(db, actor, rep.patient_id, action="read_medical_report", request=request)
    return _to_detail(db, rep)


@router.post("/reports/{report_id}/confirm", response_model=ReportDetailOut)
def confirm_report_values(
    report_id: str,
    payload: ReportConfirmIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "caregiver", "health_worker", "doctor")),
    db: Session = Depends(get_db),
):
    rep = db.query(MedicalReport).filter(MedicalReport.id == report_id, MedicalReport.is_deleted.is_(False)).first()
    if not rep:
        raise HTTPException(status_code=404, detail="Report not found")
    patient = verify_patient_access(db, actor, rep.patient_id, action="confirm_report_values", request=request)

    existing_rows = {
        r.id: r for r in db.query(ReportResult).filter(ReportResult.report_id == rep.id).all()
    }
    db.query(ReportResult).filter(ReportResult.report_id == rep.id).delete()

    evaluated_for_q: list[dict] = []
    explanation_lines: list[str] = []

    for item in payload.items:
        try:
            num_val = float(item.value)
        except ValueError:
            num_val = None
        ev = evaluate_against_range(
            db,
            raw_test_name=item.raw_test_name,
            numeric_value=num_val,
            unit=item.unit,
            patient=patient,
        )
        old_conf = existing_rows[item.id].ocr_confidence if item.id and item.id in existing_rows else 1.0
        db.add(
            ReportResult(
                report_id=rep.id,
                reference_range_id=ev["reference_range_id"],
                raw_test_name=item.raw_test_name,
                canonical_test_code=ev["canonical_test_code"],
                extracted_value_raw=item.value,
                numeric_value=num_val,
                unit=item.unit,
                normalized_value=ev["normalized_value"],
                normalized_unit=ev["normalized_unit"],
                ocr_confidence=old_conf,
                is_user_confirmed=True,
                interpretation_status=ev["interpretation_status"],
                plain_language_note_enc=crypto_service.encrypt_str(ev["plain_language_note"]),
            )
        )
        evaluated_for_q.append({"raw_test_name": item.raw_test_name, "interpretation_status": ev["interpretation_status"]})
        explanation_lines.append(ev["plain_language_note"])

    questions = build_doctor_questions(evaluated_for_q)
    rep.user_confirmed_at = datetime.now(timezone.utc)
    rep.ocr_status = "confirmed"
    rep.explanation_enc = crypto_service.encrypt_str(json.dumps(explanation_lines))
    rep.suggested_questions_enc = crypto_service.encrypt_str(json.dumps(questions))
    db.commit()
    return _to_detail(db, rep)


@router.delete("/reports/{report_id}", status_code=204)
def delete_report(
    report_id: str,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    actor: User = Depends(require_roles("patient", "doctor")),
    db: Session = Depends(get_db),
):
    rep = db.query(MedicalReport).filter(MedicalReport.id == report_id, MedicalReport.is_deleted.is_(False)).first()
    if not rep:
        raise HTTPException(status_code=404, detail="Report not found")
    verify_patient_access(db, actor, rep.patient_id, action="delete_medical_report", request=request)
    rep.is_deleted = True
    rep.deleted_at = datetime.now(timezone.utc)
    blob_store.delete(rep.storage_key)
    db.commit()


@router.get("/reference-ranges", response_model=list[ReferenceRangeOut])
def list_reference_ranges(db: Session = Depends(get_db)):
    rows = db.query(ReferenceRange).filter(ReferenceRange.is_active.is_(True)).all()
    return [
        ReferenceRangeOut(
            id=r.id,
            test_code=r.test_code,
            test_name=r.test_name,
            version=r.version,
            sex_applicable=r.sex_applicable,
            age_min_years=r.age_min_years,
            age_max_years=r.age_max_years,
            canonical_unit=r.canonical_unit,
            low_normal=r.low_normal,
            high_normal=r.high_normal,
            source_title=r.source_title,
            source_publisher=r.source_publisher,
            source_url=r.source_url,
            last_reviewed_at=r.last_reviewed_at,
        )
        for r in rows
    ]
