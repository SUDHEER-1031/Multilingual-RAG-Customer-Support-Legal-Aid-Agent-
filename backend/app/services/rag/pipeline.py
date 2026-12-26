from dataclasses import dataclass, field

from app.core.config import get_settings
from app.services.embeddings.base import EmbeddingProvider
from app.services.embeddings.openai_embed import OpenAIEmbeddingProvider
from app.services.rag.citation import VerifiedCitation, verify_and_enrich_citations
from app.services.rag.language import (
    SupportedLanguage,
    legal_disclaimer,
    missing_evidence_message,
    outdated_warning_note,
    resolve_target_language,
)
from app.services.rag.llm_client import BaseLLMGenerator, OpenAIRAGGenerator
from app.services.rag.retriever import BaseRetriever, DenseQdrantRetriever
from app.services.vectorstore.base import VectorStoreService
from app.services.vectorstore.qdrant_store import get_vector_store


@dataclass
class RAGAnswerResult:
    answer: str
    official_facts: str | None
    ai_explanation: str | None
    detected_language: SupportedLanguage
    response_language: SupportedLanguage
    is_grounded: bool
    is_outdated_warning: bool
    outdated_notice: str | None
    disclaimer: str | None
    citations: list[VerifiedCitation] = field(default_factory=list)
    retrieved_count: int = 0


class RAGPipeline:
    """Modular, hallucination-mitigated Multilingual RAG Pipeline."""

    def __init__(
        self,
        *,
        embedding_provider: EmbeddingProvider | None = None,
        vector_store: VectorStoreService | None = None,
        retriever: BaseRetriever | None = None,
        llm_generator: BaseLLMGenerator | None = None,
    ) -> None:
        self._embedder = embedding_provider or OpenAIEmbeddingProvider()
        self._vector_store = vector_store or get_vector_store()
        self._retriever = retriever or DenseQdrantRetriever(
            embedding_provider=self._embedder,
            vector_store=self._vector_store,
        )
        self._llm = llm_generator or OpenAIRAGGenerator()

    def answer_question(
        self,
        *,
        question: str,
        preferred_language: str | None = "auto",
        module: str = "chat",
        history: list[tuple[str, str]] | None = None,
        category: str | None = None,
        jurisdiction: str | None = None,
        document_id: str | None = None,
        score_threshold: float | None = None,
    ) -> RAGAnswerResult:
        settings = get_settings()
        detected_lang, target_lang = resolve_target_language(question, preferred_language)
        conv_history = history or []

        # 1. Contextualize follow-up query & expand cross-lingually when needed
        search_queries = self._llm.prepare_search_queries(
            question=question,
            history=conv_history,
            detected_lang=detected_lang,
        )

        # 2. Retrieve relevant passages with metadata filters & score threshold
        chunks = self._retriever.retrieve(
            search_queries,
            top_k=settings.rag_top_k,
            score_threshold=score_threshold if score_threshold is not None else settings.rag_score_threshold,
            category=category,
            jurisdiction=jurisdiction,
            document_id=document_id,
        )

        is_legal_context = module == "legal" or category == "legal_aid"

        # 3. Zero-hallucination short-circuit when no passage meets threshold
        if not chunks:
            return RAGAnswerResult(
                answer=missing_evidence_message(target_lang),
                official_facts=None,
                ai_explanation=None,
                detected_language=detected_lang,
                response_language=target_lang,
                is_grounded=False,
                is_outdated_warning=False,
                outdated_notice=None,
                disclaimer=legal_disclaimer(target_lang) if is_legal_context else None,
                citations=[],
                retrieved_count=0,
            )

        # 4. Generate grounded structured response
        generated = self._llm.generate_grounded_answer(
            question=question,
            chunks=chunks,
            target_lang=target_lang,
            module=module,
            history=conv_history,
        )

        if generated.insufficient_evidence:
            return RAGAnswerResult(
                answer=generated.answer.strip() or missing_evidence_message(target_lang),
                official_facts=None,
                ai_explanation=None,
                detected_language=detected_lang,
                response_language=target_lang,
                is_grounded=False,
                is_outdated_warning=False,
                outdated_notice=None,
                disclaimer=legal_disclaimer(target_lang) if is_legal_context else None,
                citations=[],
                retrieved_count=len(chunks),
            )

        # 5. Verify citations strictly against retrieved passages + check publication staleness
        verified_citations, is_outdated, oldest_date = verify_and_enrich_citations(
            generated.cited_sources,
            chunks,
        )

        if any(c.jurisdiction and "legal" in (c.document_name.lower()) for c in verified_citations):
            is_legal_context = True
        if any(chunk.category == "legal_aid" for chunk in chunks):
            is_legal_context = True

        outdated_note = outdated_warning_note(target_lang, oldest_date) if is_outdated else None
        disclaimer_text = legal_disclaimer(target_lang) if is_legal_context else None

        return RAGAnswerResult(
            answer=generated.answer.strip(),
            official_facts=generated.official_facts.strip() if generated.official_facts else None,
            ai_explanation=generated.ai_explanation.strip() if generated.ai_explanation else None,
            detected_language=detected_lang,
            response_language=target_lang,
            is_grounded=True,
            is_outdated_warning=is_outdated,
            outdated_notice=outdated_note,
            disclaimer=disclaimer_text,
            citations=verified_citations,
            retrieved_count=len(chunks),
        )
