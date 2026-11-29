"""Orchestrate ELARIS research with explicit workflow stages."""

from agent.planner import create_research_plan
from agent.evaluator import evaluate_opportunities
from models.opportunity import normalize_opportunity
from tools.web_search import search_opportunities


def run_research(user_request: str) -> dict:
    """Plan, collect, normalize, deduplicate, and evaluate research results.

    Approval and saving are deliberately left to the user interface.
    """
    plan = create_research_plan(user_request)
    raw_opportunities = []
    activity = [
        "Research request received",
        "Research plan created",
    ]

    for query in plan["search_queries"]:
        activity.append(f"Searching for: {query}")
        raw_opportunities.extend(search_opportunities(query))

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

    evaluated = evaluate_opportunities(user_request, list(unique.values()))
    activity.append(f"Evaluated {len(evaluated)} opportunities")

    return {
        "plan": plan,
        "opportunities": evaluated,
        "activity": activity,
    }
