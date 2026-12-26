from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.rate_limit import register_rate_limiter
from app.core.security import hash_password
from app.db.models import DocumentCategory, User
from app.db.session import SessionLocal

DEFAULT_CATEGORIES = [
    ("government_scheme", "Government Schemes", "Welfare schemes, subsidies, and citizen benefits"),
    ("legal_aid", "Legal Aid & Rights", "NALSA/SLSA legal aid, statutory rights, and legal procedures"),
    ("notification", "Official Notifications", "Gazette notifications, circulars, and policy updates"),
    ("guideline", "Application Guidelines", "Official operational guidelines and eligibility manuals"),
]


def seed_startup_defaults() -> None:
    """Ensure baseline document categories and optional bootstrap admin exist."""
    settings = get_settings()
    try:
        with SessionLocal() as db:
            existing = {
                row[0] for row in db.execute(select(DocumentCategory.slug)).all()
            }
            for slug, display_name, description in DEFAULT_CATEGORIES:
                if slug not in existing:
                    db.add(
                        DocumentCategory(
                            slug=slug,
                            display_name=display_name,
                            description=description,
                        )
                    )

            if settings.seed_default_admin and settings.default_admin_email and settings.default_admin_password:
                admin_email = settings.default_admin_email.strip().lower()
                existing_admin = db.scalar(select(User).where(User.email == admin_email))
                if not existing_admin:
                    db.add(
                        User(
                            email=admin_email,
                            full_name="System Administrator",
                            password_hash=hash_password(settings.default_admin_password),
                            role="admin",
                            preferred_language="en",
                        )
                    )
            db.commit()
    except Exception:
        # Tables may not be migrated yet during CLI/migration bootstrap
        pass


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    settings.resolved_storage_path.mkdir(parents=True, exist_ok=True)
    seed_startup_defaults()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Multilingual Government Scheme & Legal Aid RAG Assistant API",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_rate_limiter(app)
    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
