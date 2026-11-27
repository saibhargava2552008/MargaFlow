"""FastAPI Main Application Entrypoint.

Serves backend API endpoints and mounts the frontend static directory.
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from backend.app.api.routes import router as api_router
from backend.app.core.config import settings

# 1. Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description=settings.description,
)

# 2. Add CORS middleware (permissive for local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Add No-Cache Middleware for frontend assets to prevent stale browser caching
class NoCacheStaticMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response: Response = await call_next(request)
        path = request.url.path
        if path == "/" or path.endswith((".js", ".css", ".html", ".svg", ".json")):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response

app.add_middleware(NoCacheStaticMiddleware)

# 4. Include API endpoints before static files mounting
app.include_router(api_router)

# 4. Resolve frontend directory path
# Navigate from backend/app/main.py -> root -> frontend
BASE_DIR = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# 5. Mount frontend directory for static serving
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
