import datetime as dt
import uuid
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class EligibilityCriterionSchema(BaseModel):
    key: str
    question: str
    question_hi: str | None = None
    question_te: str | None = None
    field_type: Literal["boolean", "number", "select", "text"] = "boolean"
    options: list[str] = Field(default_factory=list)
    expected_rule: str
    required_value: Any = None
    min_value: float | None = None
    max_value: float | None = None
    source_page: int | None = None


class SchemeCreateRequest(BaseModel):
    document_id: uuid.UUID
    name: str = Field(min_length=2, max_length=255)
    category: str = Field(default="welfare", max_length=100)
    jurisdiction: str = Field(default="Central", max_length=120)
    summary: str = Field(min_length=10)
    benefits: str = ""
    eligibility_criteria: list[EligibilityCriterionSchema] = Field(default_factory=list)
    required_documents: list[str] = Field(default_factory=list)
    application_steps: list[str] = Field(default_factory=list)
    official_url: str | None = None
    source_pages: list[int] = Field(default_factory=list)


class SchemeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    document_title: str | None = None
    name: str
    slug: str
    category: str
    jurisdiction: str
    summary: str
    benefits: str
    eligibility_criteria: list[dict[str, Any]]
    required_documents: list[str]
    application_steps: list[str]
    official_url: str | None = None
    source_pages: list[int]
    updated_at: dt.datetime


class EligibilityCheckRequest(BaseModel):
    answers: dict[str, Any]
    language: Literal["en", "hi", "te"] = "en"


class CriterionMatchResult(BaseModel):
    key: str
    label: str
    status: Literal["matched", "unmatched", "uncertain"]
    note: str


class EligibilityCheckResponse(BaseModel):
    scheme_id: uuid.UUID
    scheme_name: str
    preliminary_match: bool
    matched_criteria: list[CriterionMatchResult]
    notice: str
    source_pages: list[int]
    document_id: uuid.UUID
