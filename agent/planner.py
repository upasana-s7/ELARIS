"""Convert a student's request into a focused research plan."""

from agent.gemini_client import generate_json


def create_research_plan(user_request: str) -> dict:
    prompt = f"""
You are the planning component of ELARIS, an opportunity research agent.
Turn the student's request into a concise, targeted web-search plan.

Return valid JSON only, with:
- "summary": one sentence describing the goal
- "search_queries": an array of 3 to 5 specific search queries
- "constraints": an array of explicit preferences or eligibility constraints

Keep queries specific, diverse, and relevant to the student's country and preferences.
Do not invent personal details. Preserve uncertainty where information is missing.

Student request:
{user_request}
"""
    plan = generate_json(prompt, "creating the research plan")
    if not isinstance(plan, dict):
        raise ValueError("Gemini returned a research plan in an unexpected format.")

    queries = plan.get("search_queries")
    if not isinstance(queries, list):
        raise ValueError("Gemini's research plan did not contain a search_queries list.")
    clean_queries = []
    for query in queries:
        if isinstance(query, str) and query.strip() and query.strip() not in clean_queries:
            clean_queries.append(query.strip())
    if not clean_queries:
        raise ValueError("Gemini did not produce any usable search queries.")

    plan["search_queries"] = clean_queries[:5]
    if not isinstance(plan.get("constraints"), list):
        plan["constraints"] = []
    return plan
