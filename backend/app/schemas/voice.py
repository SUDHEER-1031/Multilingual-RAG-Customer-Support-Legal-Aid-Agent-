from typing import Literal

from pydantic import BaseModel, Field


class TranscriptionResponse(BaseModel):
    text: str
    detected_language: str
    model: str


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1500)
    language: Literal["en", "hi", "te"] = "en"
