"""Conversational ELARIS assistant with an explicit opportunity-search handoff."""

from agent.groq_client import generate_json
from agent.workflow import run_research


def respond_to_user(message: str, profile: dict, history: list[dict]) -> dict:
    """Answer a chat turn or delegate a natural-language opportunity search."""
    context = history[-8:] if isinstance(history, list) else []
    prompt = f"""
You are ELARIS AI, an assistant for college students, recent graduates,
freshers and early-career professionals exploring internships, entry-level
jobs, student programmes and credible career-development programmes.

Decide whether the user is asking to find/search/discover actual opportunities.
Return JSON only:
{{"needs_opportunity_search": true or false, "reply": "brief helpful response"}}

Set needs_opportunity_search=true only when the user wants actual current
opportunity listings. Questions about eligibility, skills, explaining a listing,
profile readiness, comparisons using supplied context, and general guidance
should be answered conversationally (false).

Do not invent live listings, deadlines, stipend amounts, eligibility rules or
application links. For general questions, be clear about uncertainty.
The assistant is not a selection predictor and must not promise hiring outcomes.

User profile context:
{profile}

Recent conversation:
{context}

User message:
{message}
"""
    decision = generate_json(prompt, "responding in ELARIS AI")
    if not isinstance(decision, dict):
        return {"reply": "I couldn't prepare a response just now. Please try again.", "opportunities": []}

    if decision.get("needs_opportunity_search") is True:
        result = run_research(message)
        return {
            "reply": decision.get("reply") or "I researched opportunities matching your request. Review the source details below.",
            "opportunities": result.get("opportunities", []),
            "activity": result.get("activity", []),
        }

    return {"reply": decision.get("reply") or "I can help you explore opportunities and understand their requirements.", "opportunities": []}
