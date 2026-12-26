import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppError
from app.core.security import get_optional_current_user, require_admin
from app.db.models import Document, EligibilityCheck, Scheme, User
from app.db.session import get_db
from app.schemas.scheme import (
    EligibilityCheckRequest,
    EligibilityCheckResponse,
    SchemeCreateRequest,
    SchemeResponse,
)
from app.services.ingestion.pdf_extractor import extract_pdf_content
from app.services.schemes.catalog import (
    extract_scheme_deterministically_from_document,
    extract_scheme_from_document_text_llm,
    upsert_scheme_record,
)
from app.services.schemes.eligibility import evaluate_scheme_eligibility
from app.services.storage.s3 import get_storage_backend
from app.core.config import get_settings

router = APIRouter(prefix="/schemes", tags=["schemes"])


def _to_scheme_response(scheme: Scheme) -> SchemeResponse:
    return SchemeResponse(
        id=scheme.id,
        document_id=scheme.document_id,
        document_title=scheme.document.title if scheme.document else None,
        name=scheme.name,
        slug=scheme.slug,
        category=scheme.category,
        jurisdiction=scheme.jurisdiction,
        summary=scheme.summary,
        benefits=scheme.benefits,
        eligibility_criteria=list(scheme.eligibility_criteria or []),
        required_documents=list(scheme.required_documents or []),
        application_steps=list(scheme.application_steps or []),
        official_url=scheme.official_url,
        source_pages=list(scheme.source_pages or []),
        updated_at=scheme.updated_at,
    )


@router.get("", response_model=list[SchemeResponse])
def list_schemes(
    db: Annotated[Session, Depends(get_db)],
    q: str | None = Query(default=None, max_length=120),
    category: str | None = Query(default=None, max_length=64),
    jurisdiction: str | None = Query(default=None, max_length=120),
) -> list[SchemeResponse]:
    """Browse and search government schemes backed by uploaded official documents."""
    stmt = select(Scheme).options(selectinload(Scheme.document)).order_by(Scheme.updated_at.desc())
    if category:
        stmt = stmt.where(Scheme.category == category)
    if jurisdiction:
        stmt = stmt.where(Scheme.jurisdiction == jurisdiction)
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Scheme.name.ilike(pattern),
                Scheme.summary.ilike(pattern),
                Scheme.benefits.ilike(pattern),
                Scheme.jurisdiction.ilike(pattern),
            )
        )
    rows = db.scalars(stmt).all()
    return [_to_scheme_response(row) for row in rows]


@router.get("/{scheme_id}", response_model=SchemeResponse)
def get_scheme(
    scheme_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> SchemeResponse:
    """Get detailed information for a specific government scheme."""
    scheme = db.scalar(
        select(Scheme).where(Scheme.id == scheme_id).options(selectinload(Scheme.document))
    )
    if scheme is None:
        raise AppError(
            "Government scheme not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="scheme_not_found",
        )
    return _to_scheme_response(scheme)


@router.post("/{scheme_id}/check-eligibility", response_model=EligibilityCheckResponse)
def check_scheme_eligibility(
    scheme_id: uuid.UUID,
    payload: EligibilityCheckRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
) -> EligibilityCheckResponse:
    """Evaluate user responses against documented criteria (preliminary check only)."""
    scheme = db.scalar(select(Scheme).where(Scheme.id == scheme_id))
    if scheme is None:
        raise AppError(
            "Government scheme not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="scheme_not_found",
        )

    result = evaluate_scheme_eligibility(
        scheme=scheme,
        user_answers=payload.answers,
        language=payload.language,
    )

    if current_user is not None:
        record = EligibilityCheck(
            user_id=current_user.id,
            scheme_id=scheme.id,
            user_answers=payload.answers,
            evaluation_result=result.model_dump(mode="json"),
            preliminary_match=result.preliminary_match,
        )
        db.add(record)
        db.commit()

    return result


@router.post("/admin", response_model=SchemeResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_scheme(
    payload: SchemeCreateRequest,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> SchemeResponse:
    """Admin endpoint to create or update a scheme card strictly linked to an uploaded Document."""
    document = db.scalar(select(Document).where(Document.id == payload.document_id))
    if document is None:
        raise AppError(
            "Referenced official document not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="document_not_found",
        )
    scheme = upsert_scheme_record(db, document=document, payload=payload.model_dump())
    loaded = db.scalar(
        select(Scheme).where(Scheme.id == scheme.id).options(selectinload(Scheme.document))
    )
    assert loaded is not None
    return _to_scheme_response(loaded)


@router.post("/admin/extract/{doc_id}", response_model=SchemeResponse, status_code=status.HTTP_201_CREATED)
def extract_scheme_from_document(
    doc_id: uuid.UUID,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
    mode: str = Query(default="auto", pattern="^(auto|ai|deterministic)$"),
) -> SchemeResponse:
    """Extract structured scheme metadata directly from an uploaded official PDF."""
    document = db.scalar(
        select(Document).where(Document.id == doc_id).options(selectinload(Document.versions))
    )
    if document is None:
        raise AppError(
            "Document not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="document_not_found",
        )
    active_version = next((v for v in document.versions if v.is_active), None)
    if active_version is None:
        raise AppError(
            "No active PDF file version found for extraction.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="version_not_found",
        )

    pdf_bytes = get_storage_backend().read_bytes(active_version.storage_key)
    extracted_doc = extract_pdf_content(pdf_bytes)
    settings = get_settings()

    if mode == "ai" or (mode == "auto" and settings.is_openai_configured):
        parsed = extract_scheme_from_document_text_llm(document, extracted_doc.pages_text)
    else:
        parsed = extract_scheme_deterministically_from_document(document, extracted_doc)

    scheme = upsert_scheme_record(db, document=document, payload=parsed)
    loaded = db.scalar(
        select(Scheme).where(Scheme.id == scheme.id).options(selectinload(Scheme.document))
    )
    assert loaded is not None
    return _to_scheme_response(loaded)


@router.delete("/admin/{scheme_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scheme(
    scheme_id: uuid.UUID,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete a scheme record (Admin only)."""
    scheme = db.scalar(select(Scheme).where(Scheme.id == scheme_id))
    if scheme is None:
        raise AppError(
            "Scheme not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="scheme_not_found",
        )
    db.delete(scheme)
    db.commit()
