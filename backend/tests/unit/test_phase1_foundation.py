from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.core.config import Settings
from app.db.base import Base
from app.db.session import build_engine
import app.db.models  # noqa: F401
from app.main import create_app


def test_settings_defaults_and_helpers():
    settings = Settings(
        database_url="sqlite:///./test_phase1.db",
        cors_origins="http://localhost:3000, https://example.com",
        openai_api_key="",
        max_upload_mb=10,
    )
    assert settings.is_sqlite is True
    assert settings.is_openai_configured is False
    assert settings.max_upload_bytes == 10 * 1024 * 1024
    assert settings.cors_origins_list == ["http://localhost:3000", "https://example.com"]


def test_database_schema_creates_all_tables(tmp_path):
    db_file = tmp_path / "schema_test.db"
    engine = build_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    expected = {
        "users",
        "document_categories",
        "documents",
        "document_versions",
        "schemes",
        "conversations",
        "messages",
        "message_citations",
        "eligibility_checks",
        "evaluation_runs",
    }
    assert expected.issubset(tables)


def test_health_endpoint_with_sqlite_override(tmp_path, monkeypatch):
    db_file = tmp_path / "health_test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("OPENAI_API_KEY", "")

    from app.core.config import get_settings
    from app.db.session import get_db
    from sqlalchemy.orm import sessionmaker

    get_settings.cache_clear()
    test_engine = build_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    app = create_app()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert body["database"]["status"] == "connected"
        assert body["ai"]["openai_configured"] is False
    get_settings.cache_clear()
