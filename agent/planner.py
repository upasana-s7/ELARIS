"""Plan focused searches for early-career opportunities."""

from agent.gemini_client import generate_json


def create_research_plan(user_request: str) -> dict:
    prompt = f"""
You are the opportunity discovery planner for ELARIS.
ELARIS serves college students, recent graduates, freshers and early-career
professionals (roughly 0-3 years of experience).

Only search these opportunity categories:
1. Internships (technical and non-technical)
2. Fresher, graduate trainee and entry-level jobs
3. Student programmes, student ambassador and campus representative roles
4. Credible training, bootcamp and career-development programmes

Do NOT search for hackathons, general competitions, senior-level jobs or
general scholarships. A fellowship may be included only when it is clearly
a career, research or professional development programme relevant to the user.

Turn the user's request into a concise, targeted web-search plan.
Return valid JSON only, with:
- "summary": one sentence describing the goal
- "search_queries": an array of 3 to 5 specific search queries
- "constraints": an array of explicit preferences or eligibility constraints

Keep queries specific, diverse, and relevant to the user's country and preferences.
Do not invent personal details. Preserve uncertainty where information is missing.
Prefer official employer, institution or programme pages.

User request:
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
