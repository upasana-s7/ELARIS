"""Convert a student's request into a focused research plan."""

import json
from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL


def create_research_plan(user_request: str) -> dict:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
You are the planning component of ELARIS, an opportunity research agent.
Turn the student's request into a concise, targeted web-search plan.

Return valid JSON only, with:
- "summary": one sentence describing the goal
- "search_queries": an array of 3 to 5 specific search queries
- "constraints": an array of explicit preferences or eligibility constraints

Do not invent personal details. Preserve uncertainty where information is missing.

Student request:
{user_request}
"""
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )
    raw = (response.text or "").strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    plan = json.loads(raw)

    if not isinstance(plan.get("search_queries"), list):
        raise ValueError("The model returned an invalid research plan.")
    return plan
