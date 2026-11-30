"""ELARIS — opportunity research and preparation agent."""

import streamlit as st

from config import missing_api_keys
from agent.gemini_client import check_gemini_connection
from tools.web_search import check_olostep_connection
from database.db import initialize_database, get_saved_opportunities, save_opportunity
from agent.workflow import run_research
from utils.helpers import display_value

st.set_page_config(page_title="ELARIS | Opportunity Intelligence", page_icon="✦", layout="wide")
initialize_database()

st.title("ELARIS")
st.caption("Discover with clarity. Move with confidence.")
st.write(
    "An AI-powered research agent that discovers opportunities, evaluates "
    "your fit, and helps you prepare — with you in control."
)

with st.sidebar:
    st.subheader("Your research")
    st.write("Describe the role, experience level, location, and work mode you prefer.")
    missing = missing_api_keys()
    if missing:
        st.warning("Setup required: " + ", ".join(missing))
    st.caption("Run a one-time live check before starting research. Olostep's check uses one search request (5 credits).")
    if st.button("Test API connections", disabled=bool(missing)):
        with st.spinner("Checking Gemini and Olostep..."):
            try:
                st.success("Gemini: " + check_gemini_connection())
            except Exception as exc:
                st.error("Gemini: " + str(exc))
            try:
                st.success("Olostep: " + check_olostep_connection())
            except Exception as exc:
                st.error("Olostep: " + str(exc))

request = st.text_area(
    "What opportunity are you looking for?",
    placeholder=(
        "I'm a second-year engineering student in India. "
        "Find remote software or AI internships that accept beginners."
    ),
    height=120,
)

if st.button("Start research", type="primary", disabled=bool(missing_api_keys())):
    if not request.strip():
        st.info("Describe what you are looking for first.")
    else:
        try:
            with st.spinner("ELARIS is planning and researching..."):
                result = run_research(request.strip())
            st.session_state["last_result"] = result
            st.session_state["last_request"] = request.strip()
        except Exception as exc:
            st.error(f"Research could not be completed: {exc}")

result = st.session_state.get("last_result")
if result:
    st.subheader("Research plan")
    st.write(result["plan"].get("summary", "Plan ready"))
    for query in result["plan"].get("search_queries", []):
        st.markdown(f"- {query}")

    st.subheader("Agent activity")
    for event in result.get("activity", []):
        st.write(f"✓ {event}")

    st.subheader("Research results")
    opportunities = result.get("opportunities", [])
    if not opportunities:
        st.info("No opportunities were returned. Try refining your request.")

    for index, opportunity in enumerate(opportunities):
        with st.container(border=True):
            st.markdown(f"**{display_value(opportunity.get('title'))}**")
            st.caption(display_value(opportunity.get("organization")))
            score = opportunity.get("fit_score")
            st.metric("Fit score", f"{score}/100" if score is not None else "Not scored")

            left, right = st.columns(2)
            with left:
                st.write(f"**Type:** {display_value(opportunity.get('opportunity_type'))}")
                st.write(f"**Work mode:** {display_value(opportunity.get('work_mode'))}")
                st.write(f"**Location:** {display_value(opportunity.get('location'))}")
                st.write(f"**Deadline:** {display_value(opportunity.get('deadline'))}")
            with right:
                st.write(f"**Eligibility:** {display_value(opportunity.get('eligibility'))}")
                st.write(f"**Compensation:** {display_value(opportunity.get('compensation'))}")
                st.write(f"**Verification:** {display_value(opportunity.get('verification_status'))}")
                skills = opportunity.get("skills") or []
                st.write("**Skills:** " + (", ".join(skills) if skills else "Unknown"))

            st.write(f"**Why it may fit:** {display_value(opportunity.get('fit_reason'))}")
            unknowns = opportunity.get("unknowns") or []
            if unknowns:
                st.warning("Details to verify: " + "; ".join(unknowns))

            evidence = opportunity.get("source_evidence")
            if evidence and evidence != "Unknown":
                with st.expander("Source evidence"):
                    st.write(evidence)

            url = opportunity.get("source_url", "")
            if url.startswith(("https://", "http://")):
                st.link_button("Open original source", url)
                if st.button("Approve and save", key=f"save_{index}"):
                    try:
                        saved = save_opportunity(opportunity)
                        st.success(
                            "Approved and saved to your tracker."
                            if saved
                            else "This source is already in your tracker."
                        )
                    except (TypeError, ValueError) as exc:
                        st.error(f"This record cannot be saved: {exc}")
                    except Exception as exc:
                        st.error(f"Could not save opportunity: {exc}")

st.divider()
st.subheader("Your approved opportunities")
saved_items = get_saved_opportunities()
if not saved_items:
    st.caption("Opportunities you approve will appear here.")
else:
    for item in saved_items:
        with st.container(border=True):
            st.markdown(f"**{item['title']}** — {item['organization']}")
            st.caption(
                f"{display_value(item.get('work_mode'))} · "
                f"{display_value(item.get('location'))} · "
                f"Saved {item.get('created_at', '')}"
            )
            if item.get("fit_score") is not None:
                st.write(f"Fit score: {item['fit_score']}/100")
            if item.get("unknowns"):
                st.caption("Still to verify: " + "; ".join(item["unknowns"]))
            st.link_button("View original source", item["source_url"])
