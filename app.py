"""ELARIS — discover opportunities, prepare with purpose, and track progress."""

from datetime import date, datetime
from html import escape

import streamlit as st

from config import missing_api_keys, GROQ_MODEL
from agent.groq_client import check_groq_connection
from tools.web_search import check_olostep_connection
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
from tools.web_search import scrape_opportunity_url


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
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root{--ink:#292820;--muted:#77756c;--paper:#f7f4ec;--line:#e9e3d7;--violet:#b95e3e;--lav:#f5e7df;--blue:#466b91;--coral:#d88a68}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
    .stApp{color:var(--ink);background:radial-gradient(ellipse at 8% 0%,rgba(185,94,62,.07),transparent 32rem),radial-gradient(ellipse at 92% 8%,rgba(70,107,145,.06),transparent 28rem),#f7f4ec}
    [data-testid="stHeader"],[data-testid="stToolbar"]{background:transparent}
    section.main>div.block-container{max-width:1600px;padding:1.1rem clamp(1rem,2.2vw,2rem) 3rem}
    h1,h2,h3{font-family:'Manrope',sans-serif!important;color:var(--ink)!important;letter-spacing:-.045em!important}
    h1{font-size:clamp(2rem,3vw,2.7rem)!important;font-weight:800!important;line-height:1.12!important}h2{font-size:1.65rem!important;font-weight:800!important}h3{font-size:1.13rem!important;font-weight:750!important}
    p,label,li{color:#514d68}
    .topbar-brand{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:9px 0 20px;margin-bottom:10px;border-bottom:1px solid #e9e3d7}
    .brand-lockup{display:flex;align-items:center;gap:11px}.brand-symbol{width:43px;height:43px;display:flex;align-items:center;justify-content:center;border-radius:15px;background:linear-gradient(145deg,#7052d5,#a18bf4);color:#fff;font-size:22px;font-weight:800;box-shadow:0 8px 18px #b95e3e33}
    .brand-word{font-family:'Manrope',sans-serif;font-size:21px;line-height:1;font-weight:800;letter-spacing:.17em;color:#292820}.brand-caption{color:#9691aa;font-size:9px;letter-spacing:.15em;text-transform:uppercase;margin-top:5px}.topbar-promise{color:#77756c;font-size:.84rem}
    .st-key-workspace_nav{display:flex;gap:7px;align-items:center;flex-wrap:wrap;padding:7px 0 19px;margin:0 0 22px;background:transparent}.st-key-workspace_nav [data-testid="stButton"]{margin:0}
    .st-key-workspace_nav .stButton>button{min-height:40px;padding:.5rem 1rem;border:1px solid transparent;border-radius:12px;background:transparent;color:#716d86;font-weight:700;box-shadow:none}
    .st-key-workspace_nav .stButton>button:hover{background:#f2effb;border-color:#e9e2fb;color:var(--violet)}.st-key-workspace_nav .stButton>button[kind="primary"]{background:#eee9ff;border-color:#ded4ff;color:#5e45c5;box-shadow:none}
    .eyebrow{color:#7659d8;font-size:.69rem;font-weight:800;letter-spacing:.17em;text-transform:uppercase;margin-bottom:8px}.section-intro{color:#79758e;max-width:780px;line-height:1.7;margin-top:-.2rem;margin-bottom:1.3rem}
    .hero{overflow:hidden;color:#fff;border:0;border-radius:28px;padding:2.5rem 2.6rem;margin:0 0 1.5rem;background:radial-gradient(circle at 82% 5%,#ffffff45,transparent 14rem),radial-gradient(circle at 70% 110%,#d88a6855,transparent 20rem),linear-gradient(112deg,#5540b8,#7860db 58%,#8c7ce8);box-shadow:0 18px 42px #5b43b32e}
    .hero-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(230px,.75fr);gap:32px;align-items:center}.hero .eyebrow{color:#ded5ff}.hero-title{color:#fff;font-family:'Manrope',sans-serif;font-size:clamp(2.15rem,4vw,3.3rem);font-weight:800;line-height:1.08;letter-spacing:-.06em;max-width:660px;margin:.45rem 0 .8rem}.hero-copy{color:#eeeaff;font-size:1rem;line-height:1.75;max-width:640px}
    .hero-panel{padding:19px;border-radius:20px;background:#ffffff21;border:1px solid #ffffff33}.hero-panel-title{color:#fff;font-weight:750;font-size:.88rem;margin-bottom:12px}.hero-step{display:flex;align-items:center;gap:10px;padding:9px 0;border-top:1px solid #ffffff29}.hero-step:first-of-type{border-top:0}.hero-step-num{display:flex;align-items:center;justify-content:center;width:28px;height:28px;flex:0 0 28px;border-radius:10px;background:#ffffff2e;color:#fff;font-size:.72rem;font-weight:800}.hero-step strong{display:block;color:#fff;font-size:.82rem}.hero-step small{display:block;color:#e0dafa;font-size:.72rem;margin-top:2px}
    [data-testid="stMetric"]{background:#fff;border:1px solid #eeeaf6;border-radius:17px;padding:15px 17px;min-height:95px;box-shadow:0 6px 20px #352a5d0a}[data-testid="stMetricLabel"]{color:#88839c!important}[data-testid="stMetricValue"]{color:#30294c!important;font-family:'Manrope',sans-serif;font-size:1.8rem!important;font-weight:800!important}
    [data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid #eeeaf6!important;border-radius:18px!important;box-shadow:0 6px 22px #352a5d0a}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"]>div>div,[data-testid="stMultiSelect"]>div>div{background:#fff!important;border:1px solid #e6e1f0!important;border-radius:12px!important;color:var(--ink)!important}
    [data-testid="stTextInput"] label,[data-testid="stTextArea"] label,[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label{color:#4f4a68!important;font-weight:700!important}
    .stButton>button,.stLinkButton>a{min-height:2.6rem;padding:.55rem 1rem;border:1px solid #e5e0ef;border-radius:12px;background:#fff;color:#393452;font-weight:700;transition:all .16s ease}.stButton>button:hover,.stLinkButton>a:hover{border-color:#a996ee;color:#654bc8;transform:translateY(-1px);box-shadow:0 7px 18px #49378f14}
    .stButton>button[kind="primary"],.stButton>button[kind="primary"] p{background:linear-gradient(110deg,#7053d4,#8a72e7);border-color:#7053d4;color:#fff!important}.stButton>button[kind="primary"]:hover{background:#5d43c1}
    [data-testid="stExpander"]{background:#fff;border:1px solid #eeeaf6;border-radius:14px}[data-testid="stAlert"]{border-radius:14px}
    .opportunity-title{font-family:'Manrope',sans-serif;font-weight:800;font-size:1.12rem;line-height:1.35;color:#2d2848}.kicker{color:#938da7;font-size:.66rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;margin-bottom:4px}.score-number{font-family:'Manrope',sans-serif;font-size:1.55rem;font-weight:800;line-height:1.1;color:#7154d8}
    .job-chip{display:inline-block;padding:5px 9px;margin:4px 5px 0 0;border-radius:999px;background:#f1edff;color:#6850c6;font-size:.69rem;font-weight:750}.result-count{font-family:'Manrope',sans-serif;color:#30294c;font-size:1.8rem;font-weight:800;letter-spacing:-.04em}.readiness-panel{border:1px solid #e8e1fa;border-radius:18px;padding:20px;background:linear-gradient(135deg,#faf8ff,#fff 70%,#fff6f4)}.readiness-score{font-family:'Manrope',sans-serif;font-size:2.5rem;font-weight:800;letter-spacing:-.06em;color:#6d51d2}
    hr{border-color:#eeeaf6}.st-key-workspace_nav [data-testid="stHorizontalBlock"]{display:flex;flex-wrap:nowrap!important;gap:7px;overflow-x:auto;scrollbar-width:none}.st-key-workspace_nav [data-testid="column"]{flex:1 0 145px;min-width:145px}
    [data-testid="stSidebar"]{background:#eee9df;border-right:1px solid #e1d9cc}
    [data-testid="stSidebar"] [data-testid="stButton"]>button{justify-content:flex-start;text-align:left;border:1px solid transparent;background:transparent;color:#514d43;border-radius:10px;box-shadow:none;font-weight:650}
    [data-testid="stSidebar"] [data-testid="stButton"]>button[kind="primary"]{background:#b95e3e;color:#fff;border-color:#b95e3e}
    [data-testid="stSidebar"] [data-testid="stButton"]>button:hover{background:#f6dfd3;border-color:#e8c6b6;color:#8f452f}
    .brand-lockup{display:flex;align-items:center;gap:11px;margin:.5rem 0 1rem}
    .brand-symbol{background:#292820;color:#f7f4ec;box-shadow:none;border-radius:12px}
    .brand-word{color:#292820;letter-spacing:.14em}
    .brand-caption{color:#8b6a59}
    .stButton>button[kind="primary"],.stButton>button[kind="primary"] p{background:#b95e3e;border-color:#b95e3e;color:#fff!important}
    .stButton>button[kind="primary"]:hover{background:#98482f}
    .hero{background:linear-gradient(115deg,#292820,#514b3e 65%,#9c624a);box-shadow:0 16px 34px #5143321c}
    .hero .eyebrow{color:#e8b9a4}
    .hero-panel{background:#ffffff18;border-color:#ffffff38}
    .eyebrow{color:#a65338}
    .job-chip{background:#f5e7df;color:#934b35}
    .score-number,.readiness-score{color:#a65338}
    @media(max-width:850px){.hero-grid{grid-template-columns:1fr;gap:20px}}@media(max-width:760px){section.main>div.block-container{padding:1rem .85rem 3rem}.topbar-promise{display:none}.brand-symbol{width:39px;height:39px}.brand-word{font-size:19px}.hero{padding:1.55rem 1.3rem;border-radius:21px}.hero-title{font-size:2.2rem}.st-key-workspace_nav{overflow-x:auto;flex-wrap:nowrap;scrollbar-width:none}.st-key-workspace_nav .stButton>button{padding:.48rem .7rem;font-size:.78rem}[data-testid="stMetric"]{min-height:88px;padding:12px}[data-testid="stMetricValue"]{font-size:1.5rem!important}}
    
    /* ELARIS approved top navigation and accessible selection states */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display:none !important; }
    .topbar-divider { height:1px; background:#e5ded2; margin:8px 0 28px; }
    .brand-lockup { display:flex; align-items:center; gap:11px; margin:0; }
    .brand-symbol { background:#292820 !important; color:#f7f4ec !important; }
    .brand-word { color:#292820 !important; }
    .brand-caption { color:#8b6a59 !important; }
    div[class*="st-key-nav_"] button { min-height:42px; border-radius:999px !important; padding:.45rem .7rem !important; font-size:.82rem !important; white-space:nowrap; }
    div[class*="st-key-nav_"] button[kind="primary"] { background:#292820 !important; border-color:#292820 !important; color:#fff !important; }
    div[class*="st-key-nav_"] button:not([kind="primary"]) { background:transparent !important; border-color:transparent !important; color:#514d43 !important; }
    div[class*="st-key-nav_"] button:not([kind="primary"]):hover { background:#eee8dc !important; border-color:#d8cfc0 !important; color:#292820 !important; }
    [data-baseweb="tag"] { background:#292820 !important; border:1px solid #292820 !important; }
    [data-baseweb="tag"] *, [data-baseweb="tag"] span { color:#fff !important; fill:#fff !important; }
    [role="option"][aria-selected="true"], li[aria-selected="true"] { background:#292820 !important; color:#fff !important; }
    [role="option"][aria-selected="true"] *, li[aria-selected="true"] * { color:#fff !important; }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div { color:#292820 !important; background:#fff !important; }
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div { background:#fff !important; }
    [data-testid="stMultiSelect"] input, [data-testid="stSelectbox"] input { color:#292820 !important; }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea { color:#292820 !important; }
    [data-testid="stTextInput"] input::placeholder, [data-testid="stTextArea"] textarea::placeholder { color:#918b80 !important; opacity:1 !important; }
    @media(max-width:1050px) {
      div[class*="st-key-nav_"] button { font-size:.72rem !important; padding:.35rem .4rem !important; }
    }

    
    /* ELARIS viewport, navigation and form polish */
    [data-testid="stAppViewContainer"] .main .block-container,
    section.main > div.block-container {
      max-width:1500px !important; padding-top:.8rem !important; padding-bottom:2.25rem !important;
    }
    ::selection { background:#292820; color:#fffdfa; }
    .stApp button { user-select:none; }
    div[class*="st-key-nav_"] button {
      min-height:40px !important; border-radius:999px !important; padding:.4rem .55rem !important;
      font-size:.8rem !important; box-shadow:none !important; outline:none !important;
    }
    div[class*="st-key-nav_"] button[kind="primary"] {
      background:#292820 !important; border-color:#292820 !important; color:#fffdfa !important;
    }
    div[class*="st-key-nav_"] button:not([kind="primary"]) {
      background:transparent !important; border-color:transparent !important; color:#514d43 !important;
    }
    div[class*="st-key-nav_"] button:not([kind="primary"]):hover {
      background:#eee8dc !important; color:#292820 !important;
    }
    div[class*="st-key-nav_"] button:focus,
    div[class*="st-key-nav_"] button:focus-visible {
      outline:2px solid #a65338 !important; outline-offset:2px !important; box-shadow:none !important;
    }
    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display:none !important; }
    [data-baseweb="tag"] { background:#292820 !important; border:1px solid #292820 !important; }
    [data-baseweb="tag"] *, [data-baseweb="tag"] span { color:#fff !important; fill:#fff !important; }
    [role="option"][aria-selected="true"], li[aria-selected="true"] { background:#292820 !important; color:#fff !important; }
    [role="option"][aria-selected="true"] *, li[aria-selected="true"] * { color:#fff !important; }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div { background:#fffdfa !important; }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] input, [data-testid="stMultiSelect"] input { color:#292820 !important; }
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder { color:#918b80 !important; opacity:1 !important; }
    [data-testid="stMetric"] { background:#fffdfa !important; border:1px solid #e7e0d5 !important; box-shadow:0 5px 18px rgba(41,40,32,.045) !important; }
    [data-testid="stMetricLabel"] { color:#777166 !important; }
    [data-testid="stMetricValue"] { color:#292820 !important; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:#fffdfa !important; border-color:#e7e0d5 !important; box-shadow:0 5px 18px rgba(41,40,32,.045) !important; }
    .section-intro { color:#716b61 !important; }
    .eyebrow { color:#a65338 !important; }
    .opportunity-title,.result-count,h1,h2,h3 { color:#292820 !important; }
    .score-number,.readiness-score { color:#a65338 !important; }
    .job-chip { background:#f5e7df !important; color:#934b35 !important; }
    .readiness-panel { background:#fbf7ef !important; border-color:#e7ded0 !important; }
    [data-testid="stExpander"] { border-color:#e7e0d5 !important; background:#fffdfa !important; }
    .stButton>button:not([kind="primary"]),.stLinkButton>a { color:#39372f !important; border-color:#ddd5c8 !important; }
    .stButton>button:not([kind="primary"]):hover,.stLinkButton>a:hover { color:#a65338 !important; border-color:#b95e3e !important; }
    @media(max-width:1050px) {
      div[class*="st-key-nav_"] button { font-size:.72rem !important; padding:.35rem .4rem !important; }
    }
    @media(max-width:760px) {
      [data-testid="stAppViewContainer"] .main .block-container { padding:.65rem .85rem 2rem !important; }
      .topbar-promise { display:none; }
      .st-key-workspace_nav { overflow-x:auto; flex-wrap:nowrap; scrollbar-width:none; }
      .st-key-workspace_nav .stButton>button { padding:.48rem .7rem; font-size:.78rem; }
      .hero { padding:1.55rem 1.3rem; border-radius:21px; }
      .hero-title { font-size:2.2rem; }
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
            st.markdown(f'<div style="color:#817b95;font-size:.82rem;font-weight:650">{safe(item.get("organization"))} · {safe(item.get("opportunity_type"))}</div><div class="opportunity-title">{safe(item.get("title"), "Untitled opportunity")}</div>', unsafe_allow_html=True)
        with score_col:
            score = item.get("fit_score")
            st.markdown(f'<div class="score-number">{safe(score, "—")}{"/100" if score is not None else ""}</div><div class="kicker">Search match</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="color:#817b95;font-size:.78rem;line-height:1.8">{safe(item.get("location"))} · {safe(item.get("work_mode"))} · {safe(item.get("duration"))} · {safe(item.get("compensation"))}</div>{chips}', unsafe_allow_html=True)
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
    diag_left, diag_right = st.columns(2)
    with diag_left:
        if st.button("Test Groq connection", use_container_width=True, disabled="GROQ_API_KEY" in missing):
            try:
                st.success(check_groq_connection())
            except Exception as exc:
                st.error(str(exc))
    with diag_right:
        if st.button("Test Olostep connection", use_container_width=True, disabled="OLOSTEP_API_KEY" in missing):
            st.caption("Uses one search request (5 credits).")
            try:
                st.success(check_olostep_connection())
            except Exception as exc:
                st.error(str(exc))
st.markdown('<div class="topbar-divider"></div>', unsafe_allow_html=True)
page = {"My Profile": "My profile"}.get(current_page, current_page)

saved_items = get_saved_opportunities()
profile = current_profile()

# ---------- Overview ----------
if page == "Overview":
    greeting_name=profile.get("name","").strip()
    greeting=f", {escape(greeting_name)}" if greeting_name else ""
    st.markdown(f"""<div class="hero"><div class="hero-grid"><div><div class="eyebrow">A clearer way to find your next opportunity</div><div class="hero-title">Find the right opportunity{greeting}.</div><div class="hero-copy">Explore internships and early-career roles, see what each one asks for, and understand how your profile lines up before you apply.</div></div><div class="hero-panel"><div class="hero-panel-title">Your journey, kept simple</div><div class="hero-step"><span class="hero-step-num">01</span><div><strong>Discover</strong><small>Browse relevant listings</small></div></div><div class="hero-step"><span class="hero-step-num">02</span><div><strong>Understand your match</strong><small>See strengths and gaps with AI</small></div></div><div class="hero-step"><span class="hero-step-num">03</span><div><strong>Save & track</strong><small>Keep promising roles in one place</small></div></div></div></div></div>""",unsafe_allow_html=True)
    active_apps=sum(1 for x in saved_items if x.get("status") in ["Applied","Assessment","Interview"])
    interviews=sum(1 for x in saved_items if x.get("status")=="Interview")
    metrics=st.columns(3);metrics[0].metric("Saved opportunities",len(saved_items));metrics[1].metric("Applications in progress",active_apps);metrics[2].metric("Interviews",interviews)
    st.markdown("### Start exploring")
    left,right=st.columns([1.2,1])
    with left:
        with st.container(border=True):
            st.markdown('<div class="eyebrow">DISCOVER</div><h3>Find opportunities that fit your direction</h3><p>Search internships, entry-level roles and student programmes with clear filters and source links.</p>',unsafe_allow_html=True)
            if st.button("Explore opportunities →",key="overview_discover",type="primary",use_container_width=True):
                st.session_state["main_page"]="Discover";st.session_state["main_nav"]="Discover";st.rerun()
    with right:
        with st.container(border=True):
            st.markdown('<div class="eyebrow">AI READINESS</div><h3>Know where you stand</h3><p>Compare your profile with a specific listing. See matching requirements, gaps and unknowns — without a false promise of selection.</p>',unsafe_allow_html=True)
            if st.button("Complete my profile →",key="overview_profile",use_container_width=True):
                st.session_state["main_page"]="My Profile";st.session_state["main_nav"]="My Profile";st.rerun()
    if saved_items:
        st.markdown("### Recently saved")
        for item in saved_items[:3]: render_opportunity(item,f"overview_{item['id']}")
    else: st.caption("Your saved listings will appear here when you find an opportunity worth keeping.")

# ---------- Discover ----------
elif page == "Discover":
    st.markdown('<div class="eyebrow">DISCOVER OPPORTUNITIES</div>', unsafe_allow_html=True)
    st.title("Find a role that feels right.")
    st.markdown('<div class="section-intro">Explore internships, entry-level jobs and student programmes. Set the details that matter, then review real listings from their original sources.</div>', unsafe_allow_html=True)

    with st.container(border=True):
        filter_heading, filter_note = st.columns([1.5, 1], vertical_alignment="center")
        with filter_heading:
            st.markdown("### Refine your search")
        with filter_note:
            st.caption("Start with a few filters. Add more only when you need them.")

        row_one = st.columns(3, gap="large")
        with row_one[0]:
            category = st.multiselect("Opportunity type", ["Internship", "Full-time job", "Part-time job", "Student programme", "Research programme", "Fellowship", "Graduate trainee", "Training programme"], default=["Internship"], key="discover_category")
        with row_one[1]:
            country = st.selectbox("Country", ["India", "United States", "United Kingdom", "Canada", "Australia", "Singapore", "Any country"], index=0, key="discover_country")
        with row_one[2]:
            india_states = ["Any state / UT", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry", "Other"]
            state_options = india_states if country == "India" else ["Any state / region", "Other / enter manually"]
            state = st.selectbox("State / region", state_options, key="discover_state")

        row_two = st.columns(3, gap="large")
        with row_two[0]:
            custom_state = st.text_input("Enter state / region", key="discover_custom_state", placeholder="Type a state or region") if state == "Other" or state == "Other / enter manually" else ""
            cities_by_state = {
                "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi"],
                "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik"],
                "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai"],
                "Telangana": ["Hyderabad", "Warangal"],
                "Kerala": ["Kochi", "Thiruvananthapuram", "Kozhikode"],
                "Delhi": ["New Delhi"],
                "Gujarat": ["Ahmedabad", "Surat", "Vadodara"],
                "West Bengal": ["Kolkata", "Howrah"],
                "Rajasthan": ["Jaipur", "Udaipur", "Jodhpur"],
                "Uttar Pradesh": ["Noida", "Lucknow", "Kanpur"],
            }
            city_options = ["Any city"] + cities_by_state.get(state, []) + ["Other"] if country == "India" else ["Any city", "Other / enter manually"]
            city = st.selectbox("City", city_options, key="discover_city")
            custom_city = st.text_input("Enter city", key="discover_custom_city", placeholder="Type a city") if city == "Other" or city == "Other / enter manually" else ""
        with row_two[1]:
            experience = st.multiselect("Experience level", ["No prior experience", "Student", "Fresher / Graduate", "0–1 years", "1–2 years", "2–3 years"], default=["No prior experience", "Student"], key="discover_experience")
        with row_two[2]:
            work_mode = st.multiselect("Work mode", ["Remote", "Hybrid", "On-site"], default=profile.get("work_mode", ["Remote"]), key="discover_work_mode")

        row_three = st.columns(3, gap="large")
        with row_three[0]:
            domain = st.multiselect("Domain", ["Data Science", "Data Analytics", "AI / ML", "Software Development", "Web Development", "Cybersecurity", "Cloud", "Business / Finance", "Design", "Research", "Marketing", "Other"], default=[], key="discover_domain")
        with row_three[1]:
            compensation = st.selectbox("Compensation", ["Any", "Paid / stipend", "Unpaid", "Minimum stipend / salary"], key="discover_compensation")
            minimum_pay = st.text_input("Minimum stipend / salary", placeholder="Optional · e.g. ₹5,000 per month", key="discover_min_pay")
        with row_three[2]:
            duration = st.multiselect("Duration", ["Less than 1 month", "1–3 months", "3–6 months", "6–12 months", "Ongoing / not specified"], default=[], key="discover_duration")
            hours = st.selectbox("Working hours", ["Any", "Flexible", "Part-time", "Full-time", "Under 20 hours / week", "20–30 hours / week"], key="discover_hours")

        eligibility = st.multiselect("Eligibility", ["1st-year students", "2nd-year students", "3rd-year students", "Final-year students", "Recent graduates", "Open to all"], default=[], key="discover_eligibility")
        request = st.text_area("Anything else we should consider?", value=st.session_state.get("last_request", ""), height=85, placeholder="Optional: certificate, LOR, flexible hours, preferred organisations, specific eligibility details...", key="discover_request")
        st.caption("Filters alone are enough to search. Always confirm eligibility and deadlines on the original listing.")
        search_col, _ = st.columns([1, 2.2])
        with search_col:
            search_clicked = st.button("✦  Search opportunities", type="primary", use_container_width=True)

    if search_clicked:
        if missing_api_keys():
            st.error("Search needs both Groq and Olostep API keys. Your saved listings remain available.")
        else:
            filter_context = f"Structured filters: opportunity_types={', '.join(category) or 'Any'}; country={country}; state={custom_state or state}; city={custom_city or city}; experience={', '.join(experience) or 'Any'}; work_mode={', '.join(work_mode) or 'Any'}; domains={', '.join(domain) or 'Any'}; compensation={compensation}; minimum_pay={minimum_pay or 'Any'}; duration={', '.join(duration) or 'Any'}; working_hours={hours}; eligibility={', '.join(eligibility) or 'Any'}; target_role={profile.get('target_role', 'Not specified')}; interests={', '.join(profile.get('interests', [])) or 'Not specified'}."
            enriched = f"{filter_context}\nAdditional user requirements: {request.strip() or 'None supplied.'}\nRespect the structured filters. Exclude hackathons, general competitions, general scholarships and senior roles."
            try:
                with st.spinner("Finding live listings, checking source pages and preparing a concise AI match review..."):
                    result = run_research(enriched)
                st.session_state["last_result"] = result
                st.session_state["last_request"] = request.strip()
                st.rerun()
            except Exception as exc:
                st.error(f"Research could not be completed: {exc}")

    result = st.session_state.get("last_result")
    if result:
        st.markdown("---")
        result_items = result.get("opportunities", [])
        sort_order = st.selectbox("Sort listings", ["Best fit first", "Deadline first", "As found"], key="discover_sort")
        if sort_order == "Best fit first":
            result_items = sorted(result_items, key=lambda x: x.get("fit_score") if isinstance(x.get("fit_score"), (int, float)) else -1, reverse=True)
        elif sort_order == "Deadline first":
            result_items = sorted(result_items, key=lambda x: str(x.get("deadline") or "zzzz"))
        st.markdown(f'<div class="result-count">{len(result_items)} <span style="font-size:1rem;font-weight:600;color:#827c98">opportunities found</span></div>', unsafe_allow_html=True)
        st.caption("Unknown details are shown as unknown, not guessed. Review original sources before applying.")
        with st.expander("Research activity"):
            plan = result.get("plan", {})
            st.write(plan.get("summary", "Search plan"))
            for query in plan.get("search_queries", []):
                st.markdown(f"- {query}")
            for event in result.get("activity", []):
                st.write("· " + str(event))
        for idx, item in enumerate(result_items):
            render_opportunity(item, f"result_{idx}", show_save=True)
        if not result_items:
            st.info("No matching listings were returned. Try broadening one or two filters.")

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
                        opportunity=scrape_opportunity_url(opportunity_url.strip())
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
            st.error("ELARIS AI needs a Groq API key. Opportunity searches also require Olostep.")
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
