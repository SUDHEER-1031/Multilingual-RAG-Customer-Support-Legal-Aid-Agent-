import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict, Field


class DocumentCategoryCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9_]+$")
    display_name: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=500)


class DocumentCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    display_name: str
    description: str
    created_at: dt.datetime


class DocumentVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    version_number: int
    file_name: str
    file_size_bytes: int
    page_count: int
    chunk_count: int
    status: str
    error_message: str | None = None
    is_active: bool
    created_at: dt.datetime


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    category: str
    jurisdiction: str
    language: str
    publication_date: dt.date | None = None
    official_url: str | None = None
    current_version: int
    status: str
    error_message: str | None = None
    created_at: dt.datetime
    updated_at: dt.datetime
    versions: list[DocumentVersionResponse] = []


class DocumentPagePreview(BaseModel):
    page_number: int
    text: str


class DocumentDetailResponse(DocumentResponse):
    page_count: int = 0
    pages: list[DocumentPagePreview] = []


class AdminDashboardStats(BaseModel):
    total_documents: int
    indexed_documents: int
    failed_documents: int
    processing_documents: int
    total_chunks: int
    total_users: int
    total_conversations: int
    total_schemes: int
