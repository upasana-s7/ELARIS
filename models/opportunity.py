"""Canonical opportunity schema and safe normalization helpers."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse


UNKNOWN = "Unknown"


def is_valid_source_url(value: Any) -> bool:
    """Accept only absolute HTTP(S) URLs with a hostname."""
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _text(value: Any, default: str = UNKNOWN) -> str:
    if value is None:
        return default
    cleaned = str(value).strip()
    return cleaned if cleaned else default


def _string_list(value: Any) -> list[str]:
    if isinstance(value, str):
        value = [part.strip() for part in value.split(",")]
    if not isinstance(value, (list, tuple, set)):
        return []
    return list(dict.fromkeys(str(item).strip() for item in value if str(item).strip()))


def normalize_opportunity(raw: dict[str, Any]) -> dict[str, Any]:
    """Return a predictable record while preserving the supplied source URL."""
    if not isinstance(raw, dict):
        raise TypeError("An opportunity must be a dictionary.")

    source_url = raw.get("source_url") or raw.get("url")
    if not is_valid_source_url(source_url):
        raise ValueError("A valid HTTP(S) source_url is required.")

    score = raw.get("fit_score")
    try:
        score = max(0, min(100, int(float(score)))) if score is not None else None
    except (TypeError, ValueError):
        score = None

    unknowns = raw.get("unknowns", [])
    if isinstance(unknowns, str):
        unknowns = [unknowns]
    if not isinstance(unknowns, list):
        unknowns = []

    return {
        "title": _text(raw.get("title") or raw.get("role"), "Untitled opportunity"),
        "organization": _text(raw.get("organization") or raw.get("company")),
        "opportunity_type": _text(raw.get("opportunity_type") or raw.get("type")),
        "location": _text(raw.get("location")),
        "work_mode": _text(raw.get("work_mode") or raw.get("remote_status")),
        "eligibility": _text(raw.get("eligibility")),
        "skills": _string_list(raw.get("skills") or raw.get("required_skills")),
        "compensation": _text(raw.get("compensation") or raw.get("stipend")),
        "duration": _text(raw.get("duration")),
        "responsibilities": _text(raw.get("responsibilities")),
        "benefits": _string_list(raw.get("benefits")),
        "application_url": _text(raw.get("application_url") or source_url.strip()),
        "deadline": _text(raw.get("deadline")),
        "source_url": source_url.strip(),
        "source_evidence": _text(raw.get("source_evidence") or raw.get("evidence"), ""),
        "verification_status": _text(raw.get("verification_status"), "Unverified"),
        "fit_score": score,
        "fit_reason": _text(raw.get("fit_reason"), ""),
        "unknowns": [str(item).strip() for item in unknowns if str(item).strip()],
    }
