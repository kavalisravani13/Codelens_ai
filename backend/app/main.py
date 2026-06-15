"""
CodeLens.ai — FastAPI Application
Main entry point for the backend API server.
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import analyze

# ── Logging Setup ─────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── FastAPI App ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="CodeLens.ai API",
    description=(
        "Analyze code complexity from coding platforms. "
        "Returns time/space complexity, explanations, optimization suggestions, "
        "and graph-ready visualization data."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS Middleware ───────────────────────────────────────────────────────────
# Allow Chrome extension and local dev origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for extension compatibility
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(analyze.router, prefix="/api", tags=["Analysis"])

# ── Health Check ──────────────────────────────────────────────────────────────


@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint to verify the API is running."""
    return {
        "status": "healthy",
        "service": "CodeLens.ai API",
        "version": "1.0.0",
        "openai_configured": bool(settings.OPENAI_API_KEY),
    }


@app.get("/", tags=["System"])
async def root():
    """Root endpoint with API information."""
    return {
        "service": "CodeLens.ai API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "analyze": "POST /api/analyze",
    }


# ── Startup Event ─────────────────────────────────────────────────────────────


@app.on_event("startup")
async def startup_event():
    logger.info("=" * 60)
    logger.info("  CodeLens.ai API Server Starting")
    logger.info(f"  OpenAI Model: {settings.OPENAI_MODEL}")
    logger.info(f"  OpenAI Key Configured: {bool(settings.OPENAI_API_KEY)}")
    logger.info("=" * 60)

    if not settings.OPENAI_API_KEY:
        logger.warning(
            "⚠️  OPENAI_API_KEY is not set! "
            "The /api/analyze endpoint will not work. "
            "Set it in backend/.env"
        )
