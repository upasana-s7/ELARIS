"""Application configuration and environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
OLOSTEP_API_KEY = os.getenv("OLOSTEP_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "elaris.db")


def missing_api_keys() -> list[str]:
    """Return the names of API keys that have not been configured."""
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not OLOSTEP_API_KEY:
        missing.append("OLOSTEP_API_KEY")
    return missing
