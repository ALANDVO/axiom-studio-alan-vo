"""Tests for the Voice Multimodal HUD routes."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_transcribe_audio_endpoint_exists():
    """Verify the /api/voice/transcribe endpoint is registered."""
    routes = [route.path for route in app.routes if hasattr(route, 'path')]
    voice_routes = [r for r in routes if '/voice' in r]
    assert any('/transcribe' in r for r in voice_routes), "Transcribe endpoint not found"


def test_process_voice_command_endpoint_exists():
    """Verify the /api/voice/command endpoint is registered."""
    routes = [route.path for route in app.routes if hasattr(route, 'path')]
    voice_routes = [r for r in routes if '/voice' in r]
    assert any('/command' in r for r in voice_routes), "Command endpoint not found"


def test_process_voice_command_basic():
    """Test voice command processing with basic commands."""
    # Test fly-to command
    response = client.post(
        "/api/voice/command",
        json={"command": "fly to london", "context": "camera"},
    )
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    data = response.json()
    assert data["success"] == True
    assert "response_text" in data

    # Test investigate command
    response = client.post(
        "/api/voice/command",
        json={"command": "investigate satellite", "context": "entity"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True

    # Test save bookmark command
    response = client.post(
        "/api/voice/command",
        json={"command": "save bookmark", "context": None},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True


def test_process_voice_command_empty():
    """Test that empty commands are handled gracefully."""
    response = client.post(
        "/api/voice/command",
        json={"command": "", "context": None},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True  # Should not fail, just return gracefully


def test_voice_schemas_valid():
    """Test that VoiceCommand and VoiceResponse schemas validate correctly."""
    from app.models.schemas import VoiceCommand, VoiceResponse

    # Valid VoiceCommand
    cmd = VoiceCommand(text="fly to iss", confidence=0.95, source="whisper")
    assert cmd.text == "fly to iss"
    assert cmd.confidence == 0.95
    assert cmd.source == "whisper"

    # VoiceCommand with defaults
    cmd2 = VoiceCommand(text="test command")
    assert cmd2.text == "test command"
    assert cmd2.confidence == 1.0
    assert cmd2.source is None

    # Valid VoiceResponse
    resp = VoiceResponse(
        success=True,
        transcribed_text="fly to iss",
        model_used="whisper-1",
        latency_ms=150.0,
        response_text="Fly-to command routed",
        fallback=False,
    )
    assert resp.success == True
    assert resp.transcribed_text == "fly to iss"
    assert resp.model_used == "whisper-1"
    assert resp.latency_ms == 150.0
    assert resp.response_text == "Fly-to command routed"
    assert resp.fallback == False

    # VoiceResponse with minimal fields
    resp2 = VoiceResponse(success=True, transcribed_text="test")
    assert resp2.success == True
    assert resp2.transcribed_text == "test"


def test_voice_response_error_case():
    """Test VoiceResponse with error case."""
    from app.models.schemas import VoiceResponse

    resp = VoiceResponse(
        success=False,
        transcribed_text="",
        model_used="",
        latency_ms=0.0,
        error="Audio processing failed",
    )
    assert resp.success == False
    assert resp.error == "Audio processing failed"
