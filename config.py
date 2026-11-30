"""Application configuration and environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
OLOSTEP_API_KEY = os.getenv("OLOSTEP_API_KEY", "").strip()
# Gemini 2.5 Flash is unavailable to some newly created API projects.
# Use the current Gemini 3.8 Flash model by default; allow an override via .env.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "elaris.db")


def missing_api_keys() -> list[str]:
    """Return the names of API keys that have not been configured."""
    missing = []
    if not GEMINI_API_KEY:
        missing.append("GEMINI_API_KEY")
    if not OLOSTEP_API_KEY:
        missing.append("OLOSTEP_API_KEY")
    return missing
