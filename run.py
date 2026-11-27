"""Convenience runner script for local development.

Run with:
    python run.py
"""
import uvicorn
from backend.app.core.config import settings

if __name__ == "__main__":
    print(f"Starting {settings.app_name} on http://{settings.host}:{settings.port} ...")
    uvicorn.run(
        "backend.app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
