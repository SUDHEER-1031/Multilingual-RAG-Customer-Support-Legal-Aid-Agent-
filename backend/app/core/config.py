from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env files."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "NyayaMitra AI"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Security & JWT
    secret_key: str = Field(
        default="dev-only-insecure-secret-key-change-in-production-32bytes",
        min_length=16,
    )
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    seed_default_admin: bool = False
    default_admin_email: str = "admin@nyayamitra.example"
    default_admin_password: str = "ChangeMeAdmin123!"

    # Database (PostgreSQL primary; SQLite supported for isolated test/dev)
    database_url: str = "postgresql+psycopg://nyayamitra:nyayamitra_dev_pass@localhost:5432/nyayamitra"

    # Qdrant Vector Database
    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_path: str = "./qdrant_data"
    qdrant_collection: str = "nyayamitra_chunks"

    # OpenAI API
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    openai_embedding_dim: int = 1536
    openai_whisper_model: str = "whisper-1"
    openai_tts_model: str = "tts-1"
    openai_tts_voice: str = "alloy"

    # RAG & Ingestion
    chunk_size: int = 900
    chunk_overlap: int = 180
    rag_top_k: int = 6
    rag_score_threshold: float = 0.32
    document_stale_days: int = 365
    max_context_turns: int = 6

    # Storage
    storage_backend: str = "local"  # local | s3
    local_storage_path: str = "./storage/pdfs"
    max_upload_mb: int = 25
    aws_region: str = "ap-south-1"
    aws_s3_bucket: str = ""

    # Rate limits
    rate_limit_auth: str = "20/minute"
    rate_limit_chat: str = "30/minute"
    rate_limit_voice: str = "20/minute"
    rate_limit_upload: str = "15/minute"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_openai_configured(self) -> bool:
        key = self.openai_api_key.strip()
        return bool(key) and not key.startswith("your-")

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.strip().lower().startswith("sqlite")

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def resolved_storage_path(self) -> Path:
        return Path(self.local_storage_path).resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
