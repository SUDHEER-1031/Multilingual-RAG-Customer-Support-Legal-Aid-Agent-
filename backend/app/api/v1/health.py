from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict:
    """Report application, database, vector store, and AI integration readiness."""
    settings = get_settings()
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - surfaced in health diagnostics
        db_status = f"error: {type(exc).__name__}"

    qdrant_mode = "remote" if settings.qdrant_url.strip() else "embedded_local"
    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "database": {
            "status": db_status,
            "dialect": "sqlite" if settings.is_sqlite else "postgresql",
        },
        "vector_store": {
            "provider": "qdrant",
            "mode": qdrant_mode,
            "collection": settings.qdrant_collection,
        },
        "ai": {
            "openai_configured": settings.is_openai_configured,
            "chat_model": settings.openai_chat_model,
            "embedding_model": settings.openai_embedding_model,
            "whisper_model": settings.openai_whisper_model,
        },
    }
