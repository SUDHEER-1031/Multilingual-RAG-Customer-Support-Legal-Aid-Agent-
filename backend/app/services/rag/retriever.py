from abc import ABC, abstractmethod
from collections import defaultdict
from typing import Sequence

from app.services.vectorstore.base import RetrievedChunk, VectorStoreService
from app.services.embeddings.base import EmbeddingProvider


class BaseRetriever(ABC):
    """Modular retriever interface allowing dense, hybrid, and reranked strategies."""

    @abstractmethod
    def retrieve(
        self,
        queries: Sequence[str],
        *,
        top_k: int = 6,
        score_threshold: float = 0.32,
        category: str | None = None,
        jurisdiction: str | None = None,
        document_id: str | None = None,
    ) -> list[RetrievedChunk]:
        """Retrieve and rank chunks across one or more query formulations."""


class BaseReranker(ABC):
    """Pluggable reranker hook for cross-encoder or LLM reranking."""

    @abstractmethod
    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        """Reorder retrieved chunks by relevance."""


class PassThroughReranker(BaseReranker):
    """Default reranker preserving retrieval order."""

    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        return chunks[:top_k]


def reciprocal_rank_fusion(
    ranked_lists: Sequence[list[RetrievedChunk]],
    *,
    k: int = 60,
    top_n: int = 10,
) -> list[RetrievedChunk]:
    """
    Merge multiple ranked chunk lists using Reciprocal Rank Fusion (RRF),
    preserving each chunk's maximum similarity score for threshold inspection.
    """
    rrf_scores: dict[str, float] = defaultdict(float)
    best_chunk: dict[str, RetrievedChunk] = {}

    for chunk_list in ranked_lists:
        for rank, chunk in enumerate(chunk_list, start=1):
            key = f"{chunk.document_id}:v{chunk.version_number}:{chunk.page_number}:{chunk.chunk_id}"
            rrf_scores[key] += 1.0 / (k + rank)
            if key not in best_chunk or chunk.score > best_chunk[key].score:
                best_chunk[key] = chunk

    ordered_keys = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
    return [best_chunk[key] for key in ordered_keys[:top_n]]


class DenseQdrantRetriever(BaseRetriever):
    """Dense vector retriever backed by Qdrant with cross-lingual multi-query fusion."""

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStoreService,
        reranker: BaseReranker | None = None,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store
        self.reranker = reranker or PassThroughReranker()

    def retrieve(
        self,
        queries: Sequence[str],
        *,
        top_k: int = 6,
        score_threshold: float = 0.32,
        category: str | None = None,
        jurisdiction: str | None = None,
        document_id: str | None = None,
    ) -> list[RetrievedChunk]:
        clean_queries = [q.strip() for q in queries if q and q.strip()]
        if not clean_queries:
            return []

        ranked_lists: list[list[RetrievedChunk]] = []
        for query_text in clean_queries:
            q_vec = self.embedding_provider.embed_query(query_text)
            hits = self.vector_store.search(
                q_vec,
                limit=top_k,
                score_threshold=score_threshold,
                category=category,
                jurisdiction=jurisdiction,
                document_id=document_id,
                active_only=True,
            )
            if hits:
                ranked_lists.append(hits)

        if not ranked_lists:
            return []

        if len(ranked_lists) == 1:
            merged = ranked_lists[0]
        else:
            merged = reciprocal_rank_fusion(ranked_lists, top_n=max(top_k * 2, 10))

        primary_query = clean_queries[0]
        return self.reranker.rerank(primary_query, merged, top_k=top_k)
