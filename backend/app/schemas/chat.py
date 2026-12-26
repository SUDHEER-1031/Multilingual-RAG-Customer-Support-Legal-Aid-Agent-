import datetime as dt
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    conversation_id: uuid.UUID | None = None
    preferred_language: Literal["auto", "en", "hi", "te"] = "auto"
    module: Literal["chat", "scheme", "legal"] = "chat"
    category: str | None = Field(default=None, max_length=64)
    jurisdiction: str | None = Field(default=None, max_length=120)
    document_id: uuid.UUID | None = None


class CitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID | None = None
    document_id: uuid.UUID | None = None
    document_name: str
    page_number: int
    section_title: str | None = None
    excerpt: str
    relevance_score: float
    publication_date: str | None = None
    jurisdiction: str | None = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: str
    content: str
    official_facts: str | None = None
    ai_explanation: str | None = None
    detected_language: str
    is_grounded: bool
    is_outdated_warning: bool
    disclaimer: str | None = None
    citations: list[CitationResponse] = []
    created_at: dt.datetime


class ChatAskResponse(BaseModel):
    conversation_id: uuid.UUID | None = None
    detected_language: str
    response_language: str
    answer: str
    official_facts: str | None = None
    ai_explanation: str | None = None
    is_grounded: bool
    is_outdated_warning: bool
    outdated_notice: str | None = None
    disclaimer: str | None = None
    citations: list[CitationResponse] = []
    retrieved_count: int = 0


class ConversationSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    module: str
    language: str
    created_at: dt.datetime
    updated_at: dt.datetime
    message_count: int = 0


class ConversationDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    module: str
    language: str
    created_at: dt.datetime
    updated_at: dt.datetime
    messages: list[MessageResponse] = []
