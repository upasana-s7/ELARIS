"""ELARIS — discover opportunities, prepare with purpose, and track progress."""

from datetime import date, datetime
from html import escape

import streamlit as st

from config import missing_api_keys, GROQ_MODEL
from agent.groq_client import check_groq_connection
from database.db import (
    initialize_database,
    get_saved_opportunities,
    save_opportunity,
    delete_opportunity,
    get_profile,
    save_profile,
    update_opportunity_tracking,
)
from agent.workflow import run_research
from agent.readiness import analyze_readiness
from agent.assistant import respond_to_user
from agent.groq_search import extract_opportunity_url


st.set_page_config(
    page_title="ELARIS | Opportunity Discovery",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)
initialize_database()

# ---------- Product language and design ----------
# Navigation follows the user's journey rather than the order in which pages were built.
NAV = ["Overview", "Discover", "My Opportunities", "Readiness Studio", "ELARIS AI", "My Profile"]
CATEGORIES = [
    "Internships",
    "Entry-level jobs",
    "Student programmes",
    "Training & development",
]
STATUSES = [
    "Saved", "Interested", "Preparing", "Ready to apply", "Applied",
    "Assessment", "Interview", "Selected", "Rejected", "Withdrawn", "Expired",
]
ROLE_SKILLS = {
    "Data Analyst": ["Excel", "SQL", "Python", "Power BI / Tableau", "Statistics", "Data storytelling"],
    "Software Developer": ["Programming fundamentals", "Data structures", "Git / GitHub", "SQL / databases", "APIs", "Testing"],
    "AI / ML Intern": ["Python", "Maths & statistics", "SQL / data handling", "Machine learning", "Model evaluation", "Git / GitHub"],
    "Business Analyst": ["Advanced Excel", "SQL", "Business communication", "Data visualisation", "Problem solving", "Requirements analysis"],
    "UI / UX Designer": ["Figma", "User research", "Wireframing", "Prototyping", "Visual design", "Usability testing"],
    "Digital Marketing": ["Content strategy", "SEO", "Social media", "Analytics", "Copywriting", "Campaign measurement"],
    "Not sure yet": ["Communication", "Problem solving", "Digital literacy", "Excel", "Project experience"],
}
LEVELS = ["Not started", "Beginner", "Developing", "Comfortable", "Confident"]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root {
      --ink:#202b36; --muted:#6d7883; --paper:#f4f6f7; --surface:#ffffff;
      --line:#e4e9ed; --accent:#236b59; --accent-dark:#194f43;
      --accent-soft:#e8f2ee; --blue-soft:#edf3f8; --warm:#f7f0e8;
    }
    html,body,[class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:var(--paper); color:var(--ink); }
    [data-testid="stHeader"],[data-testid="stToolbar"] { background:transparent; }
    [data-testid="stAppViewContainer"] .main .block-container,section.main>div.block-container {
      max-width:1440px !important; padding:.8rem clamp(1rem,3vw,2.7rem) 2.5rem !important;
    }
    h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink) !important; letter-spacing:-.035em !important; }
    h1 { font-size:clamp(2rem,3.2vw,2.8rem) !important; font-weight:800 !important; line-height:1.12 !important; }
    h2 { font-size:1.55rem !important; font-weight:800 !important; }
    h3 { font-size:1.08rem !important; font-weight:750 !important; }
    p,label,li { color:#4d5963; }
    [data-testid="stSidebar"],[data-testid="collapsedControl"] { display:none !important; }
    .brand-lockup { display:flex; align-items:center; gap:10px; }
    .brand-symbol { width:40px;height:40px;display:flex;align-items:center;justify-content:center;border-radius:13px;background:var(--accent);color:#fff;font-size:21px;font-weight:800; }
    .brand-word { color:var(--ink);font-family:'Manrope',sans-serif;font-size:20px;line-height:1;font-weight:800;letter-spacing:.12em; }
    .brand-caption { color:var(--muted);font-size:9px;letter-spacing:.15em;text-transform:uppercase;margin-top:5px; }
    .topbar-divider { height:1px;background:var(--line);margin:12px 0 25px; }
    div[class*="st-key-nav_"] button { min-height:39px !important;border-radius:10px !important;padding:.4rem .5rem !important;font-size:.78rem !important;font-weight:650 !important;white-space:nowrap;box-shadow:none !important; }
    div[class*="st-key-nav_"] button[kind="primary"] { background:var(--ink) !important;border:1px solid var(--ink) !important;color:#fff !important; }
    div[class*="st-key-nav_"] button:not([kind="primary"]) { background:transparent !important;border:1px solid transparent !important;color:#53606b !important; }
    div[class*="st-key-nav_"] button:not([kind="primary"]):hover { background:#e9eef0 !important;color:var(--ink) !important; }
    .eyebrow { color:var(--accent);font-size:.67rem;font-weight:800;letter-spacing:.15em;text-transform:uppercase;margin-bottom:8px; }
    .section-intro { color:var(--muted);max-width:760px;line-height:1.65;margin-top:-.15rem;margin-bottom:1.2rem; }
    .hero { background:linear-gradient(115deg,#1f303a 0%,#264d4a 62%,#367a66 100%);border-radius:22px;padding:clamp(1.5rem,3vw,2.5rem);margin:0 0 1.25rem;color:white;box-shadow:0 14px 34px #203a3314; }
    .hero-grid { display:grid;grid-template-columns:minmax(0,1.55fr) minmax(230px,.7fr);gap:28px;align-items:center; }
    .hero .eyebrow { color:#b8d9cd; }
    .hero-title { color:#fff;font-family:'Manrope',sans-serif;font-size:clamp(2.05rem,4vw,3.25rem);font-weight:800;line-height:1.07;letter-spacing:-.055em;max-width:680px;margin:.35rem 0 .85rem; }
    .hero-copy { color:#e2eeea;font-size:1rem;line-height:1.7;max-width:620px; }
    .hero-panel { background:#ffffff13;border:1px solid #ffffff30;border-radius:16px;padding:17px 18px; }
    .hero-panel-title { color:#fff;font-weight:750;font-size:.85rem;margin-bottom:10px; }
    .hero-step { display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #ffffff26; }
    .hero-step-num { width:27px;height:27px;flex:0 0 27px;display:flex;align-items:center;justify-content:center;border-radius:50%;background:#ffffff24;color:#fff;font-size:.7rem;font-weight:800; }
    .hero-step strong { display:block;color:#fff;font-size:.8rem; }
    .hero-step small { display:block;color:#d6e6e0;font-size:.7rem;margin-top:2px; }
    [data-testid="stMetric"] { background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:12px 15px;min-height:82px;box-shadow:0 3px 12px #20304008; }
    [data-testid="stMetricLabel"] { color:var(--muted) !important; }
    [data-testid="stMetricValue"] { color:var(--ink) !important;font-family:'Manrope',sans-serif;font-size:1.65rem !important;font-weight:800 !important; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:var(--surface);border:1px solid var(--line) !important;border-radius:15px !important;box-shadow:0 3px 14px #20304008; }
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div { background:#fff !important;border:1px solid #dbe2e6 !important;border-radius:10px !important;color:var(--ink) !important; }
    [data-testid="stTextInput"] label,[data-testid="stTextArea"] label,[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label { color:#46535d !important;font-weight:650 !important;font-size:.83rem !important; }
    [data-baseweb="tag"] { background:var(--accent) !important;border:1px solid var(--accent) !important; }
    [data-baseweb="tag"] *,[data-baseweb="tag"] span { color:#fff !important;fill:#fff !important; }
    [role="option"][aria-selected="true"],li[aria-selected="true"] { background:var(--ink) !important;color:#fff !important; }
    .stButton>button,.stLinkButton>a { min-height:2.5rem;padding:.5rem .9rem;border:1px solid #dce3e7;border-radius:10px;background:#fff;color:#33414c;font-weight:650;box-shadow:none; }
    .stButton>button:hover,.stLinkButton>a:hover { border-color:var(--accent);color:var(--accent); }
    .stButton>button[kind="primary"],.stButton>button[kind="primary"] p { background:var(--accent) !important;border-color:var(--accent) !important;color:#fff !important; }
    .stButton>button[kind="primary"]:hover { background:var(--accent-dark) !important; }
    [data-testid="stExpander"] { background:#fff;border:1px solid var(--line);border-radius:12px; }
    [data-testid="stAlert"] { border-radius:11px; }
    .opportunity-title { font-family:'Manrope',sans-serif;font-weight:800;font-size:1.06rem;line-height:1.35;color:var(--ink); }
    .kicker { color:var(--muted);font-size:.65rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:4px; }
    .score-number,.readiness-score { font-family:'Manrope',sans-serif;font-size:1.45rem;font-weight:800;color:var(--accent); }
    .job-chip { display:inline-block;padding:5px 9px;margin:4px 5px 0 0;border-radius:999px;background:var(--accent-soft);color:var(--accent-dark);font-size:.68rem;font-weight:750; }
    .result-count { font-family:'Manrope',sans-serif;color:var(--ink);font-size:1.7rem;font-weight:800;letter-spacing:-.04em; }
    .readiness-panel { border:1px solid var(--line);border-radius:15px;padding:18px;background:#f4f8f6; }
    hr { border-color:var(--line); }
    @media(max-width:850px) { .hero-grid { grid-template-columns:1fr;gap:18px; } }
    @media(max-width:760px) {
      [data-testid="stAppViewContainer"] .main .block-container { padding:.55rem .8rem 1.8rem !important; }
      .hero { padding:1.4rem 1.15rem;border-radius:17px; }
      .hero-title { font-size:2.15rem; }
      div[class*="st-key-nav_"] button { font-size:.67rem !important;padding:.3rem .25rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def safe(value, fallback="Not provided"):
    if value is None or str(value).strip() == "":
        return fallback
    return escape(str(value).strip())


def profile_defaults():
    return {
        "name": "",
        "institution": "",
        "degree": "",
        "graduation_year": "",
        "certifications": "",
        "education": "College student",
        "field": "Computer Science / Data Science",
        "experience": "Beginner",
        "location": "India",
        "work_mode": ["Remote", "Hybrid"],
        "interests": ["Data", "Technology"],
        "target_role": "Data Analyst",
        "career_goal": "",
        "skills_text": "",
        "skills": {},
    }


def current_profile():
    stored = get_profile()
    base = profile_defaults()
    base.update(stored)
    if not isinstance(base.get("skills"), dict):
        base["skills"] = {}
    return base


def status_badge(status):
    colors = {
        "Selected": "success", "Interview": "success", "Applied": "info",
        "Assessment": "info", "Rejected": "error", "Expired": "warning",
        "Preparing": "warning", "Ready to apply": "success",
    }
    return colors.get(status, "secondary")


def render_opportunity(item, key, show_save=False):
    skills = item.get("skills") or []
    chips = "".join(f'<span class="job-chip">{safe(skill)}</span>' for skill in skills[:4])
    with st.container(border=True):
        heading, score_col = st.columns([5, 1], vertical_alignment="center")
        with heading:
            st.markdown(f'<div style="color:#6d7883;font-size:.82rem;font-weight:650">{safe(item.get("organization"))} · {safe(item.get("opportunity_type"))}</div><div class="opportunity-title">{safe(item.get("title"), "Untitled opportunity")}</div>', unsafe_allow_html=True)
        with score_col:
            score = item.get("fit_score")
            if score is not None:
                st.markdown(f'<div class="score-number">{safe(score)}/100</div><div class="kicker">Profile match</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="kicker">LIVE LISTING</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="color:#6d7883;font-size:.78rem;line-height:1.8">{safe(item.get("location"))} · {safe(item.get("work_mode"))} · {safe(item.get("duration"))} · {safe(item.get("compensation"))}</div>{chips}', unsafe_allow_html=True)
        st.caption(f"Source status: {item.get('verification_status','Not verified')}")
        if item.get("fit_reason"): st.caption(item["fit_reason"])
        actions=st.columns([1,1] if show_save else [1])
        with actions[0]:
            if st.button("View details →",key=f"details_{key}",use_container_width=True):
                st.session_state["selected_opportunity"]=dict(item)
                st.session_state["nav_target"]="Opportunity details"
                st.rerun()
        if show_save:
            with actions[1]:
                if st.button("＋ Save",key=f"save_{key}",type="primary",use_container_width=True):
                    try:
                        added=save_opportunity(item)
                        st.success("Added to My Opportunities." if added else "Already in your shortlist.")
                        st.rerun()
                    except Exception as exc: st.error(f"Could not save this opportunity: {exc}")
        source=item.get("source_url","")
        if source.startswith(("https://","http://")): st.link_button("Original listing ↗",source)

# ---------- Global workspace navigation ----------
profile = current_profile()
if "nav_target" in st.session_state:
    target = st.session_state.pop("nav_target")
    st.session_state["main_page"] = target if target in NAV or target in {"Opportunity details", "Saved opportunities", "Application tracker"} else st.session_state.get("main_page", "Overview")
current_page = st.session_state.get("main_page", st.session_state.get("main_nav", "Overview"))
legacy_opportunity_pages = {"Saved opportunities", "Application tracker"}
if current_page not in NAV and current_page != "Opportunity details" and current_page not in legacy_opportunity_pages:
    current_page = "Overview"
active_nav = "Discover" if current_page == "Opportunity details" else ("My Opportunities" if current_page in legacy_opportunity_pages else current_page)

brand_col, nav_col = st.columns([1.05, 4.95], vertical_alignment="center")
with brand_col:
    st.markdown('<div class="brand-lockup"><div class="brand-symbol">✳</div><div><div class="brand-word">ELARIS</div><div class="brand-caption">OPPORTUNITIES WITH CLARITY</div></div></div>', unsafe_allow_html=True)
with nav_col:
    nav_columns = st.columns([0.9, 0.85, 1.25, 1.2, 0.9, 0.85], gap="small")
    for nav_column, nav_item in zip(nav_columns, NAV):
        with nav_column:
            if st.button(nav_item, key=f"nav_{nav_item}", type="primary" if active_nav == nav_item else "secondary", use_container_width=True):
                st.session_state["main_page"] = nav_item
                st.session_state["main_nav"] = nav_item
                st.rerun()

with st.expander("API setup & diagnostics", expanded=False):
    missing = missing_api_keys()
    if missing:
        st.warning("Missing configuration: " + ", ".join(missing))
    st.caption(f"Groq model: {GROQ_MODEL}")
    st.caption("Groq powers both live web discovery and AI analysis. Olostep is no longer required.")
    if st.button("Test Groq connection", use_container_width=True, disabled=bool(missing)):
        try:
            st.success(check_groq_connection())
        except Exception as exc:
            st.error(str(exc))
st.markdown('<div class="topbar-divider"></div>', unsafe_allow_html=True)
page = {"My Profile": "My profile"}.get(current_page, current_page)

saved_items = get_saved_opportunities()
profile = current_profile()

# ---------- Overview ----------
if page == "Overview":
    greeting_name = profile.get("name", "").strip()
    greeting = f", {escape(greeting_name)}" if greeting_name else ""
    st.markdown(
        f'<div class="hero"><div class="hero-grid"><div><div class="eyebrow">YOUR NEXT STEP STARTS HERE</div><div class="hero-title">Find opportunities that move you forward{greeting}.</div><div class="hero-copy">Discover internships, student programmes and early-career roles that connect with your interests. Compare the requirements, understand your match and keep your shortlist organised.</div></div><div class="hero-panel"><div class="hero-panel-title">A simpler way to move forward</div><div class="hero-step"><span class="hero-step-num">01</span><div><strong>Explore</strong><small>Find roles that match your direction</small></div></div><div class="hero-step"><span class="hero-step-num">02</span><div><strong>Understand</strong><small>Review skills, eligibility and gaps</small></div></div><div class="hero-step"><span class="hero-step-num">03</span><div><strong>Keep track</strong><small>Save roles and manage applications</small></div></div></div></div></div>',
        unsafe_allow_html=True,
    )
    active_apps = sum(1 for item in saved_items if item.get("status") in ["Applied", "Assessment", "Interview"])
    interviews = sum(1 for item in saved_items if item.get("status") == "Interview")
    metric_cols = st.columns(3)
    metric_cols[0].metric("Saved opportunities", len(saved_items))
    metric_cols[1].metric("Applications in progress", active_apps)
    metric_cols[2].metric("Interviews", interviews)

    st.markdown("### Explore opportunities")
    st.markdown(
        '<div class="section-intro">Start with your interests or search across internships, entry-level roles and student programmes.</div>',
        unsafe_allow_html=True,
    )
    interest_values = profile.get("interests") or ["Data", "Technology"]
    if isinstance(interest_values, str):
        interest_values = [interest_values]
    target_role = profile.get("target_role") or "Internships for students"
    recommendation_map = {
        "Data": ("Data & Analytics", "Data analyst, business intelligence and data science internships", "Data Analytics"),
        "Technology": ("Technology", "Software, product and technology internships", "Software Development"),
        "AI / ML": ("AI & Machine Learning", "AI, machine learning and applied research roles", "AI / ML"),
        "Business": ("Business & Operations", "Business analyst, operations and finance internships", "Business / Finance"),
        "Design": ("Design & Product", "UI/UX, product design and creative roles", "Design"),
        "Marketing": ("Marketing & Growth", "Digital marketing, content and growth internships", "Marketing"),
        "Research": ("Research programmes", "Student research, lab and academic opportunities", "Research"),
        "Operations": ("Operations", "Operations, project coordination and analyst roles", "Business / Finance"),
    }
    picks = []
    for interest in interest_values:
        item = recommendation_map.get(interest)
        if item and item not in picks:
            picks.append(item)
    if not picks:
        picks = list(recommendation_map.values())[:4]
    picks = picks[:4]
    recommendation_cols = st.columns(len(picks), gap="medium")
    for idx, (column, recommendation) in enumerate(zip(recommendation_cols, picks)):
        title, description, domain_value = recommendation
        with column:
            with st.container(border=True):
                st.markdown(f'<div class="eyebrow">BASED ON YOUR INTEREST</div><h3>{escape(title)}</h3><p style="min-height:66px">{escape(description)}</p>', unsafe_allow_html=True)
                if st.button("Explore roles →", key=f"interest_pick_{idx}", use_container_width=True):
                    st.session_state["discover_query"] = f"{title} internships and entry-level opportunities for students in {profile.get('location') or 'India'}"
                    st.session_state["discover_domain"] = [domain_value]
                    st.session_state["main_page"] = "Discover"
                    st.rerun()

    st.markdown("### Your career direction")
    direction_left, direction_right = st.columns([1.25, 1], gap="large")
    with direction_left:
        with st.container(border=True):
            st.markdown(f"**{escape(target_role)}**")
            st.caption(f"{escape(profile.get('field') or 'Add your field of study')} · {escape(profile.get('location') or 'Add your preferred location')}")
            st.write("Your recommendations use the interests and preferences saved in My Profile.")
            if st.button("Update my interests & profile", key="overview_edit_profile", use_container_width=True):
                st.session_state["main_page"] = "My Profile"
                st.rerun()
    with direction_right:
        with st.container(border=True):
            st.markdown("**Ready to explore?**")
            st.write("Search by role, location, work mode and opportunity type. You can start with just one preference.")
            if st.button("Explore all opportunities →", key="overview_all_opportunities", type="primary", use_container_width=True):
                st.session_state["main_page"] = "Discover"
                st.rerun()

    if saved_items:
        st.markdown("### Recently saved")
        for item in saved_items[:3]:
            render_opportunity(item, f"overview_{item['id']}")
    else:
        st.caption("Your shortlist is empty for now. Save interesting roles from Discover and they will appear here.")

# ---------- Discover ----------
elif page == "Discover":
    st.markdown('<div class="eyebrow">OPPORTUNITY DISCOVERY</div>', unsafe_allow_html=True)
    st.title("Explore opportunities.")
    st.markdown(
        '<div class="section-intro">Find internships and early-career roles based on what you want to learn, where you want to work and the experience you have.</div>',
        unsafe_allow_html=True,
    )
    profile_interests = profile.get("interests") or []
    profile_role = profile.get("target_role") or ""
    with st.container(border=True):
        st.markdown("#### What are you looking for?")
        query = st.text_input(
            "Search by role, skill, organisation or interest",
            key="discover_query",
            placeholder="e.g. Data analyst internships for second-year students",
        )
        with st.expander("Add filters", expanded=True):
            filter_a, filter_b, filter_c = st.columns(3, gap="large")
            with filter_a:
                category = st.multiselect(
                    "Opportunity type",
                    ["Internship", "Entry-level job", "Student programme", "Research programme", "Graduate trainee", "Fellowship"],
                    default=["Internship"],
                    key="discover_category",
                )
                location = st.text_input(
                    "Preferred location",
                    value=profile.get("location") or "India",
                    key="discover_location",
                    placeholder="City, country or Remote",
                )
            with filter_b:
                domain_options = ["Data Analytics", "Data Science", "AI / ML", "Software Development", "Web Development", "Cybersecurity", "Cloud", "Business / Finance", "Design", "Marketing", "Research", "Operations"]
                default_domains = [value for value in profile_interests if value in domain_options]
                domain = st.multiselect("Area of interest", domain_options, default=default_domains, key="discover_domain")
                work_mode = st.multiselect(
                    "Work mode",
                    ["Remote", "Hybrid", "On-site"],
                    default=profile.get("work_mode") or ["Remote", "Hybrid"],
                    key="discover_work_mode",
                )
            with filter_c:
                experience = st.multiselect(
                    "Experience level",
                    ["No prior experience", "Current students", "Freshers / graduates", "0–1 years", "1–2 years"],
                    default=["No prior experience", "Current students"],
                    key="discover_experience",
                )
                compensation = st.selectbox(
                    "Compensation",
                    ["Any", "Paid / stipend", "Unpaid"],
                    key="discover_compensation",
                )
        additional = st.text_area(
            "Anything else? (optional)",
            key="discover_request",
            height=76,
            placeholder="e.g. flexible hours, certificate, LOR, specific eligibility or preferred organisations",
        )
        st.caption("Search uses live web results. Always check the original listing for current status and eligibility.")
        search_clicked = st.button("✦  Explore opportunities", type="primary", use_container_width=True)

    if search_clicked:
        if missing_api_keys():
            st.error("Add your Groq API key to enable live opportunity discovery.")
        else:
            profile_context = (
                f"Student profile: target role={profile_role or 'not specified'}; "
                f"interests={', '.join(profile_interests) if profile_interests else 'not specified'}; "
                f"skills={profile.get('skills_text') or 'not specified'}; "
                f"education={profile.get('education') or 'not specified'}; "
                f"experience={profile.get('experience') or 'not specified'}."
            )
            filter_context = (
                f"Opportunity types={', '.join(category) or 'any suitable early-career type'}; "
                f"location={location or 'any'}; areas={', '.join(domain) or 'based on search phrase and profile'}; "
                f"work mode={', '.join(work_mode) or 'any'}; "
                f"experience={', '.join(experience) or 'any student or early-career level'}; "
                f"compensation={compensation}."
            )
            search_request = (
                f"{query.strip() or 'Find internships and early-career opportunities'}\n"
                f"{filter_context}\n{profile_context}\n"
                f"Additional preferences={additional.strip() or 'none'}. "
                "Prioritise current, individual opportunity listings and official source pages."
            )
            try:
                with st.spinner("Searching the live web for opportunities that match your interests..."):
                    result = run_research(search_request)
                st.session_state["last_result"] = result
                st.session_state["last_request"] = query.strip()
                st.rerun()
            except Exception as exc:
                st.error(f"Opportunity search could not be completed: {exc}")

    result = st.session_state.get("last_result")
    if result:
        st.markdown("---")
        result_items = result.get("opportunities", [])
        sort_order = st.selectbox("Sort opportunities", ["Best fit first", "Deadline first", "As found"], key="discover_sort")
        if sort_order == "Deadline first":
            result_items = sorted(result_items, key=lambda item: str(item.get("deadline") or "zzzz"))
        elif sort_order == "Best fit first":
            result_items = sorted(
                result_items,
                key=lambda item: item.get("fit_score") if isinstance(item.get("fit_score"), (int, float)) else -1,
                reverse=True,
            )
        st.markdown(
            f'<div class="result-count">{len(result_items)} <span style="font-size:1rem;font-weight:600;color:#6d7883">opportunities found</span></div>',
            unsafe_allow_html=True,
        )
        st.caption("Listings are sourced from live web search. Details not confirmed by the source remain marked as unknown.")
        with st.expander("Search details"):
            for event in result.get("activity", []):
                st.write("· " + str(event))
        for idx, item in enumerate(result_items):
            render_opportunity(item, f"result_{idx}", show_save=True)
        if not result_items:
            st.info("No individual listings were found. Try a broader role, location or work mode.")

# ---------- Opportunity details ----------

elif page == "Opportunity details":
    item=st.session_state.get("selected_opportunity")
    if st.button("← Back to Discover"):
        st.session_state["main_page"]="Discover";st.session_state["main_nav"]="Discover";st.rerun()
    if not item:
        st.title("Opportunity details");st.info("Choose a listing from Discover or My Opportunities.")
    else:
        st.markdown('<div class="eyebrow">OPPORTUNITY OVERVIEW</div>',unsafe_allow_html=True)
        st.title(item.get("title") or "Opportunity details")
        st.markdown(f"**{safe(item.get('organization'))}** · {safe(item.get('opportunity_type'))}")
        metrics=st.columns(4);metrics[0].metric("Location",item.get("location") or "Unknown");metrics[1].metric("Work mode",item.get("work_mode") or "Unknown");metrics[2].metric("Deadline",item.get("deadline") or "Unknown");metrics[3].metric("Search relevance",f"{item.get('fit_score')}/100" if item.get("fit_score") is not None else "Not assessed")
        left,right=st.columns([1.35,1],gap="large")
        with left:
            with st.container(border=True):
                st.markdown("### Role requirements")
                st.markdown("**Eligibility & experience**");st.write(item.get("eligibility") or "Not specified by the source.")
                st.markdown("**Required skills**");skills=item.get("skills") or [];st.write(", ".join(skills) if skills else "Not specified by the source.")
                st.markdown("**Compensation**");st.write(item.get("compensation") or "Not specified by the source.")
                st.markdown("**Duration**");st.write(item.get("duration") or "Not specified by the source.")
                st.markdown("**Responsibilities**");st.write(item.get("responsibilities") or "Not specified by the source.")
                st.markdown("**Benefits**");benefits=item.get("benefits") or [];st.write(", ".join(benefits) if benefits else "Not specified by the source.")
            if item.get("unknowns"): st.warning("Details to verify: "+"; ".join(item["unknowns"]))
            if item.get("source_evidence"):
                with st.expander("Source evidence & verification"): st.write(item["source_evidence"])
        with right:
            with st.container(border=True):
                st.markdown("### Understand your match")
                st.write("Compare your profile with this listing. AI explains alignment, gaps and unknowns — it cannot predict an employer's decision.")
                if st.button("✦ Analyse my readiness",type="primary",use_container_width=True,disabled=not bool(get_profile())):
                    try:
                        with st.spinner("Comparing your profile with the role requirements..."):
                            analysis=analyze_readiness({"education":profile.get("education"),"field":profile.get("field"),"experience":profile.get("experience"),"location":profile.get("location"),"work_mode":profile.get("work_mode"),"interests":profile.get("interests"),"target_role":profile.get("target_role"),"skills":profile.get("skills_text") or profile.get("skills") or {},"projects_or_experience":profile.get("career_goal")},item)
                        st.session_state.setdefault("readiness_results",{})[item.get("source_url",item.get("title","selected"))]=analysis
                        st.rerun()
                    except Exception as exc: st.error(f"Readiness analysis could not be completed: {exc}")
                if not get_profile(): st.caption("Add your education, experience and skills in My Profile to enable AI analysis.")
                if item.get("source_url","").startswith(("https://","http://")): st.link_button("View original listing ↗",item["source_url"],use_container_width=True)
                application_url=item.get("application_url")
                if application_url and application_url.startswith(("https://","http://")) and application_url!=item.get("source_url"): st.link_button("Apply on organisation website ↗",application_url,use_container_width=True)
                if item.get("id"): st.success(f"Saved · Status: {item.get('status','Saved')}")
                elif st.button("＋ Save to My Opportunities",key="detail_save",use_container_width=True):
                    try: save_opportunity(item);st.success("Added to My Opportunities.");st.rerun()
                    except Exception as exc: st.error(f"Could not save this listing: {exc}")
        analysis=st.session_state.get("readiness_results",{}).get(item.get("source_url",item.get("title","selected")))
        if analysis:
            st.markdown("---");st.markdown('<div class="eyebrow">YOUR AI READINESS REVIEW</div>',unsafe_allow_html=True)
            with st.container(border=True):
                score=analysis.get("match_score");score_text=f"{score}/100" if score is not None else "—"
                st.markdown(f'<div class="readiness-panel"><div class="eyebrow">PROFILE-TO-REQUIREMENT ALIGNMENT</div><div class="readiness-score">{score_text}</div><h3>{safe(analysis.get("readiness_label"))}</h3><p>{safe(analysis.get("summary"))}</p></div>',unsafe_allow_html=True)
                st.markdown(f"**Eligibility:** {safe(analysis.get('eligibility_status'))}")
                match_col,gap_col=st.columns(2,gap="large")
                with match_col:
                    st.markdown("#### Matching requirements")
                    if analysis.get("matching_requirements"):
                        for entry in analysis["matching_requirements"]:
                            if isinstance(entry,dict): st.markdown(f"**{safe(entry.get('requirement'))}**\n\n{safe(entry.get('profile_evidence'))}")
                    else: st.caption("No confirmed matches could be established from the supplied profile.")
                with gap_col:
                    st.markdown("#### Gaps to review")
                    if analysis.get("gaps_to_review"):
                        for entry in analysis["gaps_to_review"]:
                            if isinstance(entry,dict): st.markdown(f"**{safe(entry.get('requirement'))}**\n\n{safe(entry.get('gap_type'))} · {safe(entry.get('why_it_matters'))}")
                    else: st.caption("No specific gaps were identified from the available information.")
                if analysis.get("strengths"):
                    st.markdown("#### Your strengths")
                    for value in analysis["strengths"]: st.markdown(f"- {safe(value)}")
                if analysis.get("concerns"):
                    st.markdown("#### Points to consider")
                    for value in analysis["concerns"]: st.markdown(f"- {safe(value)}")
                if analysis.get("missing_information"): st.info("Profile details that could improve this assessment: "+"; ".join(str(x) for x in analysis["missing_information"]))
                st.caption(analysis.get("selection_caveat") or "This is a profile-to-requirement assessment, not a prediction of shortlisting or selection.")

# ---------- Saved opportunities ----------
elif page == "My Opportunities":
    st.markdown('<div class="eyebrow">YOUR SHORTLIST & APPLICATIONS</div>',unsafe_allow_html=True)
    st.title("My Opportunities")
    st.markdown('<div class="section-intro">Keep the listings that matter close. Review requirements, revisit your AI match and update your application progress when you are ready.</div>',unsafe_allow_html=True)
    applied=sum(1 for x in saved_items if x.get("status") not in ["Saved","Interested"])
    interview_count=sum(1 for x in saved_items if x.get("status")=="Interview")
    m1,m2,m3=st.columns(3);m1.metric("Saved",len(saved_items));m2.metric("In progress",applied);m3.metric("Interviews",interview_count)
    filter_status=st.selectbox("Filter saved opportunities by status",["All"]+STATUSES,key="my_opportunities_filter")
    filtered=[x for x in saved_items if filter_status=="All" or x.get("status")==filter_status]
    st.caption(f"Showing {len(filtered)} of {len(saved_items)} saved opportunities.")
    if not filtered:
        st.info("No opportunities here yet. Discover listings and save the ones you want to revisit.")
        if st.button("Discover opportunities →",key="empty_saved_discover"):
            st.session_state["main_page"]="Discover";st.session_state["main_nav"]="Discover";st.rerun()
    else:
        for item in filtered:
            render_opportunity(item,f"my_saved_{item['id']}")
            st.caption(f"Status: {item.get('status','Saved')} · Saved {item.get('created_at','')}")
            if st.button("Remove from My Opportunities",key=f"remove_saved_{item['id']}"):
                if delete_opportunity(item["id"]):
                    st.success("Removed from your shortlist and tracker.");st.rerun()
                else: st.warning("This opportunity was already removed.")
elif page == "Saved opportunities":
    st.markdown('<div class="eyebrow">Your shortlist</div>', unsafe_allow_html=True)
    st.title("Opportunities you want to pursue.")
    st.markdown('<div class="section-intro">Review your saved opportunities, revisit source information and move promising options into preparation.</div>', unsafe_allow_html=True)
    if not saved_items:
        st.info("Nothing saved yet. Discover opportunities and choose “Save to my opportunities” when you find one worth pursuing.")
        if st.button("Discover opportunities →", type="primary"):
            st.session_state["nav_target"] = "Discover"
            st.rerun()
    else:
        filter_status = st.selectbox("Filter by status", ["All"] + STATUSES)
        filtered = [x for x in saved_items if filter_status == "All" or x.get("status") == filter_status]
        st.caption(f"Showing {len(filtered)} of {len(saved_items)} saved opportunities.")
        for item in filtered:
            render_opportunity(item, f"saved_{item['id']}")
            st.caption(f"Status: {item.get('status', 'Saved')} · Added {item.get('created_at', '')}")
            remove_col, _ = st.columns([1, 4])
            with remove_col:
                if st.button("Remove from shortlist", key=f"remove_saved_{item['id']}"):
                    if delete_opportunity(item["id"]):
                        st.success("Removed from your shortlist and tracker.")
                        st.rerun()
                    else:
                        st.warning("This opportunity was already removed.")

# ---------- Application tracker ----------
elif page == "Application tracker":
    st.markdown('<div class="eyebrow">03 / Track</div>', unsafe_allow_html=True)
    st.title("Your applications, all in one place.")
    st.markdown('<div class="section-intro">Update each opportunity as you move through the process. ELARIS keeps the history organised; you remain in control of status updates.</div>', unsafe_allow_html=True)
    applied_items = [x for x in saved_items if x.get("status") not in ["Saved", "Interested"]]
    m1, m2, m3 = st.columns(3)
    m1.metric("In application process", len([x for x in applied_items if x.get("status") not in ["Selected", "Rejected", "Withdrawn", "Expired"]]))
    m2.metric("Interviews", sum(1 for x in saved_items if x.get("status") == "Interview"))
    m3.metric("Positive outcomes", sum(1 for x in saved_items if x.get("status") == "Selected"))
    if not saved_items:
        st.info("Save an opportunity first. It will appear here so you can track preparation and application progress.")
    else:
        for item in saved_items:
            with st.expander(f"{item.get('title', 'Opportunity')} · {item.get('organization', 'Organisation')}  —  {item.get('status', 'Saved')}", expanded=False):
                if item.get("source_url", "").startswith(("https://", "http://")):
                    st.link_button("Open original listing ↗", item["source_url"])
                with st.form(f"tracking_form_{item['id']}"):
                    status = st.selectbox("Application status", STATUSES, index=STATUSES.index(item.get("status", "Saved")) if item.get("status") in STATUSES else 0)
                    app_date = st.text_input("Date applied (YYYY-MM-DD)", value=item.get("application_date") or "")
                    interview_date = st.text_input("Next interview / assessment date", value=item.get("interview_date") or "")
                    next_action = st.text_input("Next action", value=item.get("next_action") or "", placeholder="Example: Prepare SQL assessment")
                    resume_version = st.text_input("Resume version used", value=item.get("resume_version") or "")
                    notes = st.text_area("Notes", value=item.get("notes") or "", height=85)
                    submitted = st.form_submit_button("Update progress", type="primary")
                    if submitted:
                        invalid_dates = []
                        for label, value in (("Date applied", app_date.strip()), ("Interview / assessment date", interview_date.strip())):
                            if value:
                                try:
                                    datetime.strptime(value, "%Y-%m-%d")
                                except ValueError:
                                    invalid_dates.append(label)
                        if invalid_dates:
                            st.error("Use YYYY-MM-DD for: " + ", ".join(invalid_dates) + ".")
                        else:
                            try:
                                update_opportunity_tracking(
                                    item["id"], status=status, application_date=app_date.strip(),
                                    interview_date=interview_date.strip(), next_action=next_action.strip(),
                                    notes=notes.strip(), resume_version=resume_version.strip(),
                                )
                                st.success("Application progress updated.")
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Could not update progress: {exc}")
                if item.get("next_action"):
                    st.info("Next action: " + item["next_action"])

# ---------- Readiness Studio ----------
elif page == "Readiness Studio":
    st.markdown('<div class="eyebrow">AI READINESS ASSESSMENT</div>',unsafe_allow_html=True)
    st.title("Readiness Studio")
    st.markdown('<div class="section-intro">Understand how your current profile aligns with a specific opportunity. Assess a saved listing, paste its URL or provide the job description.</div>',unsafe_allow_html=True)
    saved_options={f"{x.get('title','Opportunity')} · {x.get('organization','Organisation')}":x for x in saved_items}
    source_mode=st.radio("Choose an assessment source",["Saved opportunity","Opportunity URL","Paste description"],horizontal=True,key="readiness_source_mode")
    selected_opportunity=None
    pasted_description=""
    opportunity_url=""
    if source_mode=="Saved opportunity":
        if saved_options:
            selected_label=st.selectbox("Choose a saved opportunity",list(saved_options.keys()),key="readiness_saved_select")
            selected_opportunity=saved_options[selected_label]
        else:
            st.info("You haven't saved any opportunities yet. You can still assess a listing by URL or pasted description.")
    elif source_mode=="Opportunity URL":
        opportunity_url=st.text_input("Original opportunity URL",placeholder="https://organisation.com/careers/internship",key="readiness_url")
    else:
        pasted_description=st.text_area("Paste the opportunity description",height=220,placeholder="Paste the role description, eligibility, required skills, stipend and other details...",key="readiness_description")
    if not profile.get("skills_text") and not profile.get("career_goal"):
        st.warning("Your profile is still quite empty. Add your education, skills and projects in My Profile for a more useful assessment.")
    if st.button("Analyse my readiness",type="primary",use_container_width=True,key="run_readiness_studio"):
        if not get_profile():
            st.error("Please add your profile details before running an assessment.")
        elif source_mode=="Saved opportunity" and not selected_opportunity:
            st.warning("Choose a saved opportunity, or use a URL or pasted description.")
        elif source_mode=="Opportunity URL" and not opportunity_url.strip():
            st.warning("Enter an opportunity URL first.")
        elif source_mode=="Paste description" and len(pasted_description.strip())<80:
            st.warning("Please paste more of the opportunity description so the assessment has enough evidence.")
        else:
            try:
                with st.spinner("Reviewing opportunity requirements against your profile..."):
                    if source_mode=="Opportunity URL":
                        opportunity=extract_opportunity_url(opportunity_url.strip())
                    elif source_mode=="Paste description":
                        opportunity={"title":"User-provided opportunity description","organization":"Not identified","source_url":"https://user-provided.invalid/opportunity-description","source_evidence":pasted_description.strip(),"verification_status":"User-provided description; original source not independently verified","unknowns":["Confirm the original organisation, current availability and application URL"]}
                    else:
                        opportunity=selected_opportunity
                    readiness_profile={k:profile.get(k) for k in ["education","field","experience","location","work_mode","interests","target_role","skills_text","skills","career_goal","projects","certifications"]}
                    analysis=analyze_readiness(readiness_profile,opportunity)
                    st.session_state["studio_assessment"]={"opportunity":opportunity,"analysis":analysis}
            except Exception as exc:
                st.error(f"Assessment could not be completed: {exc}")
    assessment=st.session_state.get("studio_assessment")
    if assessment:
        opportunity=assessment["opportunity"];analysis=assessment["analysis"]
        st.markdown("---")
        st.markdown(f"### {safe(opportunity.get('title'))}")
        st.caption(f"{safe(opportunity.get('organization'))} · {safe(opportunity.get('verification_status'))}")
        score=analysis.get("match_score")
        score_label=f"{score}/100" if score is not None else "Not enough information"
        st.markdown(f'<div class="readiness-panel"><div class="eyebrow">PROFILE-TO-REQUIREMENT ALIGNMENT</div><div class="readiness-score">{score_label}</div><h3>{safe(analysis.get("readiness_label"))}</h3><p>{safe(analysis.get("summary"))}</p></div>',unsafe_allow_html=True)
        st.markdown(f"**Eligibility:** {safe(analysis.get('eligibility_status'))}")
        match_col,gap_col=st.columns(2,gap="large")
        with match_col:
            st.markdown("#### Matching requirements")
            for entry in analysis.get("matching_requirements",[]):
                if isinstance(entry,dict): st.markdown(f"**{safe(entry.get('requirement'))}**  \n{safe(entry.get('profile_evidence'))}")
            if not analysis.get("matching_requirements"): st.caption("No confirmed matches yet.")
        with gap_col:
            st.markdown("#### Gaps to review")
            for entry in analysis.get("gaps_to_review",[]):
                if isinstance(entry,dict): st.markdown(f"**{safe(entry.get('requirement'))}**  \n{safe(entry.get('gap_type'))} · {safe(entry.get('why_it_matters'))}")
            if not analysis.get("gaps_to_review"): st.caption("No specific gaps identified.")
        if analysis.get("strengths"): st.markdown("#### Strengths\n"+"\n".join(f"- {safe(x)}" for x in analysis["strengths"]))
        if analysis.get("concerns"): st.markdown("#### Points to consider\n"+"\n".join(f"- {safe(x)}" for x in analysis["concerns"]))
        if analysis.get("missing_information"): st.info("Profile information that could improve this assessment: "+"; ".join(analysis["missing_information"]))
        st.caption(analysis.get("selection_caveat") or "This is a profile-to-requirement assessment, not a prediction of hiring or selection.")
        if opportunity.get("source_url","").startswith(("https://","http://")) and "user-provided.invalid" not in opportunity.get("source_url",""):
            st.link_button("Open original opportunity ↗",opportunity["source_url"])

# ---------- ELARIS AI ----------
elif page == "ELARIS AI":
    st.markdown('<div class="eyebrow">YOUR CONVERSATIONAL OPPORTUNITY ASSISTANT</div>',unsafe_allow_html=True)
    st.title("Talk opportunities through.")
    st.markdown('<div class="section-intro">Ask questions, explore live opportunities, compare requirements and understand what a listing means. Ask naturally — ELARIS AI can research listings too.</div>',unsafe_allow_html=True)
    if "elar_is_chat" not in st.session_state: st.session_state["elar_is_chat"]=[]
    for idx,turn in enumerate(st.session_state["elar_is_chat"]):
        with st.chat_message(turn.get("role","assistant")):
            st.markdown(turn.get("content",""))
            for item in turn.get("opportunities",[]):
                render_opportunity(item,f"chat_{idx}_{item.get('source_url','item')}",show_save=True)
    with st.form("elar_is_chat_form",clear_on_submit=True):
        chat_message=st.text_area("Message ELARIS AI",placeholder="e.g. Find remote data analytics internships in India for second-year students...",height=90,label_visibility="collapsed")
        chat_submit=st.form_submit_button("Send message",type="primary",use_container_width=True)
    if chat_submit:
        if not chat_message.strip():
            st.warning("Write a message first.")
        elif "GROQ_API_KEY" in missing_api_keys():
            st.error("ELARIS AI needs a Groq API key.")
        else:
            st.session_state["elar_is_chat"].append({"role":"user","content":chat_message.strip()})
            try:
                with st.spinner("ELARIS AI is thinking..."):
                    response=respond_to_user(chat_message.strip(),profile,st.session_state["elar_is_chat"][-8:])
                st.session_state["elar_is_chat"].append({"role":"assistant","content":response.get("reply",""),"opportunities":response.get("opportunities",[])})
                st.rerun()
            except Exception as exc:
                st.session_state["elar_is_chat"].append({"role":"assistant","content":f"I couldn't complete that request: {exc}","opportunities":[]})
                st.rerun()
    if st.button("Clear conversation",key="clear_elaris_chat"):
        st.session_state["elar_is_chat"]=[]
        st.rerun()

# ---------- My profile ----------
elif page == "My profile":
    st.markdown('<div class="eyebrow">YOUR PROFILE</div>', unsafe_allow_html=True)
    st.title("A little about you.")
    st.markdown('<div class="section-intro">Add a few details so AI can compare your profile with the requirements of each opportunity. You can edit these details any time.</div>', unsafe_allow_html=True)
    st.info("You can save a partial profile and come back later. Only add details you are comfortable sharing.")
    with st.form("profile_form"):
        name = st.text_input("Name (optional)", value=profile.get("name", ""))
        institution = st.text_input("College / institution",value=profile.get("institution",""),placeholder="Your college or university")
        degree_col,year_col=st.columns(2)
        with degree_col: degree=st.text_input("Degree / programme",value=profile.get("degree",""),placeholder="e.g. B.E. Computer Science and Data Science")
        with year_col: graduation_year=st.text_input("Expected graduation year",value=profile.get("graduation_year",""),placeholder="e.g. 2028")
        col1, col2 = st.columns(2)
        with col1:
            education = st.selectbox("Current stage", ["College student", "Recent graduate", "Fresher", "Early-career professional"], index=["College student", "Recent graduate", "Fresher", "Early-career professional"].index(profile.get("education", "College student")) if profile.get("education") in ["College student", "Recent graduate", "Fresher", "Early-career professional"] else 0)
            field = st.text_input("Field of study / work", value=profile.get("field", ""))
            experience = st.selectbox("Experience level", ["Beginner", "Some project experience", "Internship experience", "0–3 years professional experience"], index=["Beginner", "Some project experience", "Internship experience", "0–3 years professional experience"].index(profile.get("experience", "Beginner")) if profile.get("experience") in ["Beginner", "Some project experience", "Internship experience", "0–3 years professional experience"] else 0)
        with col2:
            location = st.text_input("Preferred country / location", value=profile.get("location", "India"))
            work_mode = st.multiselect("Preferred work mode", ["Remote", "Hybrid", "On-site"], default=profile.get("work_mode", ["Remote"]))
            target_role = st.selectbox("Career direction", list(ROLE_SKILLS.keys()), index=list(ROLE_SKILLS.keys()).index(profile.get("target_role", "Data Analyst")) if profile.get("target_role") in ROLE_SKILLS else 0)
        interests = st.multiselect("Areas of interest", ["Technology", "Data", "AI / ML", "Business", "Design", "Marketing", "Research", "Operations"], default=profile.get("interests", []))
        career_goal = st.text_area("Projects or relevant experience (optional)", value=profile.get("career_goal", ""), placeholder="Mention projects, coursework, volunteering or previous experience.", height=90)
        skills_text = st.text_area("Your current skills (optional)", value=profile.get("skills_text", ""), placeholder="Example: Excel, SQL basics, Python basics, Figma...", height=90)
        certifications = st.text_area("Certifications and achievements (optional)",value=profile.get("certifications",""),placeholder="Add relevant certificates, awards or programmes.",height=75)
        save_clicked = st.form_submit_button("Save my profile", type="primary")
        if save_clicked:
            updated = {
                "name": name.strip(), "institution":institution.strip(), "degree":degree.strip(),
                "graduation_year":graduation_year.strip(), "certifications":certifications.strip(),
                "education": education, "field": field.strip(),
                "experience": experience, "location": location.strip(),
                "work_mode": work_mode, "target_role": target_role,
                "interests": interests, "career_goal": career_goal.strip(),
                "skills_text": skills_text.strip(), "skills": profile.get("skills", {}),
            }
            save_profile(updated)
            st.success("Your profile has been saved.")
            st.rerun()
    st.markdown("---")
    st.caption("You can edit your details whenever your goals or experience change. ELARIS does not submit applications or contact employers.")

st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#929baa;font-size:.76rem;padding:8px 0">ELARIS · Discover opportunities. Understand your match. Make informed decisions.</div>',
    unsafe_allow_html=True,
)