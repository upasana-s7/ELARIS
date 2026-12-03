"""Application configuration and environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()


def _setting(name: str, default: str = "") -> str:
    """Read a setting from environment/.env first, then Streamlit secrets."""
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        import streamlit as st
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return str(value or default).strip()


GROQ_API_KEY = _setting("GROQ_API_KEY")
OLOSTEP_API_KEY = _setting("OLOSTEP_API_KEY")
GROQ_MODEL = _setting("GROQ_MODEL", "openai/gpt-oss-20b")
DATABASE_PATH = _setting("DATABASE_PATH", "elaris.db")


def missing_api_keys() -> list[str]:
    """Return the names of API keys that have not been configured."""
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not OLOSTEP_API_KEY:
        missing.append("OLOSTEP_API_KEY")
    return missing
