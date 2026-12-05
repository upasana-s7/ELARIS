"""Orchestrate bounded opportunity research with graceful AI degradation."""

from concurrent.futures import ThreadPoolExecutor

from agent.planner import create_research_plan
from agent.evaluator import evaluate_opportunities
from models.opportunity import normalize_opportunity
from tools.web_search import search_opportunities


MAX_PARALLEL_SEARCHES = 3
MAX_EVALUATION_RECORDS = 6
EVALUATION_BATCH_SIZE = 2


def _fallback_plan(user_request: str) -> dict:
    """Keep source discovery available if Groq planning is temporarily rate-limited."""
    request = " ".join((user_request or "").split())[:650]
    return {
        "summary": "Searching official early-career opportunities using the supplied filters.",
        "search_queries": [
            request,
            f"official internships and student programmes {request[:350]}",
            f"official fresher graduate trainee entry-level opportunities {request[:350]}",
        ],
        "constraints": [],
    }


def run_research(user_request: str) -> dict:
    """Search sources, preserve source records, and add AI fit annotations in small batches."""
    activity = ["Research request received"]
    try:
        plan = create_research_plan(user_request[:1400])
        activity.append("AI research plan created")
    except Exception as exc:
        plan = _fallback_plan(user_request)
        activity.append(
            f"AI planning unavailable ({type(exc).__name__}); used a direct-search plan instead"
        )

    queries = [
        query.strip()
        for query in plan.get("search_queries", [])[:MAX_PARALLEL_SEARCHES]
        if isinstance(query, str) and query.strip()
    ]
    if not queries:
        queries = _fallback_plan(user_request)["search_queries"]
        activity.append("Used direct-search queries because the planner returned none")

    activity.append(f"Searching {len(queries)} targeted queries in parallel")
    def safe_search(query: str):
        try:
            return search_opportunities(query), None
        except Exception as exc:
            return [], exc

    with ThreadPoolExecutor(max_workers=min(MAX_PARALLEL_SEARCHES, len(queries))) as pool:
        search_outcomes = list(pool.map(safe_search, queries))

    raw_opportunities = []
    search_errors = []
    for found, error in search_outcomes:
        if error:
            search_errors.append(error)
            activity.append(f"One source search failed ({type(error).__name__})")
        scraped = sum(
            1 for item in found
            if item.get("source_evidence")
            and "Page content retrieved" in item.get("verification_status", "")
        )
        activity.append(f"Olostep returned {len(found)} links; extracted {scraped} source pages")
        raw_opportunities.extend(found)

    unique = {}
    rejected_records = 0
    for raw_item in raw_opportunities:
        try:
            item = normalize_opportunity(raw_item)
            unique.setdefault(item["source_url"], item)
        except (TypeError, ValueError):
            rejected_records += 1

    records = list(unique.values())
    activity.append(f"Collected {len(records)} unique source records")
    if not records and search_errors:
        raise RuntimeError(
            "Olostep could not complete any searches. " + str(search_errors[0])
        ) from search_errors[0]
    if rejected_records:
        activity.append(f"Skipped {rejected_records} records without valid source URLs")

    # AI only ranks a small shortlist. Source records remain available even if
    # Groq is rate-limited, and each request stays comfortably below the TPM cap.
    shortlist = records[:MAX_EVALUATION_RECORDS]
    evaluated_by_url = {}
    for start in range(0, len(shortlist), EVALUATION_BATCH_SIZE):
        batch = shortlist[start:start + EVALUATION_BATCH_SIZE]
        try:
            evaluated = evaluate_opportunities(user_request, batch)
            evaluated_by_url.update({
                item["source_url"]: item
                for item in evaluated
                if item.get("source_url")
            })
            activity.append(f"AI-reviewed {len(evaluated)} of {len(batch)} shortlisted listings")
        except Exception as exc:
            activity.append(
                f"AI fit review temporarily unavailable for a batch ({type(exc).__name__}); "
                "the original source listings are still shown"
            )

    final_opportunities = [
        evaluated_by_url.get(item["source_url"], item) for item in records
    ]
    activity.append("Source links and original listing details were preserved")
    activity.append("Nothing is saved until you choose to save it")

    return {
        "plan": plan,
        "opportunities": final_opportunities,
        "activity": activity,
    }
