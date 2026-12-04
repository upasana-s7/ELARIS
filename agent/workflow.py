"""Orchestrate ELARIS research with bounded parallel search."""

from concurrent.futures import ThreadPoolExecutor

from agent.planner import create_research_plan
from agent.evaluator import evaluate_opportunities
from models.opportunity import normalize_opportunity
from tools.web_search import search_opportunities


MAX_PARALLEL_SEARCHES = 3
MAX_EVALUATION_RECORDS = 12


def run_research(user_request: str) -> dict:
    """Plan, search sources concurrently, normalize, deduplicate, and evaluate.

    Search and extraction are parallelised with bounded concurrency. Saving
    remains an explicit user action in the interface.
    """
    plan = create_research_plan(user_request)
    queries = plan["search_queries"][:MAX_PARALLEL_SEARCHES]
    activity = [
        "Research request received",
        "Research plan created",
        f"Searching {len(queries)} targeted queries in parallel",
    ]

    # executor.map preserves query order while overlapping network latency.
    with ThreadPoolExecutor(max_workers=min(MAX_PARALLEL_SEARCHES, len(queries))) as pool:
        query_results = list(pool.map(search_opportunities, queries))

    raw_opportunities = []
    for query, found in zip(queries, query_results):
        scraped = sum(
            1 for item in found
            if item.get("source_evidence")
            and "Page content retrieved" in item.get("verification_status", "")
        )
        activity.append(
            f"Olostep returned {len(found)} links for a search; extracted page content for {scraped}"
        )
        raw_opportunities.extend(found)

    unique = {}
    rejected_records = 0
    for raw_item in raw_opportunities:
        try:
            item = normalize_opportunity(raw_item)
            unique.setdefault(item["source_url"], item)
        except (TypeError, ValueError):
            rejected_records += 1

    activity.append(f"Collected {len(unique)} unique source records")
    if rejected_records:
        activity.append(f"Skipped {rejected_records} records without valid source URLs")

    # Keep the evaluator prompt bounded; all discovered records remain visible.
    records = list(unique.values())
    evaluated = evaluate_opportunities(user_request, records[:MAX_EVALUATION_RECORDS])
    evaluated_by_url = {item.get("source_url"): item for item in evaluated}
    final_opportunities = [
        evaluated_by_url.get(item["source_url"], item) for item in records
    ]

    activity.append(f"AI-reviewed {len(evaluated)} opportunities")
    activity.append("Waiting for your approval before anything is saved")

    return {
        "plan": plan,
        "opportunities": final_opportunities,
        "activity": activity,
    }
