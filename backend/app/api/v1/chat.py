import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.rate_limit import limiter
from app.core.security import get_optional_current_user
from app.db.models import Conversation, Message, MessageCitation, User
from app.db.session import get_db
from app.schemas.chat import ChatAskRequest, ChatAskResponse, CitationResponse
from app.services.rag.pipeline import RAGPipeline

router = APIRouter(prefix="/chat", tags=["chat"])


def get_rag_pipeline() -> RAGPipeline:
    """Dependency factory for RAGPipeline (overridable in tests)."""
    return RAGPipeline()


@router.post("/ask", response_model=ChatAskResponse)
@limiter.limit(lambda: get_settings().rate_limit_chat)
def ask_assistant(
    request: Request,
    payload: ChatAskRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
    rag_pipeline: Annotated[RAGPipeline, Depends(get_rag_pipeline)],
) -> ChatAskResponse:
    """
    Answer a user question in Telugu, Hindi, or English grounded in official Qdrant-indexed PDFs.
    Authenticated users have their conversation history and verified citations persisted in the database.
    """
    settings = get_settings()
    conversation: Conversation | None = None
    history_pairs: list[tuple[str, str]] = []

    if current_user is not None:
        if payload.conversation_id is not None:
            conversation = db.scalar(
                select(Conversation)
                .where(
                    Conversation.id == payload.conversation_id,
                    Conversation.user_id == current_user.id,
                )
                .options(selectinload(Conversation.messages))
            )
            if conversation is None:
                raise AppError(
                    "Conversation not found.",
                    status_code=status.HTTP_404_NOT_FOUND,
                    error_code="conversation_not_found",
                )
            recent = conversation.messages[-(settings.max_context_turns * 2) :]
            history_pairs = [(m.role, m.content) for m in recent]
        else:
            short_title = payload.question.strip()[:80]
            conversation = Conversation(
                user_id=current_user.id,
                title=short_title,
                module=payload.module,
                language=payload.preferred_language if payload.preferred_language != "auto" else "en",
            )
            db.add(conversation)
            db.flush()

    result = rag_pipeline.answer_question(
        question=payload.question,
        preferred_language=payload.preferred_language,
        module=payload.module,
        history=history_pairs,
        category=payload.category,
        jurisdiction=payload.jurisdiction,
        document_id=str(payload.document_id) if payload.document_id else None,
    )

    citation_models: list[CitationResponse] = []
    for cit in result.citations:
        doc_uuid: uuid.UUID | None = None
        try:
            doc_uuid = uuid.UUID(cit.document_id)
        except ValueError:
            doc_uuid = None

        citation_models.append(
            CitationResponse(
                document_id=doc_uuid,
                document_name=cit.document_name,
                page_number=cit.page_number,
                section_title=cit.section_title,
                excerpt=cit.excerpt,
                relevance_score=cit.relevance_score,
                publication_date=cit.publication_date,
                jurisdiction=cit.jurisdiction,
            )
        )

    if current_user is not None and conversation is not None:
        conversation.language = result.response_language
        user_msg = Message(
            conversation_id=conversation.id,
            role="user",
            content=payload.question.strip(),
            detected_language=result.detected_language,
            is_grounded=True,
            is_outdated_warning=False,
        )
        assistant_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=result.answer,
            official_facts=result.official_facts,
            ai_explanation=result.ai_explanation,
            detected_language=result.response_language,
            is_grounded=result.is_grounded,
            is_outdated_warning=result.is_outdated_warning,
            disclaimer=result.disclaimer,
        )
        db.add(user_msg)
        db.add(assistant_msg)
        db.flush()

        for cit_out in citation_models:
            db.add(
                MessageCitation(
                    message_id=assistant_msg.id,
                    document_id=cit_out.document_id,
                    document_name=cit_out.document_name,
                    page_number=cit_out.page_number,
                    section_title=cit_out.section_title,
                    excerpt=cit_out.excerpt,
                    relevance_score=cit_out.relevance_score,
                    publication_date=cit_out.publication_date,
                    jurisdiction=cit_out.jurisdiction,
                )
            )
        db.commit()

    return ChatAskResponse(
        conversation_id=conversation.id if conversation else None,
        detected_language=result.detected_language,
        response_language=result.response_language,
        answer=result.answer,
        official_facts=result.official_facts,
        ai_explanation=result.ai_explanation,
        is_grounded=result.is_grounded,
        is_outdated_warning=result.is_outdated_warning,
        outdated_notice=result.outdated_notice,
        disclaimer=result.disclaimer,
        citations=citation_models,
        retrieved_count=result.retrieved_count,
    )
