import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppError
from app.db.models import Document, DocumentVersion
from app.db.session import get_db
from app.schemas.document import DocumentDetailResponse, DocumentPagePreview, DocumentResponse
from app.services.ingestion.pdf_extractor import extract_pdf_content
from app.services.storage.s3 import get_storage_backend

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("", response_model=list[DocumentResponse])
def list_public_documents(
    db: Annotated[Session, Depends(get_db)],
    category: str | None = None,
) -> list[DocumentResponse]:
    """List available official documents for browsing and PDF viewing."""
    stmt = (
        select(Document)
        .options(selectinload(Document.versions))
        .order_by(Document.created_at.desc())
    )
    if category:
        stmt = stmt.where(Document.category == category)
    docs = db.scalars(stmt).all()
    return [DocumentResponse.model_validate(doc) for doc in docs]


@router.get("/{doc_id}", response_model=DocumentDetailResponse)
def get_document_detail(
    doc_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> DocumentDetailResponse:
    """Return document metadata and page-by-page extracted text for the PDF Viewer."""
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

    active_version = next((v for v in document.versions if v.is_active), None)
    if active_version is None and document.versions:
        active_version = document.versions[-1]

    pages: list[DocumentPagePreview] = []
    page_count = 0
    if active_version:
        storage = get_storage_backend()
        if storage.exists(active_version.storage_key):
            extracted = extract_pdf_content(storage.read_bytes(active_version.storage_key))
            page_count = extracted.page_count
            pages = [
                DocumentPagePreview(page_number=page_num, text=text)
                for page_num, text in extracted.pages_text
            ]

    base = DocumentResponse.model_validate(document).model_dump()
    return DocumentDetailResponse(**base, page_count=page_count, pages=pages)


@router.get("/{doc_id}/file")
def stream_document_pdf(
    doc_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    """Stream the active PDF binary inline for browser PDF rendering."""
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

    active_version: DocumentVersion | None = next((v for v in document.versions if v.is_active), None)
    if active_version is None and document.versions:
        active_version = document.versions[-1]
    if active_version is None:
        raise AppError(
            "No PDF file version exists for this document.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="file_not_found",
        )

    pdf_bytes = get_storage_backend().read_bytes(active_version.storage_key)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{active_version.file_name}"',
            "Cache-Control": "private, max-age=300",
        },
    )
