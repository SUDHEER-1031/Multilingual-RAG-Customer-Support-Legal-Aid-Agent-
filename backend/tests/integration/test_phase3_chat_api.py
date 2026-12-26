from pathlib import Path

from fastapi.testclient import TestClient
from qdrant_client import QdrantClient
from sqlalchemy.orm import sessionmaker

from app.api.v1.chat import get_rag_pipeline
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import build_engine, get_db
from app.main import create_app
from app.services.ingestion.chunker import DocumentChunk
from app.services.rag.pipeline import RAGPipeline
from app.services.vectorstore.qdrant_store import QdrantVectorStoreService
from tests.unit.test_phase2_auth_and_ingestion import DeterministicTestEmbedder
from tests.unit.test_phase3_rag_and_guardrails import FakeLLMGenerator


def test_chat_persistence_and_history_endpoints(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "phase3_chat.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("RAG_SCORE_THRESHOLD", "0.10")
    get_settings.cache_clear()

    engine = build_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    embedder = DeterministicTestEmbedder()
    qdrant = QdrantVectorStoreService(
        client=QdrantClient(":memory:"),
        collection_name="phase3_api_test",
        vector_size=embedder.dimension,
        create_payload_indexes=False,
    )
    doc_id = "22222222-2222-2222-2222-222222222222"
    chunk = DocumentChunk(
        text="NALSA Section 12 provides free legal aid and helpline 15100 for women, children, SC/ST.",
        metadata={
            "document_id": doc_id,
            "document_name": "NALSA Legal Aid Handbook",
            "version_number": 1,
            "is_active": True,
            "category": "legal_aid",
            "jurisdiction": "Central",
            "language": "en",
            "publication_date": "2026-01-15",
            "official_url": "https://nalsa.gov.in",
            "page_number": 1,
            "section_title": "Free Legal Aid",
            "source_type": "text",
            "chunk_index": 0,
        },
    )
    qdrant.upsert_chunks([chunk], embedder.embed_documents([chunk.text]))

    test_pipeline = RAGPipeline(
        embedding_provider=embedder,
        vector_store=qdrant,
        llm_generator=FakeLLMGenerator(),
    )

    app = create_app()

    def override_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_rag_pipeline] = lambda: test_pipeline

    with TestClient(app) as client:
        # Register user
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Asha Rao",
                "email": "asha@nyayamitra.org",
                "password": "Password123!",
                "preferred_language": "hi",
            },
        )
        assert reg.status_code == 201
        headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

        # Ask in Hindi under legal module
        ask1 = client.post(
            "/api/v1/chat/ask",
            headers=headers,
            json={
                "question": "मुफ्त कानूनी सहायता पाने की पात्रता क्या है?",
                "preferred_language": "auto",
                "module": "legal",
            },
        )
        assert ask1.status_code == 200
        body1 = ask1.json()
        assert body1["response_language"] == "hi"
        assert body1["is_grounded"] is True
        assert body1["disclaimer"] is not None
        assert len(body1["citations"]) == 1
        conv_id = body1["conversation_id"]
        assert conv_id is not None

        # Follow-up question in same conversation
        ask2 = client.post(
            "/api/v1/chat/ask",
            headers=headers,
            json={
                "question": "What is the helpline number?",
                "conversation_id": conv_id,
                "preferred_language": "en",
                "module": "legal",
            },
        )
        assert ask2.status_code == 200
        assert ask2.json()["conversation_id"] == conv_id

        # List & read conversation history
        hist = client.get("/api/v1/history/conversations", headers=headers)
        assert hist.status_code == 200
        assert len(hist.json()) == 1
        assert hist.json()[0]["message_count"] == 4

        detail = client.get(f"/api/v1/history/conversations/{conv_id}", headers=headers)
        assert detail.status_code == 200
        assert len(detail.json()["messages"]) == 4

        # Delete conversation
        deleted = client.delete(f"/api/v1/history/conversations/{conv_id}", headers=headers)
        assert deleted.status_code == 204
        assert client.get("/api/v1/history/conversations", headers=headers).json() == []

    get_settings.cache_clear()
