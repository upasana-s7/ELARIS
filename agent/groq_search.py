"""Live opportunity discovery using Groq's built-in browser search.

This removes ELARIS's dependency on third-party page extraction approval.
Only source URLs explicitly returned by the browser-search model are accepted.
"""
import json
import re
from urllib.parse import urlparse

from models.opportunity import normalize_opportunity
from agent.groq_client import _get_client
from config import GROQ_MODEL


MAX_RESULTS = 4


class GroqSearchError(RuntimeError):
    """Raised when live opportunity discovery cannot return usable listings."""


def _valid_url(value):
    if not isinstance(value, str):
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"https", "http"} and bool(parsed.netloc)


def _parse_payload(content):
    text = (content or "").strip()
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text, flags=re.I)
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise GroqSearchError("Groq Browser Search returned no structured opportunity data.")
        try:
            payload = json.loads(text[start:end + 1])
        except json.JSONDecodeError as exc:
            raise GroqSearchError("Groq Browser Search returned an unreadable response. Please retry.") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("opportunities"), list):
        raise GroqSearchError("Groq Browser Search did not return an opportunities list.")
    return payload


def search_opportunities(query):
    """Search the live web once and return a deduplicated, source-linked shortlist."""
    if not isinstance(query, str) or not query.strip():
        return []

    prompt = f"""
You are the live opportunity researcher for ELARIS, a student internship discovery portal.
Use browser search to find CURRENT, REAL opportunity listings matching the request below.
Search the live web now. Prioritise official employer, university, research-lab and programme pages.
Job boards are acceptable only when the result is an individual opportunity listing, not a generic search page.

USER REQUEST AND FILTERS:
{query.strip()[:1200]}

Return ONLY one valid JSON object with this shape:
{{
  "opportunities": [
    {{
      "title": "exact role or programme title",
      "organization": "organisation name",
      "opportunity_type": "Internship, Entry-level job, Student programme, Research programme, Fellowship or Graduate trainee",
      "location": "published location or Unknown",
      "work_mode": "Remote, Hybrid, On-site or Unknown",
      "eligibility": "only explicitly stated eligibility, otherwise Unknown",
      "skills": ["only explicitly stated required skills"],
      "compensation": "published stipend/salary or Unknown",
      "duration": "published duration or Unknown",
      "responsibilities": "brief source-supported summary or Unknown",
      "benefits": ["only explicitly stated benefits"],
      "deadline": "published deadline or Unknown",
      "source_url": "exact absolute HTTP(S) URL of this individual listing",
      "application_url": "explicit application URL if published, otherwise same as source_url",
      "source_evidence": "one short sentence of source-supported facts",
      "fit_score": null,
      "fit_reason": "one short explanation of why it matches the user's stated filters",
      "verification_status": "Browser search result; review original listing",
      "unknowns": ["important details not confirmed by the source"]
    }}
  ]
}}

Rules:
- Return at most {MAX_RESULTS} distinct opportunities.
- Keep each listing concise; source_evidence must be at most 25 words.
- Do not invent organisations, listings, URLs, eligibility, deadlines, stipend, duration or benefits.
- Copy each source_url exactly from a page found during browser search. Never construct or guess a URL.
- Exclude expired, closed, generic search pages, articles, hackathons, competitions, scholarships and senior jobs.
- Prefer recently published or currently accepting listings. If current status is unclear, say so in unknowns.
- Use "Unknown" for missing scalar fields and [] for missing lists.
- application_url must be a real URL found on the page; if not found, use source_url.
- Do not include markdown, explanations, citations outside JSON, or any extra keys.
"""
    try:
        response = _get_client().chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are ELARIS's careful live opportunity researcher. "
                        "Use the browser search tool. Never fabricate listings or URLs. "
                        "Return concise JSON only."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            tools=[{"type": "browser_search"}],
            tool_choice="required",
            temperature=1,
            max_completion_tokens=1600,
            reasoning_effort="low",
        )
        content = response.choices[0].message.content or ""
    except Exception as exc:
        message = str(exc).lower()
        if any(token in message for token in ("429", "rate_limit", "quota")):
            if "tokens per minute" in message or "tpm" in message:
                detail = "Groq's per-minute token budget was reached. ELARIS now uses a shorter search request; wait 10–15 seconds before retrying."
            elif "requests per minute" in message or "rpm" in message:
                detail = "Groq's request-per-minute limit was reached. Wait about one minute before retrying."
            elif "tokens per day" in message or "tpd" in message or "requests per day" in message or "rpd" in message:
                detail = "Groq's daily usage limit was reached. It will reset at the time shown in your Groq Console limits page."
            else:
                detail = "Groq reported a rate or usage limit. Wait briefly, then retry; check the Groq Console limits page if it continues."
            raise GroqSearchError(detail) from exc
        if any(token in message for token in ("401", "unauthorized", "invalid_api_key")):
            raise GroqSearchError("Groq rejected the API key. Check the GROQ_API_KEY configuration.") from exc
        raise GroqSearchError(f"Live opportunity search failed ({type(exc).__name__}). Please retry.") from exc

    payload = _parse_payload(content)
    unique = {}
    for raw in payload["opportunities"]:
        if not isinstance(raw, dict):
            continue
        source_url = raw.get("source_url")
        if not _valid_url(source_url):
            continue
        raw["source_url"] = source_url.strip()
        if not _valid_url(raw.get("application_url")):
            raw["application_url"] = raw["source_url"]
        raw["verification_status"] = "Groq Browser Search result; review original listing"
        try:
            item = normalize_opportunity(raw)
        except (TypeError, ValueError):
            continue
        unique.setdefault(item["source_url"], item)
        if len(unique) >= MAX_RESULTS:
            break

    return list(unique.values())


def extract_opportunity_url(url):
    """Use Groq Browser Search to inspect a user-supplied opportunity URL."""
    if not _valid_url(url):
        raise GroqSearchError("Enter a complete HTTP(S) opportunity URL.")
    requested = url.strip().rstrip("/")
    results = search_opportunities(
        f"Inspect this exact opportunity listing URL: {requested}. "
        "Return details only from this specific page, not other opportunities."
    )
    for item in results:
        candidate = item.get("source_url", "").strip().rstrip("/")
        if candidate == requested:
            item["verification_status"] = "Groq Browser Search inspected the supplied URL; confirm details on the original page"
            return item
    raise GroqSearchError(
        "Groq Browser Search could not retrieve structured details for that exact URL. "
        "Paste the opportunity description instead."
    )
