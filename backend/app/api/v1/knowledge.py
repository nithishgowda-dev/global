from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import KnowledgeDocument, User
from app.db.session import get_db
from app.schemas.chat import KnowledgeDocIn, KnowledgeDocOut, KnowledgeStatusIn
from app.services.rag_service import upsert_document_chunks, validate_publisher

router = APIRouter(tags=["knowledge"])


def _doc_out(d: KnowledgeDocument) -> KnowledgeDocOut:
    return KnowledgeDocOut(
        id=d.id,
        title=d.title,
        publisher=d.publisher,
        source_url=d.source_url,
        license_note=d.license_note,
        language=d.language,
        category=d.category,
        season_tag=d.season_tag,
        region_tag=d.region_tag,
        version=d.version,
        summary_body=d.summary_body,
        status=d.status,
        last_reviewed_at=d.last_reviewed_at,
    )


@router.get("/knowledge", response_model=list[KnowledgeDocOut])
def list_approved_knowledge(
    language: str | None = None,
    category: str | None = None,
    season: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(KnowledgeDocument).filter(KnowledgeDocument.status == "approved")
    if language:
        q = q.filter(KnowledgeDocument.language == language)
    if category:
        q = q.filter(KnowledgeDocument.category == category)
    if season:
        q = q.filter(KnowledgeDocument.season_tag == season)
    rows = q.order_by(KnowledgeDocument.last_reviewed_at.desc()).all()
    return [_doc_out(d) for d in rows]


@router.get("/admin/knowledge", response_model=list[KnowledgeDocOut])
def admin_list_all_knowledge(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    rows = db.query(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc()).all()
    return [_doc_out(d) for d in rows]


@router.post("/admin/knowledge", response_model=KnowledgeDocOut, status_code=201)
def admin_create_knowledge(
    payload: KnowledgeDocIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    validate_publisher(payload.publisher)
    doc = KnowledgeDocument(
        title=payload.title,
        publisher=payload.publisher,
        source_url=payload.source_url,
        license_note=payload.license_note,
        language=payload.language,
        category=payload.category,
        season_tag=payload.season_tag,
        region_tag=payload.region_tag,
        version=payload.version,
        summary_body=payload.summary_body,
        status="draft",
        last_reviewed_at=payload.last_reviewed_at,
    )
    db.add(doc)
    db.commit()
    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_create_knowledge",
        resource_type="knowledge_document",
        resource_id=doc.id,
        reason=f"Created draft knowledge doc from {doc.publisher}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _doc_out(doc)


@router.patch("/admin/knowledge/{doc_id}/status", response_model=KnowledgeDocOut)
def admin_update_knowledge_status(
    doc_id: str,
    payload: KnowledgeStatusIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Knowledge document not found")
    doc.status = payload.status
    if payload.status == "approved":
        doc.approved_by_user_id = admin.id
        upsert_document_chunks(db, doc)
    db.commit()
    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_knowledge_status",
        resource_type="knowledge_document",
        resource_id=doc.id,
        reason=f"Set knowledge status to {payload.status}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _doc_out(doc)
