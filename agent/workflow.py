"""Orchestrate ELARIS research with explicit workflow stages."""

from agent.planner import create_research_plan
from agent.evaluator import evaluate_opportunities
from tools.web_search import search_opportunities


def run_research(user_request: str) -> dict:
    """Run planning, web research, and evaluation.

    Approval and saving are deliberately left to the user interface.
    """
    plan = create_research_plan(user_request)
    raw_opportunities = []

    for query in plan["search_queries"]:
        raw_opportunities.extend(search_opportunities(query))

    # Remove duplicate records by source URL while preserving order.
    unique = {}
    for item in raw_opportunities:
        url = item.get("source_url")
        if url:
            unique[url] = item

    evaluated = evaluate_opportunities(user_request, list(unique.values()))
    return {
        "plan": plan,
        "opportunities": evaluated,
        "activity": [
            "Research request understood",
            "Search plan created",
            f"Collected {len(unique)} unique source records",
            f"Evaluated {len(evaluated)} opportunities",
        ],
    }
