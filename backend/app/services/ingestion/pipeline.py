import datetime as dt
import uuid
from typing import Callable

from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models import Document, DocumentVersion, User
from app.services.embeddings.base import EmbeddingProvider
from app.services.embeddings.openai_embed import OpenAIEmbeddingProvider
from app.services.ingestion.chunker import chunk_extracted_document
from app.services.ingestion.pdf_extractor import extract_pdf_content
from app.services.ingestion.validator import validate_pdf_upload
from app.services.storage.base import StorageBackend
from app.services.storage.s3 import get_storage_backend
from app.services.vectorstore.base import VectorStoreService
from app.services.vectorstore.qdrant_store import get_vector_store


def ingest_new_document(
    db: Session,
    *,
    file_name: str | None,
    content_type: str | None,
    file_bytes: bytes,
    title: str,
    category: str,
    jurisdiction: str,
    language: str,
    publication_date: dt.date | None,
    official_url: str | None,
    uploader: User | None,
    storage: StorageBackend | None = None,
    vector_store: VectorStoreService | None = None,
    embedding_factory: Callable[[], EmbeddingProvider] | None = None,
) -> Document:
    """Validate, persist, extract, chunk, embed, and index a newly uploaded official PDF."""
    validation = validate_pdf_upload(file_name, content_type, file_bytes)
    storage_backend = storage or get_storage_backend()
    qdrant_service = vector_store or get_vector_store()
    embed_builder = embedding_factory or OpenAIEmbeddingProvider

    doc_id = uuid.uuid4()
    version_number = 1
    storage_key = f"{doc_id}/v{version_number}_{validation.sanitized_filename}"
    storage_backend.save_bytes(storage_key, file_bytes, content_type="application/pdf")

    document = Document(
        id=doc_id,
        title=title.strip() or validation.sanitized_filename,
        category=category.strip(),
        jurisdiction=jurisdiction.strip() or "Central",
        language=language.strip() or "en",
        publication_date=publication_date,
        official_url=official_url.strip() if official_url else None,
        current_version=version_number,
        status="processing",
        uploaded_by=uploader.id if uploader else None,
    )
    version = DocumentVersion(
        document_id=doc_id,
        version_number=version_number,
        file_name=validation.sanitized_filename,
        file_hash_sha256=validation.sha256_hash,
        storage_key=storage_key,
        file_size_bytes=validation.file_size_bytes,
        page_count=validation.page_count,
        chunk_count=0,
        status="processing",
        is_active=True,
    )
    db.add(document)
    db.add(version)
    db.commit()
    db.refresh(document)
    db.refresh(version)

    _index_document_version(
        db=db,
        document=document,
        version=version,
        file_bytes=file_bytes,
        qdrant_service=qdrant_service,
        embed_builder=embed_builder,
    )
    db.refresh(document)
    return document


def reprocess_existing_document(
    db: Session,
    *,
    document: Document,
    file_bytes: bytes | None = None,
    file_name: str | None = None,
    content_type: str | None = None,
    storage: StorageBackend | None = None,
    vector_store: VectorStoreService | None = None,
    embedding_factory: Callable[[], EmbeddingProvider] | None = None,
) -> Document:
    """Reprocess an existing document (optionally with a new PDF file version) and refresh Qdrant."""
    storage_backend = storage or get_storage_backend()
    qdrant_service = vector_store or get_vector_store()
    embed_builder = embedding_factory or OpenAIEmbeddingProvider

    latest_version = db.scalar(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document.id)
        .order_by(DocumentVersion.version_number.desc())
    )
    if latest_version is None:
        raise AppError(
            "No existing file version found to reprocess.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="version_not_found",
        )

    if file_bytes is not None:
        validation = validate_pdf_upload(file_name or latest_version.file_name, content_type, file_bytes)
        new_version_num = document.current_version + 1
        new_key = f"{document.id}/v{new_version_num}_{validation.sanitized_filename}"
        storage_backend.save_bytes(new_key, file_bytes, content_type="application/pdf")

        for old_v in document.versions:
            old_v.is_active = False

        version = DocumentVersion(
            document_id=document.id,
            version_number=new_version_num,
            file_name=validation.sanitized_filename,
            file_hash_sha256=validation.sha256_hash,
            storage_key=new_key,
            file_size_bytes=validation.file_size_bytes,
            page_count=validation.page_count,
            chunk_count=0,
            status="processing",
            is_active=True,
        )
        document.current_version = new_version_num
        db.add(version)
        raw_bytes = file_bytes
    else:
        raw_bytes = storage_backend.read_bytes(latest_version.storage_key)
        new_version_num = document.current_version + 1
        for old_v in document.versions:
            old_v.is_active = False
        version = DocumentVersion(
            document_id=document.id,
            version_number=new_version_num,
            file_name=latest_version.file_name,
            file_hash_sha256=latest_version.file_hash_sha256,
            storage_key=latest_version.storage_key,
            file_size_bytes=latest_version.file_size_bytes,
            page_count=latest_version.page_count,
            chunk_count=0,
            status="processing",
            is_active=True,
        )
        document.current_version = new_version_num
        db.add(version)

    document.status = "processing"
    document.error_message = None
    db.commit()
    db.refresh(document)
    db.refresh(version)

    try:
        qdrant_service.deactivate_document_vectors(str(document.id))
    except Exception:
        pass

    _index_document_version(
        db=db,
        document=document,
        version=version,
        file_bytes=raw_bytes,
        qdrant_service=qdrant_service,
        embed_builder=embed_builder,
    )
    db.refresh(document)
    return document


def _index_document_version(
    *,
    db: Session,
    document: Document,
    version: DocumentVersion,
    file_bytes: bytes,
    qdrant_service: VectorStoreService,
    embed_builder: Callable[[], EmbeddingProvider],
) -> None:
    try:
        extracted = extract_pdf_content(file_bytes)
        chunks = chunk_extracted_document(
            extracted,
            document_id=str(document.id),
            document_name=document.title,
            version_number=version.version_number,
            category=document.category,
            jurisdiction=document.jurisdiction,
            language=document.language,
            publication_date=document.publication_date.isoformat() if document.publication_date else None,
            official_url=document.official_url,
            is_active=True,
        )
        if not chunks:
            raise AppError(
                "No extractable text was found in this PDF. Scanned image-only PDFs require OCR before indexing.",
                status_code=422,
                error_code="no_extractable_text",
            )

        embedder = embed_builder()
        vectors = embedder.embed_documents([chunk.text for chunk in chunks])
        upserted_count = qdrant_service.upsert_chunks(chunks, vectors)

        version.page_count = extracted.page_count
        version.chunk_count = upserted_count
        version.status = "indexed"
        version.error_message = None
        document.status = "indexed"
        document.error_message = None
    except Exception as exc:
        err_msg = getattr(exc, "message", None) or str(exc)
        version.status = "failed"
        version.error_message = err_msg
        document.status = "failed"
        document.error_message = err_msg
    finally:
        db.add(version)
        db.add(document)
        db.commit()


def delete_document_completely(
    db: Session,
    *,
    document: Document,
    storage: StorageBackend | None = None,
    vector_store: VectorStoreService | None = None,
) -> None:
    """Remove vectors from Qdrant, files from storage, and metadata rows from the database."""
    storage_backend = storage or get_storage_backend()
    qdrant_service = vector_store or get_vector_store()

    qdrant_service.delete_document_vectors(str(document.id))
    seen_keys: set[str] = set()
    for version in document.versions:
        if version.storage_key not in seen_keys:
            seen_keys.add(version.storage_key)
            storage_backend.delete(version.storage_key)

    db.delete(document)
    db.commit()
