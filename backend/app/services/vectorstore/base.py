from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from app.services.ingestion.chunker import DocumentChunk


@dataclass
class RetrievedChunk:
    chunk_id: str
    text: str
    score: float
    document_id: str
    document_name: str
    page_number: int
    section_title: str | None = None
    category: str | None = None
    jurisdiction: str | None = None
    language: str | None = None
    publication_date: str | None = None
    official_url: str | None = None
    version_number: int = 1
    source_type: str = "text"
    metadata: dict[str, Any] = field(default_factory=dict)


class VectorStoreService(ABC):
    """Abstract vector database interface supporting Qdrant and future hybrid extensions."""

    @abstractmethod
    def ensure_collection(self, vector_size: int) -> None:
        """Ensure vector collection and payload indexes exist."""

    @abstractmethod
    def upsert_chunks(self, chunks: list[DocumentChunk], vectors: list[list[float]]) -> int:
        """Store chunk embeddings and metadata payloads. Returns count upserted."""

    @abstractmethod
    def deactivate_document_vectors(self, document_id: str) -> None:
        """Mark all existing vectors for a document as inactive before re-indexing."""

    @abstractmethod
    def delete_document_vectors(self, document_id: str) -> None:
        """Delete all vectors belonging to a document."""

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        *,
        limit: int = 6,
        score_threshold: float | None = None,
        category: str | None = None,
        jurisdiction: str | None = None,
        document_id: str | None = None,
        active_only: bool = True,
    ) -> list[RetrievedChunk]:
        """Perform metadata-filtered similarity search and return ranked chunks."""
