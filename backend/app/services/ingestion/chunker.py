from dataclasses import dataclass
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings
from app.services.ingestion.pdf_extractor import ExtractedDocument


@dataclass
class DocumentChunk:
    text: str
    metadata: dict[str, Any]


def chunk_extracted_document(
    extracted: ExtractedDocument,
    *,
    document_id: str,
    document_name: str,
    version_number: int,
    category: str,
    jurisdiction: str,
    language: str,
    publication_date: str | None = None,
    official_url: str | None = None,
    is_active: bool = True,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[DocumentChunk]:
    """Split extracted PDF pages and tables into overlapping chunks with full citation metadata."""
    settings = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size or settings.chunk_size,
        chunk_overlap=chunk_overlap or settings.chunk_overlap,
        separators=["\n\n", "\n", "। ", ". ", "? ", "! ", " ", ""],
    )

    chunks: list[DocumentChunk] = []
    global_idx = 0

    for block in extracted.blocks:
        if not block.text.strip():
            continue
        split_texts = splitter.split_text(block.text)
        for piece in split_texts:
            cleaned = piece.strip()
            if not cleaned:
                continue
            chunks.append(
                DocumentChunk(
                    text=cleaned,
                    metadata={
                        "document_id": document_id,
                        "document_name": document_name,
                        "version_number": version_number,
                        "is_active": is_active,
                        "category": category,
                        "jurisdiction": jurisdiction,
                        "language": language,
                        "publication_date": publication_date,
                        "official_url": official_url,
                        "page_number": block.page_number,
                        "section_title": block.section_title,
                        "source_type": block.source_type,
                        "chunk_index": global_idx,
                    },
                )
            )
            global_idx += 1

    return chunks
