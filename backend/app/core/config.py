"""Application Core Configuration."""
import os
from pydantic import BaseModel


class AppSettings(BaseModel):
    app_name: str = "MargaFlow"
    version: str = "0.1.0"
    description: str = "Voice-First Railway Journey Assistance Web Application"
    hackathon: str = "Wispr Flow x Scaler India Runs on Voice Hackathon 2026"
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))


settings = AppSettings()
