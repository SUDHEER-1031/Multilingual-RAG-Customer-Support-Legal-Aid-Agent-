import datetime as dt

from qdrant_client import QdrantClient

from app.services.ingestion.chunker import DocumentChunk
from app.services.rag.citation import verify_and_enrich_citations
from app.services.rag.language import detect_language, resolve_target_language
from app.services.rag.llm_client import BaseLLMGenerator
from app.services.rag.pipeline import RAGPipeline
from app.services.rag.prompts import CitedSourceRef, RAGStructuredOutput
from app.services.rag.retriever import DenseQdrantRetriever, reciprocal_rank_fusion
from app.services.vectorstore.base import RetrievedChunk
from app.services.vectorstore.qdrant_store import QdrantVectorStoreService
from tests.unit.test_phase2_auth_and_ingestion import DeterministicTestEmbedder


class FakeLLMGenerator(BaseLLMGenerator):
    """Deterministic LLM double for testing RAG grounding, citations, and multilingual responses."""

    def __init__(self, *, inject_hallucinated_citation: bool = False) -> None:
        self.called_generate = False
        self.inject_hallucinated_citation = inject_hallucinated_citation

    def prepare_search_queries(self, question, history, detected_lang):
        if detected_lang in ("te", "hi"):
            return [question, "farmer land kisan scheme aadhaar legal helpline"]
        return [question]

    def generate_grounded_answer(self, question, chunks, target_lang, module, history):
        self.called_generate = True
        top = chunks[0]
        cites = [
            CitedSourceRef(
                document_id=top.document_id,
                document_name=top.document_name,
                page_number=top.page_number,
                section_title=top.section_title,
                quote=top.text[:120],
            )
        ]
        if self.inject_hallucinated_citation:
            cites.append(
                CitedSourceRef(
                    document_id="00000000-0000-0000-0000-999999999999",
                    document_name="Fabricated Act 2099",
                    page_number=42,
                    quote="Invented claim",
                )
            )
        answer_map = {
            "te": "పీఎం-కిసాన్ పథకం కింద అర్హులైన రైతు కుటుంబాలకు సంవత్సరానికి రూ. 6,000 సహాయం అందుతుంది.",
            "hi": "पीएम-किसान योजना के तहत पात्र किसान परिवारों को प्रति वर्ष 6,000 रुपये की सहायता मिलती है।",
            "en": "Under PM-KISAN, eligible landholding farmer families receive Rs. 6,000 per year.",
        }
        return RAGStructuredOutput(
            answer=answer_map[target_lang],
            official_facts=f"Rs. 6,000/year in three installments [{top.document_name}, Page {top.page_number}]",
            ai_explanation="Direct Benefit Transfer is sent to Aadhaar-linked bank accounts.",
            insufficient_evidence=False,
            cited_sources=cites,
            detected_jurisdiction="Central",
        )


def test_multilingual_language_detection_and_resolution():
    assert detect_language("రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి.") == "te"
    assert detect_language("मुफ्त कानूनी सहायता कैसे प्राप्त करें?") == "hi"
    assert detect_language("What is PM-KISAN eligibility?") == "en"

    assert resolve_target_language("రైతులకు పథకాలు", "auto") == ("te", "te")
    assert resolve_target_language("రైతులకు పథకాలు", "en") == ("te", "en")


def test_zero_hallucination_refusal_when_no_chunks_meet_threshold(monkeypatch):
    monkeypatch.setenv("RAG_SCORE_THRESHOLD", "0.99")
    from app.core.config import get_settings
    get_settings.cache_clear()

    embedder = DeterministicTestEmbedder()
    qdrant = QdrantVectorStoreService(
        client=QdrantClient(":memory:"),
        collection_name="test_refusal",
        vector_size=embedder.dimension,
        create_payload_indexes=False,
    )
    llm = FakeLLMGenerator()
    pipeline = RAGPipeline(embedding_provider=embedder, vector_store=qdrant, llm_generator=llm)

    res = pipeline.answer_question(
        question="రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి.",
        preferred_language="auto",
        module="legal",
    )
    assert res.is_grounded is False
    assert res.detected_language == "te"
    assert res.response_language == "te"
    assert res.citations == []
    assert llm.called_generate is False
    assert "ధృవీకరించలేకపోయాము" in res.answer
    assert res.disclaimer is not None
    get_settings.cache_clear()


def test_grounded_rag_filters_hallucinated_citations_and_warns_outdated(monkeypatch):
    monkeypatch.setenv("RAG_SCORE_THRESHOLD", "0.10")
    monkeypatch.setenv("DOCUMENT_STALE_DAYS", "30")
    from app.core.config import get_settings
    get_settings.cache_clear()

    embedder = DeterministicTestEmbedder()
    qdrant = QdrantVectorStoreService(
        client=QdrantClient(":memory:"),
        collection_name="test_grounded",
        vector_size=embedder.dimension,
        create_payload_indexes=False,
    )
    old_date = (dt.date.today() - dt.timedelta(days=500)).isoformat()
    doc_id = "11111111-1111-1111-1111-111111111111"
    chunk = DocumentChunk(
        text="PM-KISAN farmer land scheme provides Rs. 6,000 per year with Aadhaar e-KYC.",
        metadata={
            "document_id": doc_id,
            "document_name": "PM-KISAN Official Guidelines",
            "version_number": 1,
            "is_active": True,
            "category": "government_scheme",
            "jurisdiction": "Central",
            "language": "en",
            "publication_date": old_date,
            "official_url": "https://pmkisan.gov.in",
            "page_number": 1,
            "section_title": "Scheme Overview",
            "source_type": "text",
            "chunk_index": 0,
        },
    )
    qdrant.upsert_chunks([chunk], embedder.embed_documents([chunk.text]))

    llm = FakeLLMGenerator(inject_hallucinated_citation=True)
    pipeline = RAGPipeline(
        embedding_provider=embedder,
        vector_store=qdrant,
        retriever=DenseQdrantRetriever(embedder, qdrant),
        llm_generator=llm,
    )
    res = pipeline.answer_question(
        question="రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి.",
        preferred_language="auto",
    )
    assert res.is_grounded is True
    assert res.response_language == "te"
    assert len(res.citations) == 1
    assert res.citations[0].document_id == doc_id
    assert res.citations[0].document_name == "PM-KISAN Official Guidelines"
    assert res.is_outdated_warning is True
    assert res.outdated_notice is not None
    get_settings.cache_clear()


def test_reciprocal_rank_fusion_merges_cross_lingual_results():
    c1 = RetrievedChunk("1", "A", 0.9, "docA", "Doc A", 1)
    c2 = RetrievedChunk("2", "B", 0.85, "docB", "Doc B", 2)
    c3 = RetrievedChunk("2", "B", 0.95, "docB", "Doc B", 2)

    merged = reciprocal_rank_fusion([[c1, c2], [c3, c1]], top_n=2)
    assert len(merged) == 2
    # Both appear in both lists; c3/c2 had higher score preserved
    scores_by_doc = {c.document_id: c.score for c in merged}
    assert scores_by_doc["docB"] == 0.95
