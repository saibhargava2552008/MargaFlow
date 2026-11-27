"""Automated tests for Voice Interaction assets and UI elements."""
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_voice_js_served():
    """Verify voice.js static asset is served with correct Web Speech logic."""
    response = client.get("/js/voice.js")
    assert response.status_code == 200
    assert "class VoiceService" in response.text
    assert "te-IN" in response.text
    assert "en-IN" in response.text
    assert "SpeechRecognition" in response.text
    assert "speechSynthesis" in response.text
    assert "startListening" in response.text
    assert "stopListening" in response.text


def test_voice_ui_elements_in_html():
    """Verify landing page contains accessible voice UI landmarks."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.text

    # Big Accessible Microphone Button
    assert 'id="btn-mic-main"' in html
    assert 'aria-label="Start voice listening"' in html

    # Voice Controls
    assert 'id="btn-voice-start"' in html
    assert 'id="btn-voice-stop"' in html
    assert 'id="btn-voice-retry"' in html
    assert 'id="btn-voice-test-speak"' in html

    # Live Transcript Displays
    assert 'id="transcript-final"' in html
    assert 'id="transcript-interim"' in html
    assert 'id="transcript-count"' in html

    # Typing Fallback
    assert 'id="input-text-fallback"' in html
    assert 'id="btn-submit-fallback"' in html

    # Scripts loaded in order
    assert '<script src="/js/voice.js"></script>' in html
    assert '<script src="/js/app.js"></script>' in html
