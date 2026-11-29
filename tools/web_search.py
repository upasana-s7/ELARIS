"""Olostep web research adapter.

The provider request/response mapping will be implemented against the
current Olostep API documentation before live searches are enabled.
"""

from config import OLOSTEP_API_KEY


class WebSearchError(RuntimeError):
    """Raised when web research cannot be completed safely."""


def search_opportunities(query: str) -> list[dict]:
    """Search the web for opportunities and return normalized source records."""
    if not OLOSTEP_API_KEY:
        raise WebSearchError("OLOSTEP_API_KEY is not configured.")

    # Intentionally fail closed until the API adapter is configured.
    # Do not substitute invented opportunities or fabricated source URLs.
    raise WebSearchError(
        "The Olostep adapter is not configured yet. "
        "Live research will be enabled after API response handling is added."
    )
