import uuid
from functools import lru_cache
from pathlib import Path

from langchain_core.embeddings import Embeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.core.config import get_settings
from app.services.ingestion.chunker import DocumentChunk
from app.services.vectorstore.base import RetrievedChunk, VectorStoreService


class QdrantVectorStoreService(VectorStoreService):
    """Qdrant vector store integration with payload filtering and version control."""

    def __init__(
        self,
        client: QdrantClient,
        collection_name: str,
        vector_size: int = 1536,
        create_payload_indexes: bool = True,
    ) -> None:
        self.client = client
        self.collection_name = collection_name
        self.vector_size = vector_size
        self.create_payload_indexes = create_payload_indexes

    def ensure_collection(self, vector_size: int | None = None) -> None:
        size = vector_size or self.vector_size
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in existing:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=size,
                    distance=models.Distance.COSINE,
                ),
            )
            if self.create_payload_indexes:
                for field_name, schema in [
                    ("document_id", models.PayloadSchemaType.KEYWORD),
                    ("category", models.PayloadSchemaType.KEYWORD),
                    ("jurisdiction", models.PayloadSchemaType.KEYWORD),
                    ("language", models.PayloadSchemaType.KEYWORD),
                    ("is_active", models.PayloadSchemaType.BOOL),
                    ("version_number", models.PayloadSchemaType.INTEGER),
                ]:
                    try:
                        self.client.create_payload_index(
                            collection_name=self.collection_name,
                            field_name=field_name,
                            field_schema=schema,
                        )
                    except Exception:
                        pass

    def as_langchain_vector_store(self, embeddings: Embeddings) -> QdrantVectorStore:
        """Expose a LangChain QdrantVectorStore instance for extensible retrieval chains."""
        self.ensure_collection()
        return QdrantVectorStore(
            client=self.client,
            collection_name=self.collection_name,
            embedding=embeddings,
            content_payload_key="text",
        )

    def upsert_chunks(self, chunks: list[DocumentChunk], vectors: list[list[float]]) -> int:
        if not chunks:
            return 0
        self.ensure_collection(vector_size=len(vectors[0]))
        points: list[models.PointStruct] = []
        for chunk, vec in zip(chunks, vectors, strict=True):
            point_id = str(
                uuid.uuid5(
                    uuid.NAMESPACE_DNS,
                    f"{chunk.metadata['document_id']}:v{chunk.metadata['version_number']}:{chunk.metadata['chunk_index']}",
                )
            )
            payload = {**chunk.metadata, "text": chunk.text}
            points.append(models.PointStruct(id=point_id, vector=vec, payload=payload))

        self.client.upsert(collection_name=self.collection_name, points=points, wait=True)
        return len(points)

    def deactivate_document_vectors(self, document_id: str) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in existing:
            return
        doc_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=document_id),
                )
            ]
        )
        self.client.set_payload(
            collection_name=self.collection_name,
            payload={"is_active": False},
            points=models.FilterSelector(filter=doc_filter),
            wait=True,
        )

    def delete_document_vectors(self, document_id: str) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in existing:
            return
        doc_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=document_id),
                )
            ]
        )
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(filter=doc_filter),
            wait=True,
        )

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
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in existing:
            return []

        conditions: list[models.FieldCondition] = []
        if active_only:
            conditions.append(
                models.FieldCondition(key="is_active", match=models.MatchValue(value=True))
            )
        if category:
            conditions.append(
                models.FieldCondition(key="category", match=models.MatchValue(value=category))
            )
        if jurisdiction:
            conditions.append(
                models.FieldCondition(key="jurisdiction", match=models.MatchValue(value=jurisdiction))
            )
        if document_id:
            conditions.append(
                models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))
            )

        query_filter = models.Filter(must=conditions) if conditions else None
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
            score_threshold=score_threshold,
            with_payload=True,
        )

        results: list[RetrievedChunk] = []
        for point in response.points:
            payload = point.payload or {}
            results.append(
                RetrievedChunk(
                    chunk_id=str(point.id),
                    text=str(payload.get("text", "")),
                    score=float(point.score or 0.0),
                    document_id=str(payload.get("document_id", "")),
                    document_name=str(payload.get("document_name", "Unknown Document")),
                    page_number=int(payload.get("page_number", 1)),
                    section_title=payload.get("section_title"),
                    category=payload.get("category"),
                    jurisdiction=payload.get("jurisdiction"),
                    language=payload.get("language"),
                    publication_date=payload.get("publication_date"),
                    official_url=payload.get("official_url"),
                    version_number=int(payload.get("version_number", 1)),
                    source_type=str(payload.get("source_type", "text")),
                    metadata=payload,
                )
            )
        return results


@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:
    """Create a QdrantClient for remote URL or local embedded disk persistence."""
    settings = get_settings()
    if settings.qdrant_url.strip():
        return QdrantClient(
            url=settings.qdrant_url.strip(),
            api_key=settings.qdrant_api_key.strip() or None,
        )
    local_path = Path(settings.qdrant_path).resolve()
    local_path.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(local_path))


def get_vector_store() -> QdrantVectorStoreService:
    """Return the configured QdrantVectorStoreService."""
    settings = get_settings()
    return QdrantVectorStoreService(
        client=get_qdrant_client(),
        collection_name=settings.qdrant_collection,
        vector_size=settings.openai_embedding_dim,
        create_payload_indexes=bool(settings.qdrant_url.strip()),
    )
