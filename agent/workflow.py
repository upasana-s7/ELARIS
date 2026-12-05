"""Run a bounded live opportunity search through Groq Browser Search."""

from agent.groq_search import search_opportunities


def run_research(user_request: str) -> dict:
    """Discover source-linked listings in one browser-search request."""
    if not isinstance(user_request, str) or not user_request.strip():
        return {
            "plan": {"summary": "Add search preferences to discover opportunities.", "search_queries": []},
            "opportunities": [],
            "activity": ["No search preferences were supplied."],
        }

    activity = ["Searching the live web with Groq Browser Search"]
    records = search_opportunities(user_request)
    activity.append(f"Groq Browser Search returned {len(records)} unique source-linked listings")
    if records:
        activity.append("Listings are deduplicated by original source URL")
        activity.append("Unknown details remain unknown; review the original source before applying")
        activity.append("Nothing is saved until you choose to save it")
    else:
        activity.append("No usable individual opportunity pages were found; try broader filters")

    return {
        "plan": {
            "summary": "Live web search for student and early-career opportunities matching your preferences.",
            "search_queries": [user_request[:500]],
        },
        "opportunities": records,
        "activity": activity,
    }
