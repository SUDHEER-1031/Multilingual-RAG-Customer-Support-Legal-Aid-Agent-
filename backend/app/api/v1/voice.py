from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Request, Response, UploadFile

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.schemas.voice import TranscriptionResponse, TTSRequest
from app.services.voice.speech import BaseSpeechService, OpenAISpeechService

router = APIRouter(prefix="/voice", tags=["voice"])


def get_speech_service() -> BaseSpeechService:
    """Dependency factory for SpeechService (overridable in tests)."""
    return OpenAISpeechService()


@router.post("/transcribe", response_model=TranscriptionResponse)
@limiter.limit(lambda: get_settings().rate_limit_voice)
async def transcribe_speech(
    request: Request,
    speech_service: Annotated[BaseSpeechService, Depends(get_speech_service)],
    audio: UploadFile = File(...),
    language: str = Form("auto"),
) -> TranscriptionResponse:
    """Transcribe Telugu, Hindi, or English speech audio using OpenAI Whisper."""
    audio_bytes = await audio.read()
    text, detected_lang, model_name = speech_service.transcribe(
        audio_bytes=audio_bytes,
        filename=audio.filename or "recording.webm",
        language_hint=language,
    )
    return TranscriptionResponse(
        text=text,
        detected_language=detected_lang,
        model=model_name,
    )


@router.post("/synthesize")
@limiter.limit(lambda: get_settings().rate_limit_voice)
def synthesize_speech(
    request: Request,
    payload: TTSRequest,
    speech_service: Annotated[BaseSpeechService, Depends(get_speech_service)],
) -> Response:
    """Optional text-to-speech playback via OpenAI TTS."""
    audio_bytes = speech_service.synthesize(text=payload.text, language=payload.language)
    return Response(
        content=audio_bytes,
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store"},
    )
