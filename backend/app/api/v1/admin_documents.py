import datetime as dt
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.rate_limit import limiter
from app.core.security import require_admin
from app.db.models import (
    Conversation,
    Document,
    DocumentCategory,
    DocumentVersion,
    Scheme,
    User,
)
from app.db.session import get_db
from app.schemas.document import (
    AdminDashboardStats,
    DocumentCategoryCreate,
    DocumentCategoryResponse,
    DocumentResponse,
)
from app.services.ingestion.pipeline import (
    delete_document_completely,
    ingest_new_document,
    reprocess_existing_document,
)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminDashboardStats)
def get_admin_stats(
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> AdminDashboardStats:
    """Return operational counts for the admin dashboard."""
    total_documents = db.scalar(select(func.count(Document.id))) or 0
    indexed_documents = db.scalar(
        select(func.count(Document.id)).where(Document.status == "indexed")
    ) or 0
    failed_documents = db.scalar(
        select(func.count(Document.id)).where(Document.status == "failed")
    ) or 0
    processing_documents = db.scalar(
        select(func.count(Document.id)).where(Document.status == "processing")
    ) or 0
    total_chunks = db.scalar(
        select(func.coalesce(func.sum(DocumentVersion.chunk_count), 0)).where(
            DocumentVersion.is_active.is_(True)
        )
    ) or 0
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_conversations = db.scalar(select(func.count(Conversation.id))) or 0
    total_schemes = db.scalar(select(func.count(Scheme.id))) or 0

    return AdminDashboardStats(
        total_documents=total_documents,
        indexed_documents=indexed_documents,
        failed_documents=failed_documents,
        processing_documents=processing_documents,
        total_chunks=int(total_chunks),
        total_users=total_users,
        total_conversations=total_conversations,
        total_schemes=total_schemes,
    )


@router.get("/documents", response_model=list[DocumentResponse])
def list_admin_documents(
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> list[DocumentResponse]:
    """List all uploaded documents along with version history and ingestion status."""
    docs = db.scalars(
        select(Document)
        .options(selectinload(Document.versions))
        .order_by(Document.created_at.desc())
    ).all()
    return [DocumentResponse.model_validate(doc) for doc in docs]


@router.post("/documents/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(lambda: get_settings().rate_limit_upload)
async def upload_official_document(
    request: Request,
    admin_user: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile = File(...),
    title: str = Form(..., min_length=2, max_length=255),
    category: str = Form("government_scheme"),
    jurisdiction: str = Form("Central"),
    language: str = Form("en"),
    publication_date: dt.date | None = Form(None),
    official_url: str | None = Form(None),
) -> DocumentResponse:
    """Upload and index an official PDF document (Admin only)."""
    raw_bytes = await file.read()
    document = ingest_new_document(
        db,
        file_name=file.filename,
        content_type=file.content_type,
        file_bytes=raw_bytes,
        title=title,
        category=category,
        jurisdiction=jurisdiction,
        language=language,
        publication_date=publication_date,
        official_url=official_url,
        uploader=admin_user,
    )
    loaded = db.scalar(
        select(Document)
        .where(Document.id == document.id)
        .options(selectinload(Document.versions))
    )
    return DocumentResponse.model_validate(loaded)


@router.post("/documents/{doc_id}/reprocess", response_model=DocumentResponse)
@limiter.limit(lambda: get_settings().rate_limit_upload)
async def reprocess_document(
    request: Request,
    doc_id: uuid.UUID,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile | None = File(None),
) -> DocumentResponse:
    """Re-index an existing document or upload a new version of it (Admin only)."""
    document = db.scalar(
        select(Document)
        .where(Document.id == doc_id)
        .options(selectinload(Document.versions))
    )
    if document is None:
        raise AppError(
            "Document not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="document_not_found",
        )

    new_bytes = await file.read() if file is not None else None
    updated = reprocess_existing_document(
        db,
        document=document,
        file_bytes=new_bytes,
        file_name=file.filename if file else None,
        content_type=file.content_type if file else None,
    )
    loaded = db.scalar(
        select(Document)
        .where(Document.id == updated.id)
        .options(selectinload(Document.versions))
    )
    return DocumentResponse.model_validate(loaded)


@router.delete("/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    doc_id: uuid.UUID,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete a document, its versions, stored PDF files, and Qdrant vectors."""
    document = db.scalar(
        select(Document)
        .where(Document.id == doc_id)
        .options(selectinload(Document.versions))
    )
    if document is None:
        raise AppError(
            "Document not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="document_not_found",
        )
    delete_document_completely(db, document=document)


@router.get("/categories", response_model=list[DocumentCategoryResponse])
def list_categories(db: Annotated[Session, Depends(get_db)]) -> list[DocumentCategoryResponse]:
    """List available document categories."""
    rows = db.scalars(select(DocumentCategory).order_by(DocumentCategory.slug.asc())).all()
    return [DocumentCategoryResponse.model_validate(row) for row in rows]


@router.post(
    "/categories",
    response_model=DocumentCategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    payload: DocumentCategoryCreate,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> DocumentCategoryResponse:
    """Create a new document category (Admin only)."""
    existing = db.scalar(select(DocumentCategory).where(DocumentCategory.slug == payload.slug))
    if existing:
        raise AppError(
            f"Category '{payload.slug}' already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="category_exists",
        )
    cat = DocumentCategory(
        slug=payload.slug,
        display_name=payload.display_name.strip(),
        description=payload.description.strip(),
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return DocumentCategoryResponse.model_validate(cat)


@router.delete("/categories/{slug}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    slug: str,
    _: Annotated[User, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete a custom document category (Admin only)."""
    cat = db.scalar(select(DocumentCategory).where(DocumentCategory.slug == slug))
    if not cat:
        raise AppError(
            "Category not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="category_not_found",
        )
    db.delete(cat)
    db.commit()
