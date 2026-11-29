"""Evaluate opportunity fit without treating missing facts as confirmed."""

import json
from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL


def evaluate_opportunities(student_request: str, opportunities: list[dict]) -> list[dict]:
    if not opportunities:
        return []
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
Evaluate each opportunity against the student's request.
Use only the supplied opportunity information. Do not infer missing eligibility,
deadlines, payment, or remote status. Mark missing information as "Unknown".

Return a JSON array. For each item include:
"title", "organization", "location", "eligibility", "deadline",
"source_url", "fit_score" (0-100), "fit_reason", "unknowns".

Student request:
{student_request}

Opportunity records:
{json.dumps(opportunities, ensure_ascii=False)}
"""
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )
    raw = (response.text or "").strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    result = json.loads(raw)
    if not isinstance(result, list):
        raise ValueError("The evaluator returned an invalid result.")
    return result
