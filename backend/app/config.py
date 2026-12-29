"""Environment-based configuration for the BriefReady backend.

All secrets (such as GEMINI_API_KEY) are read exclusively from environment
variables on the server and are never returned to the frontend.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)


def _parse_origins(raw: str) -> list[str]:
    origins = [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]
    return origins or ["http://localhost:5173", "http://127.0.0.1:5173"]


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
        return value if value > 0 else default
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    gemini_api_key: str = field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY", "").strip()
    )
    gemini_model: str = field(
        default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        or "gemini-3.5-flash-lite"
    )
    gemini_fallback_models: list[str] = field(
        default_factory=lambda: [
            m.strip()
            for m in os.getenv(
                "GEMINI_FALLBACK_MODELS",
                "gemini-3.1-flash-lite,gemini-3.8-flash",
            ).split(",")
            if m.strip()
        ]
    )
    allowed_origins: list[str] = field(
        default_factory=lambda: _parse_origins(
            os.getenv(
                "ALLOWED_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173",
            )
        )
    )
    min_brief_length: int = field(
        default_factory=lambda: _env_int("MIN_BRIEF_LENGTH", 15)
    )
    max_brief_length: int = field(
        default_factory=lambda: _env_int("MAX_BRIEF_LENGTH", 15000)
    )
    gemini_timeout_seconds: int = field(
        default_factory=lambda: _env_int("GEMINI_TIMEOUT_SECONDS", 45)
    )

    @property
    def is_gemini_configured(self) -> bool:
        return bool(
            self.gemini_api_key
            and self.gemini_api_key != "your_gemini_api_key_here"
        )


def get_settings() -> Settings:
    """Return fresh settings reading current environment variables."""
    return Settings()
