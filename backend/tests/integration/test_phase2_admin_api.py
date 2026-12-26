from pathlib import Path
import sys

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.models import User
from app.db.session import build_engine, get_db
from app.main import create_app
from app.services.vectorstore.qdrant_store import get_qdrant_client


def _setup_test_client(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "phase2_api.db"
    storage_dir = tmp_path / "pdfs"
    qdrant_dir = tmp_path / "qdrant"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("LOCAL_STORAGE_PATH", str(storage_dir))
    monkeypatch.setenv("QDRANT_PATH", str(qdrant_dir))
    monkeypatch.setenv("QDRANT_URL", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    get_settings.cache_clear()
    get_qdrant_client.cache_clear()

    engine = build_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    with TestingSession() as db:
        db.add(
            User(
                email="admin@nyayamitra.org",
                full_name="Test Admin",
                password_hash=hash_password("AdminPass123!"),
                role="admin",
            )
        )
        db.commit()

    app = create_app()

    def override_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    return TestClient(app), TestingSession


def test_rbac_and_admin_document_lifecycle(tmp_path, monkeypatch):
    client, TestingSession = _setup_test_client(tmp_path, monkeypatch)

    with client:
        # 1. Register normal user
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Citizen User",
                "email": "citizen@nyayamitra.org",
                "password": "UserPass123!",
                "preferred_language": "te",
            },
        )
        assert reg.status_code == 201
        user_token = reg.json()["access_token"]
        assert reg.json()["user"]["role"] == "user"

        # 2. Normal user is blocked from admin endpoints (RBAC)
        forbidden = client.get(
            "/api/v1/admin/documents",
            headers={"Authorization": f"Bearer {user_token}"},
        )
        assert forbidden.status_code == 403

        # 3. Login as admin
        admin_login = client.post(
            "/api/v1/auth/login",
            json={"email": "admin@nyayamitra.org", "password": "AdminPass123!"},
        )
        assert admin_login.status_code == 200
        admin_token = admin_login.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}

        # 4. Generate a valid PDF and upload without OPENAI_API_KEY
        # Expects PDF saved + extracted cleanly, and indexing status explicitly marked 'failed' with clear diagnostic
        sample_dir = Path(__file__).resolve().parents[3] / "sample_docs"
        sys.path.insert(0, str(sample_dir))
        import generate_sample_pdfs

        pdfs = generate_sample_pdfs.generate_all(tmp_path / "generated")
        pdf_path = pdfs[0]

        with pdf_path.open("rb") as f:
            upload_resp = client.post(
                "/api/v1/admin/documents/upload",
                headers=admin_headers,
                files={"file": (pdf_path.name, f, "application/pdf")},
                data={
                    "title": "PM-KISAN Guide",
                    "category": "government_scheme",
                    "jurisdiction": "Central",
                    "language": "en",
                    "publication_date": "2025-02-01",
                },
            )
        assert upload_resp.status_code == 201
        doc_data = upload_resp.json()
        assert doc_data["status"] == "failed"
        assert "OPENAI_API_KEY" in (doc_data["error_message"] or "")
        doc_id = doc_data["id"]

        # 5. Public PDF detail & file streaming work even before embedding
        detail_resp = client.get(f"/api/v1/documents/{doc_id}")
        assert detail_resp.status_code == 200
        assert detail_resp.json()["page_count"] == 2

        file_resp = client.get(f"/api/v1/documents/{doc_id}/file")
        assert file_resp.status_code == 200
        assert file_resp.headers["content-type"] == "application/pdf"
        assert file_resp.content.startswith(b"%PDF-")

        # 6. Admin categories CRUD
        cat_resp = client.post(
            "/api/v1/admin/categories",
            headers=admin_headers,
            json={"slug": "state_welfare", "display_name": "State Welfare", "description": "State schemes"},
        )
        assert cat_resp.status_code == 201

        # 7. Admin delete document cleans DB & storage
        del_resp = client.delete(f"/api/v1/admin/documents/{doc_id}", headers=admin_headers)
        assert del_resp.status_code == 204
        assert client.get(f"/api/v1/documents/{doc_id}").status_code == 404

    get_settings.cache_clear()
    get_qdrant_client.cache_clear()
