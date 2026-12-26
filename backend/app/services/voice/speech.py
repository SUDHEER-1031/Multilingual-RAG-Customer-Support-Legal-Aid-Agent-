from abc import ABC, abstractmethod
import io

from fastapi import status
from openai import OpenAI

from app.core.config import get_settings
from app.core.exceptions import AppError, ServiceNotConfiguredError
from app.services.rag.language import detect_language

ALLOWED_AUDIO_EXTENSIONS = {"webm", "ogg", "wav", "mp3", "m4a", "mp4", "mpeg", "mpga"}
MAX_AUDIO_BYTES = 15 * 1024 * 1024  # 15 MB


class BaseSpeechService(ABC):
    """Abstract Speech-to-Text and Text-to-Speech interface."""

    @abstractmethod
    def transcribe(
        self,
        audio_bytes: bytes,
        filename: str,
        language_hint: str | None = None,
    ) -> tuple[str, str, str]:
        """Return (transcribed_text, detected_language, model_name)."""

    @abstractmethod
    def synthesize(self, text: str, language: str = "en") -> bytes:
        """Synthesize speech audio bytes (MP3)."""


class OpenAISpeechService(BaseSpeechService):
    """OpenAI Whisper STT and TTS implementation."""

    def __init__(self, api_key: str | None = None) -> None:
        settings = get_settings()
        resolved_key = (api_key if api_key is not None else settings.openai_api_key).strip()
        if not resolved_key or resolved_key.startswith("your-"):
            raise ServiceNotConfiguredError("OpenAI Whisper & TTS", "OPENAI_API_KEY")
        self._client = OpenAI(api_key=resolved_key)
        self._whisper_model = settings.openai_whisper_model
        self._tts_model = settings.openai_tts_model
        self._tts_voice = settings.openai_tts_voice

    def transcribe(
        self,
        audio_bytes: bytes,
        filename: str,
        language_hint: str | None = None,
    ) -> tuple[str, str, str]:
        if not audio_bytes:
            raise AppError(
                "Recorded audio file is empty.",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="empty_audio",
            )
        if len(audio_bytes) > MAX_AUDIO_BYTES:
            raise AppError(
                "Audio recording exceeds 15 MB limit.",
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                error_code="audio_too_large",
            )

        ext = (filename.rsplit(".", 1)[-1].lower() if "." in filename else "webm")
        if ext not in ALLOWED_AUDIO_EXTENSIONS:
            raise AppError(
                f"Unsupported audio format '.{ext}'.",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="unsupported_audio_format",
            )

        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = filename or "recording.webm"

        kwargs: dict = {"model": self._whisper_model, "file": audio_file}
        if language_hint in ("en", "hi", "te"):
            kwargs["language"] = language_hint

        try:
            transcript = self._client.audio.transcriptions.create(**kwargs)
        except Exception as exc:
            raise AppError(
                f"Speech transcription failed: {exc}",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="whisper_api_error",
            ) from exc

        text = (getattr(transcript, "text", None) or "").strip()
        detected = detect_language(text) if text else (language_hint if language_hint in ("en", "hi", "te") else "en")
        return text, detected, self._whisper_model

    def synthesize(self, text: str, language: str = "en") -> bytes:
        try:
            response = self._client.audio.speech.create(
                model=self._tts_model,
                voice=self._tts_voice,
                input=text,
            )
            return response.read()
        except Exception as exc:
            raise AppError(
                f"Speech synthesis failed: {exc}",
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="tts_api_error",
            ) from exc
