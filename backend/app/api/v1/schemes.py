from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from app.core.audit import record_audit
from app.core.rbac import require_csrf_if_cookie, require_roles
from app.db.models import GovernmentScheme, User
from app.db.session import get_db
from app.schemas.community import SchemeCreateIn, SchemeOut, SchemeTranslationOut

router = APIRouter(prefix="/schemes", tags=["government-schemes"])

SUPPORTED_SCHEME_LANGUAGES = ("en-IN", "hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN")


def _pick_lang(mapping: dict, lang: str) -> str:
    return mapping.get(lang) or mapping.get("en-IN") or next(iter(mapping.values()), "")


def _to_out(s: GovernmentScheme, lang: str) -> SchemeOut:
    title_map = s.title_i18n or {}
    summary_map = s.summary_i18n or {}
    elig_map = s.eligibility_i18n or {}
    ben_map = s.benefits_i18n or {}
    translations = {
        code: SchemeTranslationOut(
            title=_pick_lang(title_map, code),
            summary=_pick_lang(summary_map, code),
            eligibility=_pick_lang(elig_map, code),
            benefits=_pick_lang(ben_map, code),
        )
        for code in SUPPORTED_SCHEME_LANGUAGES
    }
    return SchemeOut(
        id=s.id,
        slug=s.slug,
        title=_pick_lang(title_map, lang),
        summary=_pick_lang(summary_map, lang),
        eligibility=_pick_lang(elig_map, lang),
        benefits=_pick_lang(ben_map, lang),
        level=s.level,
        state_name=s.state_name,
        official_url=s.official_url,
        publisher=s.publisher,
        last_checked_at=s.last_checked_at,
        is_active=s.is_active,
        translations=translations,
    )


@router.get("", response_model=list[SchemeOut])
def list_schemes(
    lang: str = Query(default="en-IN"),
    level: str | None = Query(default=None),
    state_name: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(GovernmentScheme).filter(GovernmentScheme.is_active.is_(True))
    if level and level in ("central", "state"):
        q = q.filter(GovernmentScheme.level == level)
    if state_name:
        q = q.filter(GovernmentScheme.state_name.ilike(f"%{state_name.strip()}%"))
    rows = q.order_by(GovernmentScheme.level.asc(), GovernmentScheme.slug.asc()).all()
    return [_to_out(r, lang) for r in rows]


@router.post("", response_model=SchemeOut, status_code=201)
def create_scheme(
    payload: SchemeCreateIn,
    request: Request,
    _: None = Depends(require_csrf_if_cookie),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    existing = db.query(GovernmentScheme).filter(GovernmentScheme.slug == payload.slug).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Scheme slug already exists")

    scheme = GovernmentScheme(
        slug=payload.slug,
        title_i18n=payload.title_i18n,
        summary_i18n=payload.summary_i18n,
        eligibility_i18n=payload.eligibility_i18n,
        benefits_i18n=payload.benefits_i18n,
        level=payload.level,
        state_name=payload.state_name,
        official_url=payload.official_url,
        publisher=payload.publisher,
        last_checked_at=payload.last_checked_at,
    )
    db.add(scheme)
    db.commit()
    db.refresh(scheme)

    record_audit(
        db,
        actor_user_id=admin.id,
        actor_role=admin.role,
        action="admin_create_scheme",
        resource_type="government_scheme",
        resource_id=scheme.id,
        reason=f"Created scheme {scheme.slug}",
        outcome="allowed",
        client_ip=request.client.host if request.client else None,
    )
    return _to_out(scheme, "en-IN")
