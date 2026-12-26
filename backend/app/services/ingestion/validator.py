import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppError

ALLOWED_MIME_TYPES = {"application/pdf", "application/x-pdf", "application/octet-stream", ""}


@dataclass(frozen=True)
class PDFValidationResult:
    sanitized_filename: str
    sha256_hash: str
    file_size_bytes: int
    page_count: int


def sanitize_filename(filename: str) -> str:
    """Strip directory traversal components and unsafe characters from an uploaded filename."""
    name = Path(filename or "document.pdf").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("._")
    if not cleaned:
        cleaned = "document.pdf"
    if not cleaned.lower().endswith(".pdf"):
        cleaned = f"{cleaned}.pdf"
    return cleaned[:200]


def validate_pdf_upload(
    filename: str | None,
    content_type: str | None,
    data: bytes,
) -> PDFValidationResult:
    """Validate uploaded PDF extension, MIME type, size limit, magic header, and PyMuPDF readability."""
    settings = get_settings()

    if not filename or not filename.lower().endswith(".pdf"):
        raise AppError(
            "Only PDF files (.pdf) are allowed.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="invalid_file_extension",
        )

    if content_type and content_type.lower().split(";")[0].strip() not in ALLOWED_MIME_TYPES:
        raise AppError(
            f"Unsupported content type '{content_type}'. Upload a valid PDF document.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="invalid_mime_type",
        )

    if not data:
        raise AppError(
            "Uploaded PDF file is empty.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="empty_file",
        )

    if len(data) > settings.max_upload_bytes:
        raise AppError(
            f"PDF exceeds maximum allowed size of {settings.max_upload_mb} MB.",
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            error_code="file_too_large",
        )

    if not data.startswith(b"%PDF-"):
        raise AppError(
            "File signature does not match a valid PDF document.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="invalid_pdf_signature",
        )

    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise AppError(
            "Uploaded file could not be parsed as a valid PDF.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="corrupt_pdf",
        ) from exc

    try:
        if doc.needs_pass:
            raise AppError(
                "Password-protected PDFs are not supported. Upload an unlocked official PDF.",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="encrypted_pdf",
            )
        page_count = doc.page_count
        if page_count < 1:
            raise AppError(
                "PDF document contains zero pages.",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="empty_pdf",
            )
    finally:
        doc.close()

    sha256_hash = hashlib.sha256(data).hexdigest()
    return PDFValidationResult(
        sanitized_filename=sanitize_filename(filename),
        sha256_hash=sha256_hash,
        file_size_bytes=len(data),
        page_count=page_count,
    )
