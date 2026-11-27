"""Automated tests for FastAPI endpoints and static file serving."""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Verify GET /health returns 200 and expected JSON payload."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "ok"
    assert data.get("app") == "MargaFlow"
    assert data.get("version") == "0.1.0"
    assert "hackathon" in data


def test_root_serves_landing_page():
    """Verify GET / serves the HTML landing page with MargaFlow branding."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert "MargaFlow" in response.text
    assert "మార్గఫ్లో" in response.text
    assert "Wispr Flow" in response.text


def test_static_css_asset():
    """Verify static CSS file is served correctly."""
    response = client.get("/css/styles.css")
    assert response.status_code == 200
    assert "MargaFlow Design System" in response.text


def test_static_js_asset():
    """Verify static JavaScript file is served correctly."""
    response = client.get("/js/app.js")
    assert response.status_code == 200
    assert "checkBackendHealth" in response.text


def test_static_logo_asset():
    """Verify static SVG logo is served correctly."""
    response = client.get("/assets/logo.svg")
    assert response.status_code == 200
    assert "<svg" in response.text
