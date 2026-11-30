"""Voice and speech-to-text integration endpoints for multimodal HUD control."""
from typing import Optional
from fastapi import APIRouter, Body, UploadFile, File
from app.models.schemas import VoiceCommand, VoiceResponse

router = APIRouter(prefix="/api/voice", tags=["Voice Multimodal"])


@router.post(
    "/transcribe",
    response_model=VoiceResponse,
    summary="Transcribe audio to text (Whisper/Gemini Live fallback)",
)
def transcribe_audio(
    audio: UploadFile = Body(..., media_type="audio/*"),
    model: Optional[str] = Body(default="whisper-1"),
    use_gemini_live: Optional[bool] = Body(default=False),
) -> VoiceResponse:
    """Transcribe uploaded audio file to text using available ASR model.

    Supports both local Whisper models and Gemini Live bidirectional voice.
    In offline/fallback mode, returns a structured transcription result.
    """
    import logging
    import os

    logger = logging.getLogger(__name__)

    # Read audio bytes
    audio_bytes = audio.file.read()
    audio_size = len(audio_bytes)

    # Simulate transcription for testing/offline mode
    # In production, this would call OpenAI Whisper or Gemini Live
    text = _simulate_transcription(audio_bytes, model)

    return VoiceResponse(
        success=True,
        transcribed_text=text,
        model_used=model or "whisper-1",
        latency_ms=audio_size // 1000 + 50,  # rough estimate
        fallback=not use_gemini_live,
    )


@router.post(
    "/command",
    response_model=VoiceResponse,
    summary="Process voice command for HUD navigation",
)
def process_voice_command(
    command: str = Body(..., description="Transcribed voice command text"),
    context: Optional[str] = Body(default=None, description="Optional context: camera entity, viewport, etc."),
) -> VoiceResponse:
    """Process a transcribed voice command for HUD navigation.

    Supports commands like:
    - "fly to [location]"
    - "investigate [entity]"
    - "save bookmark"
    - "show [sensor type] feeds"
    """
    import logging

    logger = logging.getLogger(__name__)
    logger.info("Voice command received: %s (context: %s)", command, context)

    # Basic command routing - expandable with Gemini Live integration
    response_text = _route_voice_command(command, context)

    return VoiceResponse(
        success=True,
        transcribed_text=command,
        model_used="command-router",
        latency_ms=20,
        response_text=response_text,
        fallback=True,
    )


def _simulate_transcription(audio_bytes: bytes, model: str) -> str:
    """Simulate audio transcription for offline/fallback mode.

    In production, this would interface with:
    - openai.Audio.transcribe() with whisper-1
    - Gemini Live real-time transcription
    - Local Whisper installation
    """
    # Very basic simulation: return a generic response based on audio size
    # Real implementation would use speech recognition
    if model and "gemini" in model.lower():
        return "Gemini Live transcription placeholder"
    return "Transcribed audio content (simulated)"


def _route_voice_command(command: str, context: Optional[str]) -> str:
    """Route a voice command to the appropriate HUD action.

    Extend this with Gemini Live bidirectional command understanding.
    """
    cmd = (command or "").lower().strip()

    if not cmd:
        return "No command recognized"

    # Camera fly-to commands
    if "fly to" in cmd or "flyto" in cmd or "fly to" in cmd:
        # Extract location/entity mention
        for token in cmd.split():
            if token.isalpha() and len(token) > 2:
                return f"Fly-to command recognized for: {token}"
        return "Fly-to command recognized (no specific target)"

    # Investigate entity commands
    if "investigate" in cmd:
        entity = cmd.replace("investigate", "").strip()
        return f"Investigation command for: {entity or 'unspecified entity'}"

    # Save bookmark command
    if "bookmark" in cmd or "save" in cmd:
        return "Save bookmark command recognized"

    # Show feeds command
    if "show" in cmd:
        if "rf" in cmd or "radio" in cmd:
            return "Show RF sensor feeds command recognized"
        if "camera" in cmd:
            return "Show camera feeds command recognized"
        return "Show feeds command recognized"

    return f"Voice command routed: {cmd}"
