import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import AppError
from app.core.security import get_current_user
from app.db.models import Conversation, Message, User
from app.db.session import get_db
from app.schemas.chat import (
    ConversationDetailResponse,
    ConversationSummaryResponse,
    MessageResponse,
)

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/conversations", response_model=list[ConversationSummaryResponse])
def list_conversations(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    module: str | None = None,
) -> list[ConversationSummaryResponse]:
    """List the authenticated user's conversations sorted by most recently updated."""
    stmt = (
        select(Conversation)
        .where(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
    )
    if module:
        stmt = stmt.where(Conversation.module == module)

    conversations = db.scalars(stmt).all()
    if not conversations:
        return []

    counts_rows = db.execute(
        select(Message.conversation_id, func.count(Message.id))
        .where(Message.conversation_id.in_([c.id for c in conversations]))
        .group_by(Message.conversation_id)
    ).all()
    counts_map = {conv_id: count for conv_id, count in counts_rows}

    return [
        ConversationSummaryResponse(
            id=c.id,
            title=c.title,
            module=c.module,
            language=c.language,
            created_at=c.created_at,
            updated_at=c.updated_at,
            message_count=int(counts_map.get(c.id, 0)),
        )
        for c in conversations
    ]


@router.get("/conversations/{conv_id}", response_model=ConversationDetailResponse)
def get_conversation_detail(
    conv_id: uuid.UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ConversationDetailResponse:
    """Return full message thread and verified citations for an owned conversation."""
    conv = db.scalar(
        select(Conversation)
        .where(Conversation.id == conv_id, Conversation.user_id == current_user.id)
        .options(selectinload(Conversation.messages).selectinload(Message.citations))
    )
    if conv is None:
        raise AppError(
            "Conversation not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="conversation_not_found",
        )
    return ConversationDetailResponse(
        id=conv.id,
        title=conv.title,
        module=conv.module,
        language=conv.language,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        messages=[MessageResponse.model_validate(m) for m in conv.messages],
    )


@router.delete("/conversations/{conv_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conv_id: uuid.UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete an owned conversation and its messages."""
    conv = db.scalar(
        select(Conversation).where(
            Conversation.id == conv_id, Conversation.user_id == current_user.id
        )
    )
    if conv is None:
        raise AppError(
            "Conversation not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="conversation_not_found",
        )
    db.delete(conv)
    db.commit()
