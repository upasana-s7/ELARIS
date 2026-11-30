"""Shared Gemini client helpers for reliable JSON responses."""

import json
import re

from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL


class GeminiAPIError(RuntimeError):
    """A safe, user-facing Gemini API error."""


def generate_json(prompt: str, purpose: str):
    """Call Gemini with JSON output enabled and parse its response."""
    if not GEMINI_API_KEY:
        raise GeminiAPIError("GEMINI_API_KEY is missing. Add it to your local .env file.")

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2,
            ),
        )
    except Exception as exc:
        message = str(exc)
        lower = message.lower()
        if "api key" in lower or "unauthorized" in lower or "permission_denied" in lower:
            detail = "Gemini rejected the API key or its permissions. Check the key in .env and confirm the Gemini API is enabled for its Google project."
        elif "not found" in lower or "404" in lower:
            detail = f"Gemini model '{GEMINI_MODEL}' was not found or is unavailable to this API project. Check GEMINI_MODEL in .env or use the current supported model."
        elif "quota" in lower or "resource_exhausted" in lower or "429" in lower:
            detail = "Gemini quota or rate limit reached. Check your Google AI Studio usage and limits."
        elif "timeout" in lower or "deadline" in lower:
            detail = "Gemini request timed out. Please try again."
        else:
            detail = f"Gemini {purpose} request failed ({type(exc).__name__}). Check your API key, model access, and network connection."
        raise GeminiAPIError(detail) from exc

    raw = (response.text or "").strip()
    if not raw:
        raise GeminiAPIError(f"Gemini returned an empty response while {purpose}. Please retry.")
    raw = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw, flags=re.IGNORECASE)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise GeminiAPIError(f"Gemini returned invalid JSON while {purpose}. Please retry.") from exc


def check_gemini_connection() -> str:
    """Make a tiny live request to verify the configured Gemini key and model."""
    result = generate_json(
        'Return exactly this JSON object: {"status":"ELARIS_OK"}',
        "connection test",
    )
    if not isinstance(result, dict) or result.get("status") != "ELARIS_OK":
        raise GeminiAPIError("Gemini responded, but the connection test response was unexpected.")
    return f"Connected successfully using {GEMINI_MODEL}."
