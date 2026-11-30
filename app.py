"""ELARIS — opportunity research and preparation agent."""

import streamlit as st

from config import missing_api_keys
from agent.gemini_client import check_gemini_connection
from tools.web_search import check_olostep_connection
from database.db import initialize_database, get_saved_opportunities, save_opportunity
from agent.workflow import run_research
from utils.helpers import display_value


st.set_page_config(
    page_title="ELARIS | Opportunity Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)
initialize_database()

# ---------- Visual system ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --bg: #080d18;
        --panel: #101827;
        --panel-2: #141f31;
        --line: rgba(148, 163, 184, .15);
        --muted: #91a0b6;
        --text: #edf3fb;
        --teal: #62e2cf;
        --blue: #8aaeff;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: radial-gradient(ellipse at 12% 0%, #14243a 0%, #080d18 42%); color: var(--text); }
    [data-testid="stHeader"] { background: rgba(8,13,24,.82); }
    [data-testid="stSidebar"] { background: #0b1321; border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] > div { padding-top: 1.5rem; }
    .block-container { max-width: 1380px; padding-top: 2.1rem; padding-bottom: 4rem; }
    h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -.035em; color: var(--text); }
    h1 { font-size: 2.8rem !important; font-weight: 700 !important; }
    h2 { font-size: 1.55rem !important; }
    h3 { font-size: 1.12rem !important; }
    p, label, li { color: #c7d2e2; }
    [data-testid="stMetric"] { background: linear-gradient(145deg, #152237, #101827); border: 1px solid var(--line); padding: 15px 18px; border-radius: 15px; }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; }
    [data-testid="stMetricValue"] { color: var(--text) !important; font-family: 'Space Grotesk', sans-serif; }
    [data-testid="stTextArea"] textarea, [data-testid="stTextInput"] input, [data-testid="stSelectbox"] > div > div {
        background: #111d2e !important; color: var(--text) !important; border: 1px solid #2b3b52 !important; border-radius: 12px !important;
    }
    [data-testid="stTextArea"] textarea:focus, [data-testid="stTextInput"] input:focus { border-color: var(--teal) !important; box-shadow: 0 0 0 1px var(--teal) !important; }
    .stButton > button, .stLinkButton > a {
        border-radius: 10px; border: 1px solid #33465e; background: #17253a; color: #eaf2ff;
        font-weight: 600; transition: all .18s ease;
    }
    .stButton > button:hover, .stLinkButton > a:hover { border-color: var(--teal); color: var(--teal); }
    .stButton > button[kind="primary"] { background: linear-gradient(100deg, #3ccbb8, #63dfca); color: #07151a; border: 0; font-weight: 700; }
    .stButton > button[kind="primary"]:hover { filter: brightness(1.08); color: #07151a; }
    [data-testid="stExpander"] { background: #101a2a; border: 1px solid var(--line); border-radius: 12px; }
    [data-testid="stVerticalBlockBorderWrapper"] { background: rgba(17, 27, 43, .82); border-color: var(--line) !important; border-radius: 16px !important; }
    [data-testid="stTabs"] button { color: #9eacc0; }
    [data-testid="stTabs"] button[aria-selected="true"] { color: var(--teal); }
    hr { border-color: var(--line); }
    .brand-lockup { display:flex; align-items:center; gap:12px; margin-bottom: 1.2rem; }
    .brand-mark { width:42px; height:42px; display:grid; place-items:center; border-radius:13px; color:#06191a; font-size:23px; font-weight:700; background:linear-gradient(145deg,#75f0d9,#46bcae); box-shadow:0 8px 30px rgba(69,210,190,.18); }
    .brand-name { font-family:'Space Grotesk',sans-serif; font-size:21px; font-weight:700; letter-spacing:.12em; color:#f0f6ff; }
    .brand-sub { color:#8292aa; font-size:10px; letter-spacing:.19em; text-transform:uppercase; margin-top:1px; }
    .eyebrow { color:var(--teal); font-size:.72rem; font-weight:700; letter-spacing:.18em; text-transform:uppercase; }
    .hero-title { font-family:'Space Grotesk',sans-serif; font-size:2.55rem; line-height:1.12; letter-spacing:-.05em; font-weight:700; color:#f2f7ff; margin:.35rem 0 .7rem; }
    .hero-copy { color:#9eacc0; font-size:1.02rem; max-width:680px; line-height:1.7; }
    .hero-panel { padding:1.65rem 1.8rem; border:1px solid rgba(98,226,207,.18); border-radius:20px; background:linear-gradient(120deg,rgba(24,48,66,.88),rgba(15,25,41,.92)); margin-bottom:1.3rem; }
    .pill { display:inline-block; padding:5px 10px; border-radius:999px; border:1px solid rgba(98,226,207,.25); color:#8be9d9; background:rgba(98,226,207,.08); font-size:.72rem; font-weight:600; }
    .section-kicker { color:#8292aa; font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; font-weight:700; }
    .muted { color:#91a0b6; }
    .op-title { font-family:'Space Grotesk',sans-serif; font-size:1.18rem; font-weight:600; color:#f0f6ff; margin-bottom:2px; }
    .score { color:var(--teal); font-family:'Space Grotesk',sans-serif; font-size:1.55rem; font-weight:700; }
    .tiny-label { color:#8292aa; font-size:.68rem; text-transform:uppercase; letter-spacing:.12em; }
    .side-note { color:#8494aa; font-size:.78rem; line-height:1.5; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        '<div class="brand-lockup"><div class="brand-mark">✦</div><div><div class="brand-name">ELARIS</div><div class="brand-sub">Opportunity intelligence</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section-kicker">Workspace</div>', unsafe_allow_html=True)
    st.markdown("**Research brief**")
    st.caption("Tell ELARIS what you want to discover. You stay in control of every save.")
    missing = missing_api_keys()
    if missing:
        st.warning("Setup required: " + ", ".join(missing))

    st.markdown("---")
    st.markdown('<div class="section-kicker">Connections</div>', unsafe_allow_html=True)
    st.caption("Run a live check when you need to verify your API setup. Olostep's check uses one search request (5 credits).")
    if st.button("↻  Test API connections", use_container_width=True, disabled=bool(missing)):
        with st.spinner("Checking connected services..."):
            try:
                st.session_state["gemini_check"] = ("success", check_gemini_connection())
            except Exception as exc:
                st.session_state["gemini_check"] = ("error", str(exc))
            try:
                st.session_state["olostep_check"] = ("success", check_olostep_connection())
            except Exception as exc:
                st.session_state["olostep_check"] = ("error", str(exc))

    for service, label in (("gemini_check", "Gemini"), ("olostep_check", "Olostep")):
        check = st.session_state.get(service)
        if check:
            status, message = check
            if status == "success":
                st.success(f"{label}: {message}")
            else:
                st.error(f"{label}: {message}")
        else:
            st.caption(f"○  {label} · Not checked")
    st.markdown("---")
    st.markdown('<div class="side-note">Private by design. ELARIS researches and prepares; it never applies or sends messages on your behalf.</div>', unsafe_allow_html=True)

# ---------- Header ----------
st.markdown(
    """
    <div class="hero-panel">
      <div class="eyebrow">Your opportunity research workspace</div>
      <div class="hero-title">Find the right next step.</div>
      <div class="hero-copy">An AI research agent that searches opportunities, inspects original sources and evaluates your fit — with transparent evidence and your approval at every step.</div>
      <div style="margin-top:18px"><span class="pill">✦ Human-approved research</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

saved_items = get_saved_opportunities()
last_result = st.session_state.get("last_result")
last_opportunities = (last_result or {}).get("opportunities", [])
metric_cols = st.columns(3)
with metric_cols[0]:
    st.metric("Saved opportunities", len(saved_items))
with metric_cols[1]:
    st.metric("Latest results", len(last_opportunities))
with metric_cols[2]:
    st.metric("Research mode", "On demand")

research_tab, tracker_tab = st.tabs(["✦  Research workspace", "▤  Saved tracker"])

with research_tab:
    st.markdown('<div class="section-kicker">01 / Define your search</div>', unsafe_allow_html=True)
    st.subheader("What are you looking for?")
    request = st.text_area(
        "Research brief",
        value=st.session_state.get("last_request", ""),
        placeholder=(
            "I'm a second-year engineering student in India. "
            "Find remote software or AI internships that accept beginners."
        ),
        height=125,
        label_visibility="collapsed",
    )
    action_col, helper_col = st.columns([1, 2])
    with action_col:
        start_clicked = st.button(
            "Start researching  →",
            type="primary",
            use_container_width=True,
            disabled=bool(missing),
        )
    with helper_col:
        st.caption("ELARIS plans the search, gathers source evidence and evaluates fit. Nothing is saved without your approval.")

    if start_clicked:
        if not request.strip():
            st.info("Add a short research brief before starting.")
        else:
            try:
                with st.spinner("ELARIS is planning, searching and inspecting sources..."):
                    new_result = run_research(request.strip())
                st.session_state["last_result"] = new_result
                st.session_state["last_request"] = request.strip()
                st.rerun()
            except Exception as exc:
                st.error(f"Research could not be completed: {exc}")

    result = st.session_state.get("last_result")
    if result:
        st.markdown("---")
        st.markdown('<div class="section-kicker">02 / Agent run</div>', unsafe_allow_html=True)
        plan = result.get("plan", {})
        plan_col, activity_col = st.columns([1, 1.35], gap="large")
        with plan_col:
            with st.container(border=True):
                st.markdown("### Research plan")
                st.write(plan.get("summary", "Plan ready"))
                for query in plan.get("search_queries", []):
                    st.markdown(f"- {query}")
                constraints = plan.get("constraints", [])
                if constraints:
                    st.caption("Constraints: " + " · ".join(str(item) for item in constraints))
        with activity_col:
            with st.container(border=True):
                st.markdown("### Agent activity")
                activity = result.get("activity", [])
                if activity:
                    for event in activity:
                        st.markdown(f"✓  {event}")
                else:
                    st.caption("Activity will appear here after the agent starts.")

        st.markdown("---")
        st.markdown('<div class="section-kicker">03 / Review and decide</div>', unsafe_allow_html=True)
        opportunities = result.get("opportunities", [])
        st.subheader(f"Research results · {len(opportunities)} found")
        if not opportunities:
            st.info("No opportunities were returned. Try broadening your role, location or experience requirements.")

        for index, opportunity in enumerate(opportunities):
            with st.container(border=True):
                title_col, score_col = st.columns([4, 1])
                with title_col:
                    st.markdown(f'<div class="op-title">{display_value(opportunity.get("title"))}</div>', unsafe_allow_html=True)
                    st.caption(display_value(opportunity.get("organization")))
                with score_col:
                    score = opportunity.get("fit_score")
                    st.markdown(
                        f'<div class="tiny-label">Fit score</div><div class="score">{str(score) + "/100" if score is not None else "—"}</div>',
                        unsafe_allow_html=True,
                    )

                info_cols = st.columns(4)
                fields = [
                    ("Work mode", opportunity.get("work_mode")),
                    ("Location", opportunity.get("location")),
                    ("Deadline", opportunity.get("deadline")),
                    ("Verification", opportunity.get("verification_status")),
                ]
                for col, (label, value) in zip(info_cols, fields):
                    with col:
                        st.markdown(f'<div class="tiny-label">{label}</div><div>{display_value(value)}</div>', unsafe_allow_html=True)

                detail_left, detail_right = st.columns(2)
                with detail_left:
                    st.write(f"**Type:** {display_value(opportunity.get('opportunity_type'))}")
                    st.write(f"**Eligibility:** {display_value(opportunity.get('eligibility'))}")
                    skills = opportunity.get("skills") or []
                    st.write("**Skills:** " + (", ".join(skills) if skills else "Unknown"))
                with detail_right:
                    st.write(f"**Compensation:** {display_value(opportunity.get('compensation'))}")
                    st.write(f"**Why it may fit:** {display_value(opportunity.get('fit_reason'))}")

                unknowns = opportunity.get("unknowns") or []
                if unknowns:
                    st.warning("Still to verify: " + "; ".join(unknowns))

                evidence = opportunity.get("source_evidence")
                if evidence and evidence != "Unknown":
                    with st.expander("View source evidence"):
                        st.write(evidence)

                source_url = opportunity.get("source_url", "")
                button_cols = st.columns([1, 1, 3])
                with button_cols[0]:
                    if source_url.startswith(("https://", "http://")):
                        st.link_button("Open source ↗", source_url, use_container_width=True)
                with button_cols[1]:
                    if st.button("Approve & save", key=f"save_{index}", use_container_width=True):
                        try:
                            was_saved = save_opportunity(opportunity)
                            st.success("Approved and saved to your tracker." if was_saved else "This source is already in your tracker.")
                        except (TypeError, ValueError) as exc:
                            st.error(f"This record cannot be saved: {exc}")
                        except Exception as exc:
                            st.error(f"Could not save opportunity: {exc}")

with tracker_tab:
    st.markdown('<div class="section-kicker">Your shortlist</div>', unsafe_allow_html=True)
    st.subheader("Approved opportunities")
    st.caption("Only opportunities you explicitly approve appear here.")
    saved_items = get_saved_opportunities()
    if not saved_items:
        st.info("Your tracker is empty for now. Review research results and approve opportunities to save them here.")
    else:
        st.markdown(f"**{len(saved_items)} opportunity{'ies' if len(saved_items) != 1 else ''} saved**")
        for item in saved_items:
            with st.container(border=True):
                title_col, meta_col = st.columns([3, 1])
                with title_col:
                    st.markdown(f'<div class="op-title">{display_value(item.get("title"))}</div>', unsafe_allow_html=True)
                    st.caption(display_value(item.get("organization")))
                    st.caption(
                        f"{display_value(item.get('work_mode'))}  ·  "
                        f"{display_value(item.get('location'))}  ·  "
                        f"Saved {item.get('created_at', '')}"
                    )
                with meta_col:
                    if item.get("fit_score") is not None:
                        st.metric("Fit score", f"{item['fit_score']}/100")
                if item.get("unknowns"):
                    st.warning("Still to verify: " + "; ".join(item["unknowns"]))
                if item.get("source_evidence"):
                    with st.expander("Saved source evidence"):
                        st.write(item["source_evidence"])
                st.link_button("View original source ↗", item["source_url"])

st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#6f8098;font-size:.76rem;padding:8px 0">ELARIS · Discover with clarity. Move with confidence. · You stay in control.</div>',
    unsafe_allow_html=True,
)
