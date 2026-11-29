"""ELARIS — opportunity research and preparation agent."""

import streamlit as st

from config import missing_api_keys
from database.db import initialize_database, get_saved_opportunities, save_opportunity
from agent.workflow import run_research
from utils.helpers import display_value

st.set_page_config(
    page_title="ELARIS | Opportunity Intelligence",
    page_icon="✦",
    layout="wide",
)

initialize_database()

st.title("ELARIS")
st.caption("Discover with clarity. Move with confidence.")
st.write(
    "An AI-powered research agent that discovers opportunities, evaluates "
    "your fit, and helps you prepare — with you in control."
)

with st.sidebar:
    st.subheader("Your research")
    st.write("Start with a clear description of the opportunity you are looking for.")
    missing = missing_api_keys()
    if missing:
        st.warning("Setup required: " + ", ".join(missing))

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

    st.subheader("Research activity")
    for event in result.get("activity", []):
        st.write(f"✓ {event}")

    st.subheader("Opportunities")
    opportunities = result.get("opportunities", [])
    if not opportunities:
        st.info("No opportunities were returned. Try refining your request.")
    for index, opportunity in enumerate(opportunities):
        with st.container(border=True):
            st.markdown(f"**{display_value(opportunity.get('title'))}**")
            st.write(display_value(opportunity.get("organization")))
            st.write(f"Fit score: {display_value(opportunity.get('fit_score'))}/100")
            st.write(f"Why it may fit: {display_value(opportunity.get('fit_reason'))}")
            st.write(f"Eligibility: {display_value(opportunity.get('eligibility'))}")
            st.write(f"Deadline: {display_value(opportunity.get('deadline'))}")
            st.write(f"Location: {display_value(opportunity.get('location'))}")
            url = opportunity.get("source_url", "")
            if url.startswith(("https://", "http://")):
                st.link_button("Open source", url)
                if st.button("Save this opportunity", key=f"save_{index}"):
                    try:
                        saved = save_opportunity(opportunity)
                        st.success("Saved to your tracker." if saved else "This source is already saved.")
                    except Exception as exc:
                        st.error(f"Could not save opportunity: {exc}")

st.divider()
st.subheader("Your saved opportunities")
saved_items = get_saved_opportunities()
if not saved_items:
    st.caption("Opportunities you approve and save will appear here.")
else:
    for item in saved_items:
        st.markdown(f"**{item['title']}** — {item['organization']}")
        st.markdown(f"[View source]({item['source_url']})")
