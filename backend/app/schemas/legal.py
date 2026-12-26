import datetime as dt
import uuid
from typing import Literal

from pydantic import BaseModel, Field


class LegalDocumentSummary(BaseModel):
    id: uuid.UUID
    title: str
    category: str
    jurisdiction: str
    language: str
    publication_date: dt.date | None = None
    official_url: str | None = None
    is_outdated: bool = False
    status: str


class LegalAidChannel(BaseModel):
    name: str
    level: str
    helpline: str | None = None
    portal: str | None = None
    description: str


class LegalOverviewResponse(BaseModel):
    disclaimer: str
    jurisdictions: list[str]
    documents: list[LegalDocumentSummary]
    legal_aid_channels: list[LegalAidChannel]


class LegalAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    conversation_id: uuid.UUID | None = None
    preferred_language: Literal["auto", "en", "hi", "te"] = "auto"
    jurisdiction: str | None = Field(default=None, max_length=120)
    document_id: uuid.UUID | None = None
