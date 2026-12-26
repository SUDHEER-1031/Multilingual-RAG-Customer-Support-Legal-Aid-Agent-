import datetime as dt
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.chat import ask_assistant, get_rag_pipeline
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.core.security import get_optional_current_user
from app.db.models import Document, User
from app.db.session import get_db
from app.schemas.chat import ChatAskRequest, ChatAskResponse
from app.schemas.legal import LegalAidChannel, LegalAskRequest, LegalDocumentSummary, LegalOverviewResponse
from app.services.rag.language import SupportedLanguage, legal_disclaimer
from app.services.rag.pipeline import RAGPipeline

router = APIRouter(prefix="/legal", tags=["legal"])

STANDARD_LEGAL_AID_CHANNELS = [
    LegalAidChannel(
        name="National Legal Services Authority (NALSA)",
        level="National",
        helpline="15100",
        portal="https://nalsa.gov.in",
        description="Statutory body providing free legal aid under the Legal Services Authorities Act, 1987.",
    ),
    LegalAidChannel(
        name="State Legal Services Authorities (SLSA)",
        level="State",
        helpline="15100",
        portal="https://nalsa.gov.in",
        description="State-level High Court and state legal aid authorities handling state eligibility thresholds.",
    ),
    LegalAidChannel(
        name="District Legal Services Authorities (DLSA)",
        level="District",
        helpline="15100",
        portal=None,
        description="Legal Aid Clinics located in District Court complexes for in-person assistance and Lok Adalat filing.",
    ),
]


@router.get("/overview", response_model=LegalOverviewResponse)
def get_legal_overview(
    db: Annotated[Session, Depends(get_db)],
    language: SupportedLanguage = Query(default="en"),
    jurisdiction: str | None = Query(default=None),
) -> LegalOverviewResponse:
    """Return legal-aid corpus overview, available jurisdictions, publication dates, and disclaimer."""
    settings = get_settings()
    cutoff = dt.date.today() - dt.timedelta(days=settings.document_stale_days)

    stmt = (
        select(Document)
        .where(Document.category.in_(["legal_aid", "notification"]))
        .order_by(Document.created_at.desc())
    )
    if jurisdiction:
        stmt = stmt.where(Document.jurisdiction == jurisdiction)

    docs = db.scalars(stmt).all()
    all_jurisdictions = sorted(
        {
            d.jurisdiction
            for d in db.scalars(
                select(Document).where(Document.category.in_(["legal_aid", "notification"]))
            ).all()
            if d.jurisdiction
        }
    )

    summaries = [
        LegalDocumentSummary(
            id=d.id,
            title=d.title,
            category=d.category,
            jurisdiction=d.jurisdiction,
            language=d.language,
            publication_date=d.publication_date,
            official_url=d.official_url,
            is_outdated=bool(d.publication_date and d.publication_date < cutoff),
            status=d.status,
        )
        for d in docs
    ]

    return LegalOverviewResponse(
        disclaimer=legal_disclaimer(language),
        jurisdictions=all_jurisdictions,
        documents=summaries,
        legal_aid_channels=STANDARD_LEGAL_AID_CHANNELS,
    )


@router.post("/ask", response_model=ChatAskResponse)
@limiter.limit(lambda: get_settings().rate_limit_chat)
def ask_legal_assistant(
    request: Request,
    payload: LegalAskRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
    rag_pipeline: Annotated[RAGPipeline, Depends(get_rag_pipeline)],
) -> ChatAskResponse:
    """Answer general legal information questions strictly from uploaded legal documents."""
    chat_payload = ChatAskRequest(
        question=payload.question,
        conversation_id=payload.conversation_id,
        preferred_language=payload.preferred_language,
        module="legal",
        category="legal_aid" if payload.document_id is None else None,
        jurisdiction=payload.jurisdiction,
        document_id=payload.document_id,
    )
    return ask_assistant(
        request=request,
        payload=chat_payload,
        db=db,
        current_user=current_user,
        rag_pipeline=rag_pipeline,
    )
