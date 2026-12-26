from pathlib import Path
import sys

from fastapi.testclient import TestClient
from qdrant_client import QdrantClient
from sqlalchemy.orm import sessionmaker

from app.api.v1.chat import get_rag_pipeline
from app.api.v1.voice import get_speech_service
from app.core.config import get_settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.models import User
from app.db.session import build_engine, get_db
from app.main import create_app
from app.services.ingestion.chunker import DocumentChunk
from app.services.rag.pipeline import RAGPipeline
from app.services.vectorstore.qdrant_store import QdrantVectorStoreService
from app.services.vectorstore.qdrant_store import get_qdrant_client
from app.services.voice.speech import BaseSpeechService
from tests.unit.test_phase2_auth_and_ingestion import DeterministicTestEmbedder
from tests.unit.test_phase3_rag_and_guardrails import FakeLLMGenerator


class FakeSpeechService(BaseSpeechService):
    def transcribe(self, audio_bytes: bytes, filename: str, language_hint: str | None = None):
        assert len(audio_bytes) > 0
        return "రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి.", "te", "whisper-1"

    def synthesize(self, text: str, language: str = "en") -> bytes:
        return b"ID3-fake-mp3-bytes"


def test_schemes_eligibility_legal_and_voice_endpoints(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "phase4.db"
    storage_dir = tmp_path / "pdfs"
    qdrant_dir = tmp_path / "qdrant"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("LOCAL_STORAGE_PATH", str(storage_dir))
    monkeypatch.setenv("QDRANT_PATH", str(qdrant_dir))
    monkeypatch.setenv("QDRANT_URL", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("RAG_SCORE_THRESHOLD", "0.10")
    get_settings.cache_clear()
    get_qdrant_client.cache_clear()

    engine = build_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    with TestingSession() as db:
        db.add(
            User(
                email="admin@nyayamitra.org",
                full_name="Admin User",
                password_hash=hash_password("AdminPass123!"),
                role="admin",
            )
        )
        db.commit()

    embedder = DeterministicTestEmbedder()
    qdrant = QdrantVectorStoreService(
        client=QdrantClient(":memory:"),
        collection_name="phase4_test",
        vector_size=embedder.dimension,
        create_payload_indexes=False,
    )
    chunk = DocumentChunk(
        text="NALSA free legal aid helpline 15100 under Section 12 Legal Services Authorities Act.",
        metadata={
            "document_id": "33333333-3333-3333-3333-333333333333",
            "document_name": "NALSA Legal Aid Handbook",
            "version_number": 1,
            "is_active": True,
            "category": "legal_aid",
            "jurisdiction": "Central",
            "language": "en",
            "publication_date": "2026-01-15",
            "official_url": "https://nalsa.gov.in",
            "page_number": 1,
            "section_title": "Section 12",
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
    app.dependency_overrides[get_speech_service] = lambda: FakeSpeechService()

    with TestClient(app) as client:
        # 1. Admin logs in and uploads PM-KISAN PDF
        login = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@nyayamitra.org", "password": "AdminPass123!"},
        )
        admin_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        sample_dir = Path(__file__).resolve().parents[3] / "sample_docs"
        sys.path.insert(0, str(sample_dir))
        import generate_sample_pdfs

        pdfs = generate_sample_pdfs.generate_all(tmp_path / "gen")
        pm_kisan_pdf = next(p for p in pdfs if "pm_kisan" in p.name)
        nalsa_pdf = next(p for p in pdfs if "nalsa" in p.name)

        with pm_kisan_pdf.open("rb") as f:
            up1 = client.post(
                "/api/v1/admin/documents/upload",
                headers=admin_headers,
                files={"file": (pm_kisan_pdf.name, f, "application/pdf")},
                data={
                    "title": "PM-KISAN Scheme Reference Guide",
                    "category": "government_scheme",
                    "jurisdiction": "Central",
                    "language": "en",
                    "publication_date": "2025-02-01",
                    "official_url": "https://pmkisan.gov.in",
                },
            )
        assert up1.status_code == 201
        pm_doc_id = up1.json()["id"]

        with nalsa_pdf.open("rb") as f:
            up2 = client.post(
                "/api/v1/admin/documents/upload",
                headers=admin_headers,
                files={"file": (nalsa_pdf.name, f, "application/pdf")},
                data={
                    "title": "NALSA Free Legal Aid Handbook",
                    "category": "legal_aid",
                    "jurisdiction": "Central",
                    "language": "en",
                    "publication_date": "2025-01-15",
                    "official_url": "https://nalsa.gov.in",
                },
            )
        assert up2.status_code == 201

        # 2. Extract structured scheme card deterministically from real PDF
        ext_resp = client.post(
            f"/api/v1/schemes/admin/extract/{pm_doc_id}?mode=deterministic",
            headers=admin_headers,
        )
        assert ext_resp.status_code == 201
        scheme = ext_resp.json()
        assert scheme["official_url"] == "https://pmkisan.gov.in"
        assert len(scheme["required_documents"]) >= 2
        assert len(scheme["application_steps"]) >= 2
        assert len(scheme["eligibility_criteria"]) >= 1
        scheme_id = scheme["id"]

        # 3. Search schemes & evaluate preliminary eligibility
        search_resp = client.get("/api/v1/schemes?q=PM-KISAN")
        assert search_resp.status_code == 200
        assert len(search_resp.json()) == 1

        answers = {c["key"]: True for c in scheme["eligibility_criteria"]}
        elig_resp = client.post(
            f"/api/v1/schemes/{scheme_id}/check-eligibility",
            json={"answers": answers, "language": "en"},
        )
        assert elig_resp.status_code == 200
        elig_body = elig_resp.json()
        assert elig_body["preliminary_match"] is True
        assert "NEVER an official eligibility confirmation" in elig_body["notice"]

        # 4. Legal overview & legal ask
        legal_ov = client.get("/api/v1/legal/overview?language=te")
        assert legal_ov.status_code == 200
        assert len(legal_ov.json()["documents"]) == 1
        assert "NALSA" in legal_ov.json()["disclaimer"]

        legal_ask = client.post(
            "/api/v1/legal/ask",
            json={"question": "How do I contact free legal aid?", "preferred_language": "en"},
        )
        assert legal_ask.status_code == 200
        assert legal_ask.json()["disclaimer"] is not None

        # 5. Voice transcribe & synthesize
        tr_resp = client.post(
            "/api/v1/voice/transcribe",
            files={"audio": ("query.webm", b"fake-audio-bytes", "audio/webm")},
            data={"language": "auto"},
        )
        assert tr_resp.status_code == 200
        assert tr_resp.json()["detected_language"] == "te"

        tts_resp = client.post(
            "/api/v1/voice/synthesize",
            json={"text": "Hello citizen", "language": "en"},
        )
        assert tts_resp.status_code == 200
        assert tts_resp.headers["content-type"] == "audio/mpeg"

    get_settings.cache_clear()
    get_qdrant_client.cache_clear()
