"""
Configuration module for CodeLens.ai backend.
Loads environment variables from .env file and provides typed settings.
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load .env from the backend directory
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    MOCK_AI: bool = False

    # Server
    BACKEND_PORT: int = 8000

    # CORS — allow Chrome extension and local dev origins
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:8000",
    ]

    # Analysis limits
    MAX_CODE_LENGTH: int = 15000  # Max characters of code to accept
    MIN_CODE_LENGTH: int = 5     # Minimum code length to analyze

    class Config:
        env_file = ".env"
        extra = "ignore"


# Singleton settings instance
settings = Settings()
