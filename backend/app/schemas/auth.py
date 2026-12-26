import datetime as dt
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


SupportedLang = Literal["en", "hi", "te"]
ThemeMode = Literal["light", "dark", "system"]


class UserRegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    preferred_language: SupportedLang = "en"


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class UserPreferencesUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    preferred_language: SupportedLang | None = None
    preferred_theme: ThemeMode | None = None
    tts_enabled: bool | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str
    role: str
    preferred_language: str
    preferred_theme: str
    tts_enabled: bool
    is_active: bool
    created_at: dt.datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
