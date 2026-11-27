"""API Route Handlers."""
from fastapi import APIRouter
from backend.app.core.config import settings
from backend.app.engine.conversation import engine
from backend.app.models.journey import TurnRequest, TurnResponse

router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():
    """Health check endpoint to verify backend service availability.
    
    Returns basic application metadata and server status.
    """
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.version,
        "hackathon": settings.hackathon,
    }


@router.post("/api/turn", response_model=TurnResponse, tags=["Conversation Engine"])
def conversation_turn(req: TurnRequest):
    """Processes a conversational turn for railway journey planning.
    
    Accepts user input text (spoken or typed in Telugu or English),
    conversation stage, and actions (confirm, retry, back, restart).
    Returns structured journey data and localized prompts for on-screen
    display and speech synthesis.
    """
    return engine.process_turn(req)
