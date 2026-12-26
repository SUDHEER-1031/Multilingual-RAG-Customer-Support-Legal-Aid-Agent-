from pathlib import Path
import sys

import pytest
from qdrant_client import QdrantClient

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.services.embeddings.base import EmbeddingProvider
from app.services.ingestion.chunker import chunk_extracted_document
from app.services.ingestion.pdf_extractor import extract_pdf_content
from app.services.ingestion.validator import sanitize_filename, validate_pdf_upload
from app.services.vectorstore.qdrant_store import QdrantVectorStoreService


class DeterministicTestEmbedder(EmbeddingProvider):
    """Deterministic 8-dimensional bag-of-characters/keywords embedder for offline unit tests."""

    KEYWORDS = [
        ("farmer", "kisan", "agriculture", "land"),
        ("legal", "nalsa", "advocate", "court", "helpline"),
        ("rti", "information", "pio", "appeal"),
        ("consumer", "edaakhil", "commission", "lakh"),
        ("aadhaar", "bank", "kyc", "dbt"),
        ("income", "women", "child", "eligibility"),
        ("fee", "days", "hours", "timeline"),
        ("portal", "application", "register", "document"),
    ]

    @property
    def dimension(self) -> int:
        return len(self.KEYWORDS)

    def _embed_one(self, text: str) -> list[float]:
        lowered = text.lower()
        vec = [
            float(sum(1 for kw in group if kw in lowered)) + 0.05
            for group in self.KEYWORDS
        ]
        norm = sum(x * x for x in vec) ** 0.5
        return [x / norm for x in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed_one(text)


def test_password_hashing_and_jwt_roundtrip():
    hashed = hash_password("CitizenPass#2026")
    assert hashed != "CitizenPass#2026"
    assert verify_password("CitizenPass#2026", hashed) is True
    assert verify_password("WrongPassword", hashed) is False

    import uuid
    uid = uuid.uuid4()
    token = create_access_token(uid, "admin")
    payload = decode_access_token(token)
    assert payload["sub"] == str(uid)
    assert payload["role"] == "admin"


def test_pdf_upload_validation_rejects_bad_files():
    with pytest.raises(Exception) as exc1:
        validate_pdf_upload("notes.txt", "text/plain", b"%PDF-1.4 fake")
    assert "Only PDF files" in str(exc1.value)

    with pytest.raises(Exception) as exc2:
        validate_pdf_upload("spoof.pdf", "application/pdf", b"not-a-pdf-header")
    assert "signature" in str(exc2.value).lower()

    with pytest.raises(Exception) as exc3:
        validate_pdf_upload("empty.pdf", "application/pdf", b"")
    assert "empty" in str(exc3.value).lower()

    assert sanitize_filename("../../evil/my scheme?.pdf") == "my_scheme_.pdf"


def test_sample_pdf_extraction_chunking_and_qdrant_filtering(tmp_path):
    sample_dir = Path(__file__).resolve().parents[3] / "sample_docs"
    sys.path.insert(0, str(sample_dir))
    import generate_sample_pdfs

    generated = generate_sample_pdfs.generate_all(tmp_path)
    pm_kisan_pdf = next(p for p in generated if "pm_kisan" in p.name)
    raw_bytes = pm_kisan_pdf.read_bytes()

    validation = validate_pdf_upload(pm_kisan_pdf.name, "application/pdf", raw_bytes)
    assert validation.page_count == 2

    extracted = extract_pdf_content(raw_bytes)
    assert extracted.page_count == 2
    assert any(b.source_type == "text" and b.page_number == 1 for b in extracted.blocks)
    assert any(b.source_type == "table" and b.page_number == 2 for b in extracted.blocks)

    chunks = chunk_extracted_document(
        extracted,
        document_id="doc-pmkisan-1",
        document_name="PM-KISAN Reference Guide",
        version_number=1,
        category="government_scheme",
        jurisdiction="Central",
        language="en",
        publication_date="2025-02-01",
    )
    assert len(chunks) >= 2
    assert all(c.metadata["document_name"] == "PM-KISAN Reference Guide" for c in chunks)
    assert any(c.metadata["page_number"] == 2 for c in chunks)

    embedder = DeterministicTestEmbedder()
    qdrant = QdrantVectorStoreService(
        client=QdrantClient(":memory:"),
        collection_name="test_nyayamitra",
        vector_size=embedder.dimension,
        create_payload_indexes=False,
    )
    vectors = embedder.embed_documents([c.text for c in chunks])
    upserted = qdrant.upsert_chunks(chunks, vectors)
    assert upserted == len(chunks)

    # Search with matching category
    q_vec = embedder.embed_query("farmer land kisan aadhaar")
    hits = qdrant.search(q_vec, limit=3, category="government_scheme")
    assert len(hits) >= 1
    assert hits[0].document_id == "doc-pmkisan-1"

    # Non-matching category filter returns 0
    empty_hits = qdrant.search(q_vec, limit=3, category="legal_aid")
    assert empty_hits == []

    # Deactivating vectors hides old version when active_only=True
    qdrant.deactivate_document_vectors("doc-pmkisan-1")
    assert qdrant.search(q_vec, limit=3, active_only=True) == []

    # Deleting vectors clears storage cleanly
    qdrant.delete_document_vectors("doc-pmkisan-1")
    assert qdrant.search(q_vec, limit=3, active_only=False) == []
