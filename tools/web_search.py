"""Olostep search and page-extraction adapter for ELARIS."""

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests

from config import OLOSTEP_API_KEY

SEARCH_URL = "https://api.olostep.com/v1/searches"
SCRAPE_URL = "https://api.olostep.com/v1/scrapes"
SEARCH_TIMEOUT = 20
SCRAPE_TIMEOUT = 30
MAX_RESULTS_PER_QUERY = 5
MAX_SCRAPES_PER_QUERY = 2
MAX_PARALLEL_SCRAPES = 2
MAX_EVIDENCE_CHARS = 5000


class WebSearchError(RuntimeError):
    """Raised when web research cannot be completed safely."""


def _headers() -> dict:
    if not OLOSTEP_API_KEY:
        raise WebSearchError("OLOSTEP_API_KEY is not configured.")
    return {
        "Authorization": f"Bearer {OLOSTEP_API_KEY}",
        "Content-Type": "application/json",
    }


def _valid_http_url(value: str) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _request_error(response: requests.Response, action: str) -> WebSearchError:
    status = response.status_code
    if status in (401, 403):
        message = "Olostep rejected the API key. Confirm that this key is active in the Olostep dashboard."
    elif status in (402, 429):
        message = "Olostep credit limit or rate limit reached. Check your Olostep dashboard."
    elif status >= 500:
        message = "Olostep is temporarily unavailable. Please try again shortly."
    else:
        message = f"Olostep {action} failed (HTTP {status})."
    # Provider error text helps diagnose bad request formats without exposing credentials.
    detail = " ".join((response.text or "").split())[:240]
    return WebSearchError(f"{message} Provider response: {detail}" if detail else message)


def _search(query: str) -> list[dict]:
    try:
        response = requests.post(
            SEARCH_URL,
            headers=_headers(),
            json={"query": query, "limit": MAX_RESULTS_PER_QUERY},
            timeout=SEARCH_TIMEOUT,
        )
    except requests.Timeout as exc:
        raise WebSearchError("Olostep search timed out. Please try again.") from exc
    except requests.RequestException as exc:
        raise WebSearchError("Could not connect to Olostep search.") from exc

    if not response.ok:
        raise _request_error(response, "search")

    try:
        payload = response.json()
        links = payload.get("result", {}).get("links", [])
    except (ValueError, AttributeError) as exc:
        raise WebSearchError("Olostep returned an unreadable search response.") from exc

    if not isinstance(links, list):
        raise WebSearchError("Olostep search response did not contain a links list.")

    results = []
    seen_urls = set()
    for link in links:
        if not isinstance(link, dict):
            continue
        url = (link.get("url") or "").strip()
        if not _valid_http_url(url) or url in seen_urls:
            continue
        seen_urls.add(url)
        results.append({
            "source_url": url,
            "application_url": url,
            "title": (link.get("title") or "Unknown").strip(),
            "organization": "Unknown",
            "source_evidence": (link.get("description") or "")[:2000],
            "verification_status": "Search result only; source page not yet inspected",
            "unknowns": ["Eligibility, deadline, and current availability need source verification"],
        })
        if len(results) >= MAX_RESULTS_PER_QUERY:
            break
    return results


def _scrape(url: str) -> tuple[str, str]:
    """Return (page content, extraction status) without failing the whole search."""
    try:
        response = requests.post(
            SCRAPE_URL,
            headers=_headers(),
            json={"url_to_scrape": url, "formats": ["markdown"]},
            timeout=SCRAPE_TIMEOUT,
        )
    except requests.RequestException:
        return "", "Page extraction failed; verify the original source manually"

    if not response.ok:
        if response.status_code in (401, 403, 429):
            raise _request_error(response, "page extraction")
        return "", f"Page extraction unavailable (HTTP {response.status_code}); verify manually"

    try:
        payload = response.json()
        result = payload.get("result", {})
        content = result.get("markdown_content") or result.get("text_content") or ""
        metadata = result.get("page_metadata") or {}
        status_code = metadata.get("status_code")
    except (ValueError, AttributeError):
        return "", "Olostep returned an unreadable page extraction; verify manually"

    content = content.strip() if isinstance(content, str) else ""
    if not content:
        return "", "Page was reached but no readable text was extracted; verify manually"
    if status_code and int(status_code) >= 400:
        return content[:MAX_EVIDENCE_CHARS], f"Source page returned HTTP {status_code}; verify manually"
    return content[:MAX_EVIDENCE_CHARS], "Page content retrieved; claims still require review"


def scrape_opportunity_url(url: str) -> dict:
    """Extract a user-supplied opportunity page for Readiness Studio."""
    if not _valid_http_url(url):
        raise WebSearchError("Enter a complete HTTP(S) opportunity URL.")
    evidence, status = _scrape(url.strip())
    if not evidence:
        raise WebSearchError(status)
    return {
        "title": "Opportunity from supplied URL",
        "organization": "Not identified",
        "source_url": url.strip(),
        "source_evidence": evidence,
        "verification_status": status,
        "unknowns": ["Confirm eligibility, deadline, compensation and listing status on the original page"],
    }


def check_olostep_connection() -> str:
    """Verify the Olostep key with one inexpensive search request."""
    results = _search("ELARIS API connection test: official Python documentation")
    return f"Connected successfully. Olostep returned {len(results)} search results."


def search_opportunities(query: str) -> list[dict]:
    """Search Olostep and inspect the top source pages concurrently."""
    if not isinstance(query, str) or not query.strip():
        return []
    records = _search(query.strip())
    selected = records[:MAX_SCRAPES_PER_QUERY]
    if not selected:
        return records

    # Inspect only the strongest two candidates. Keep search snippets even if
    # page extraction is rate-limited or temporarily unavailable.
    def safe_scrape(url: str) -> tuple[str, str]:
        try:
            return _scrape(url)
        except WebSearchError as exc:
            return "", str(exc)

    with ThreadPoolExecutor(max_workers=min(MAX_PARALLEL_SCRAPES, len(selected))) as pool:
        extracted = list(pool.map(lambda item: safe_scrape(item["source_url"]), selected))

    for record, (evidence, status) in zip(selected, extracted):
        if evidence:
            record["source_evidence"] = evidence
        record["verification_status"] = status
        if not evidence:
            record["unknowns"].append("Full source-page content could not be extracted")

    return records
