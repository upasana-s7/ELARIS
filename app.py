"""ELARIS — discover opportunities, prepare with purpose, and track progress."""

from datetime import date, datetime
from html import escape

import streamlit as st

from config import missing_api_keys, GEMINI_MODEL
from agent.gemini_client import check_gemini_connection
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


st.set_page_config(
    page_title="ELARIS | Career Opportunity Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)
initialize_database()

# ---------- Product language and design ----------
# Navigation follows the user's journey rather than the order in which pages were built.
NAV = ["Overview", "Discover", "Career Companion", "My Opportunities", "My Profile"]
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
    :root{--ink:#17243a;--muted:#718096;--paper:#f6f7f9;--line:#e5e9f0;--blue:#315ee8;--blue-soft:#edf1ff}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
    .stApp{color:var(--ink);background:radial-gradient(ellipse at 8% 0%,rgba(219,231,255,.42),transparent 34rem),radial-gradient(ellipse at 96% 10%,rgba(221,244,237,.32),transparent 28rem),var(--paper)}
    [data-testid="stHeader"]{height:3.5rem;background:transparent}[data-testid="stToolbar"]{background:transparent}
    section.main>div.block-container{max-width:1320px;padding:4.45rem clamp(1rem,3vw,2.5rem) 4rem}
    h1,h2,h3{font-family:'Manrope',sans-serif!important;color:var(--ink)!important;letter-spacing:-.04em!important}
    h1{font-size:clamp(2rem,3vw,2.65rem)!important;font-weight:800!important;line-height:1.12!important}
    h2{font-size:1.65rem!important;font-weight:750!important}h3{font-size:1.12rem!important;font-weight:700!important}
    p,label,li{color:#46546a}
    .topbar-brand{box-sizing:border-box;width:100%;min-height:82px;display:flex;align-items:center;gap:13px;padding:15px 20px;margin:0 0 15px;border:1px solid #e5eaf2;border-radius:18px;background:rgba(255,255,255,.9);box-shadow:0 5px 22px rgba(26,43,72,.045);position:relative;z-index:1}
    .brand-symbol{width:46px;height:46px;flex:0 0 46px;display:flex;align-items:center;justify-content:center;border-radius:15px;background:linear-gradient(145deg,#2448c8,#7188f2);color:#fff;font-size:23px;font-weight:800;box-shadow:0 7px 18px rgba(49,94,232,.2)}
    .brand-word{font-family:'Manrope',sans-serif;font-size:21px;line-height:1.1;font-weight:800;letter-spacing:.17em;color:var(--ink)}
    .brand-caption{color:#8390a2;font-size:9px;letter-spacing:.15em;text-transform:uppercase;margin-top:5px}
    .topbar-divider{width:1px;height:36px;flex:0 0 1px;background:var(--line);margin:0 5px 0 12px}
    .topbar-promise{min-width:0;color:#65748b;font-size:.84rem;line-height:1.45}
    .st-key-workspace_nav{display:flex;gap:7px;align-items:center;flex-wrap:wrap;padding:8px;margin:0 0 24px;border:1px solid #e5eaf2;border-radius:15px;background:rgba(255,255,255,.92);box-shadow:0 4px 16px rgba(26,43,72,.035)}
    .st-key-workspace_nav [data-testid="stButton"]{margin:0}
    .st-key-workspace_nav .stButton>button{min-height:42px;padding:.55rem 1rem;border:1px solid transparent;border-radius:10px;background:transparent;color:#526078;font-weight:650;white-space:nowrap;box-shadow:none}
    .st-key-workspace_nav .stButton>button:hover{background:#f5f7fc;border-color:#e8edf5;color:var(--blue)}
    .st-key-workspace_nav .stButton>button[kind="primary"]{background:var(--blue-soft);border-color:#dbe3ff;color:#3154c9;box-shadow:none}
    .eyebrow{color:var(--blue);font-size:.7rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;margin-bottom:7px}
    .section-intro{color:#6d7b8e;max-width:780px;line-height:1.65;margin-top:-.2rem;margin-bottom:1.25rem}
    .hero{color:#fff;border:0;border-radius:25px;padding:2.3rem 2.4rem;margin:0 0 1.4rem;background:radial-gradient(circle at 84% 18%,rgba(128,151,255,.3),transparent 16rem),linear-gradient(115deg,#14264a 0%,#203c78 58%,#3154a6 100%);box-shadow:0 18px 42px rgba(24,45,91,.15)}
    .hero-grid{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(240px,.8fr);gap:34px;align-items:center}
    .hero-inner,.hero-journey{min-width:0}.hero .eyebrow{color:#aebfff;letter-spacing:.18em}
    .hero-title{color:#fff;font-family:'Manrope',sans-serif;font-size:clamp(2.2rem,4.2vw,3.35rem);font-weight:800;line-height:1.08;letter-spacing:-.055em;max-width:660px;margin:.55rem 0 .8rem}
    .hero-copy{color:#d1dbef;font-size:1rem;line-height:1.75;max-width:650px}
    .hero-journey{padding:19px;border-radius:18px;background:rgba(255,255,255,.095);border:1px solid rgba(255,255,255,.17)}
    .hero-journey-title{color:#fff;font-weight:750;font-size:.9rem;margin-bottom:13px}
    .hero-stage{display:flex;align-items:center;gap:11px;padding:9px 0;border-top:1px solid rgba(255,255,255,.12)}
    .hero-stage:first-of-type{border-top:0}.hero-stage-num{display:flex;align-items:center;justify-content:center;width:29px;height:29px;flex:0 0 29px;border-radius:9px;background:rgba(255,255,255,.13);color:#fff;font-size:.72rem;font-weight:800}
    .hero-stage strong{display:block;color:#fff;font-size:.83rem}.hero-stage small{display:block;color:#c4d0e8;font-size:.72rem;margin-top:2px}
    .tag{display:inline-block;border:1px solid rgba(255,255,255,.19);background:rgba(255,255,255,.1);color:#e4eaff;border-radius:100px;padding:6px 11px;font-size:.72rem;font-weight:700;margin:4px 5px 0 0}
    [data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:15px 17px;min-height:100px;box-shadow:0 4px 16px rgba(28,43,68,.035)}
    [data-testid="stMetricLabel"]{color:var(--muted)!important}[data-testid="stMetricValue"]{color:var(--ink)!important;font-family:'Manrope',sans-serif;font-size:1.8rem!important}
    [data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid var(--line)!important;border-radius:17px!important;box-shadow:0 4px 16px rgba(28,43,68,.035)}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"]>div>div,[data-testid="stMultiSelect"]>div>div{background:#fff!important;border:1px solid #dce2eb!important;border-radius:11px!important;color:var(--ink)!important}
    [data-testid="stTextInput"] label,[data-testid="stTextArea"] label,[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label{color:#34435a!important;font-weight:650!important}
    .stButton>button,.stLinkButton>a{min-height:2.65rem;padding:.55rem 1rem;border:1px solid #d9dfeb;border-radius:11px;background:#fff;color:#263650;font-weight:650;transition:all .16s ease}
    .stButton>button:hover,.stLinkButton>a:hover{border-color:var(--blue);color:var(--blue);transform:translateY(-1px);box-shadow:0 6px 16px rgba(28,43,68,.07)}
    .stButton>button[kind="primary"],.stButton>button[kind="primary"] p{background:var(--blue);border-color:var(--blue);color:#fff!important}
    .stButton>button[kind="primary"]:hover{background:#244ed0}
    [data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:13px}
    [data-testid="stAlert"]{border-radius:13px}.opportunity-title{font-family:'Manrope',sans-serif;font-weight:750;font-size:1.12rem;line-height:1.4;color:var(--ink)}
    .kicker{color:#8a95a5;font-size:.68rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;margin-bottom:4px}
    .score-number{font-family:'Manrope',sans-serif;font-size:1.7rem;font-weight:800;line-height:1.1;color:var(--blue)}
    hr{border-color:var(--line)}
    .st-key-workspace_nav [data-testid="stHorizontalBlock"]{display:flex;flex-wrap:nowrap!important;gap:7px;overflow-x:auto;scrollbar-width:none}
    .st-key-workspace_nav [data-testid="stHorizontalBlock"]::-webkit-scrollbar{display:none}
    .st-key-workspace_nav [data-testid="column"]{flex:1 0 132px;min-width:132px}
    @media(max-width:850px){.hero-grid{grid-template-columns:1fr;gap:20px}}
    @media(max-width:760px){section.main>div.block-container{padding:4.1rem .9rem 3rem}.topbar-brand{min-height:72px;padding:11px 13px;gap:10px;border-radius:15px}.brand-symbol{width:40px;height:40px;flex-basis:40px;border-radius:12px}.brand-word{font-size:19px}.brand-caption{font-size:8px;letter-spacing:.12em}.topbar-divider,.topbar-promise{display:none}.st-key-workspace_nav{overflow-x:auto;flex-wrap:nowrap;scrollbar-width:none}.st-key-workspace_nav::-webkit-scrollbar{display:none}.st-key-workspace_nav [data-testid="stButton"]{flex:0 0 auto}.st-key-workspace_nav .stButton>button{padding:.5rem .72rem;font-size:.78rem}.hero{padding:1.55rem 1.3rem;border-radius:19px}.hero-title{font-size:2.2rem;overflow-wrap:anywhere}[data-testid="stMetric"]{min-height:90px;padding:12px}[data-testid="stMetricValue"]{font-size:1.5rem!important}}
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
        "education": "College student",
        "field": "Computer Science / Data Science",
        "experience": "Beginner",
        "location": "India",
        "work_mode": ["Remote", "Hybrid"],
        "interests": ["Data", "Technology"],
        "target_role": "Data Analyst",
        "career_goal": "",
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
    with st.container(border=True):
        heading, fit_col = st.columns([5, 1], vertical_alignment="center")
        with heading:
            st.markdown(f'<div class="opportunity-title">{safe(item.get("title"), "Untitled opportunity")}</div>', unsafe_allow_html=True)
            st.caption(f'{safe(item.get("organization"))} · {safe(item.get("opportunity_type"))}')
        with fit_col:
            score = item.get("fit_score")
            st.markdown(f'<div class="score-number">{safe(score, "—")}{"/100" if score is not None else ""}</div><div class="kicker">Fit guidance</div>', unsafe_allow_html=True)
        meta = st.columns(4)
        for col, label, value in zip(meta, ["Deadline", "Compensation", "Location", "Verification"], [item.get("deadline"), item.get("compensation"), item.get("location"), item.get("verification_status")]):
            with col:
                st.markdown(f'<div class="kicker">{label}</div><div>{safe(value, "Not specified")}</div>', unsafe_allow_html=True)
        eligibility_col, skills_col = st.columns([1.2, 1])
        with eligibility_col:
            st.markdown("**Eligibility / experience**")
            st.write(item.get("eligibility") or "Not specified by the source.")
        with skills_col:
            st.markdown("**Required skills**")
            skills = item.get("skills") or []
            st.write(", ".join(skills) if skills else "Not specified by the source.")
        st.markdown("**Why this may fit**")
        st.write(item.get("fit_reason") or "A personalised explanation is not available for this result.")
        if item.get("unknowns"):
            st.caption("Details to confirm: " + "; ".join(item["unknowns"]))
        if item.get("source_evidence"):
            with st.expander("Review source evidence"):
                st.write(item["source_evidence"])
        actions = st.columns([1, 1] if show_save else [1])
        with actions[0]:
            if st.button("View opportunity details →", key=f"details_{key}", use_container_width=True):
                st.session_state["selected_opportunity"] = dict(item)
                st.session_state["nav_target"] = "Opportunity details"
                st.rerun()
        if show_save:
            with actions[1]:
                if st.button("＋ Save opportunity", key=f"save_{key}", type="primary", use_container_width=True):
                    try:
                        added = save_opportunity(item)
                        st.success("Opportunity saved." if added else "This opportunity is already saved.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not save this opportunity: {exc}")
        source = item.get("source_url", "")
        if source.startswith(("https://", "http://")):
            st.link_button("Open original listing ↗", source)


# ---------- Global workspace navigation ----------
profile = current_profile()
st.markdown("""<div class="topbar-brand"><div class="brand-symbol">✳</div><div><div class="brand-word">ELARIS</div><div class="brand-caption">YOUR CAREER, IN MOTION</div></div><div class="topbar-divider"></div><div class="topbar-promise">A thoughtful workspace for your next career step</div></div>""",unsafe_allow_html=True)
if "nav_target" in st.session_state:
    target = st.session_state.pop("nav_target")
    st.session_state["main_page"] = target if target in NAV or target == "Opportunity details" else st.session_state.get("main_page", "Overview")
    if target in NAV:
        st.session_state["main_nav"] = target
current_page = st.session_state.get("main_page", st.session_state.get("main_nav", "Overview"))
legacy_opportunity_pages = {"Saved opportunities", "Application tracker"}
if current_page not in NAV and current_page != "Opportunity details" and current_page not in legacy_opportunity_pages:
    current_page = "Overview"
active_nav = "Discover" if current_page == "Opportunity details" else ("My Opportunities" if current_page in legacy_opportunity_pages else current_page)
with st.container(key="workspace_nav"):
    nav_cols = st.columns(len(NAV),gap="small")
    for col, nav_item in zip(nav_cols,NAV):
        with col:
            if st.button(nav_item,key=f"nav_{nav_item}",type="primary" if active_nav == nav_item else "secondary",use_container_width=True):
                st.session_state["main_page"] = nav_item
                st.session_state["main_nav"] = nav_item
                st.rerun()
page = {"Career Companion": "Career companion", "My Profile": "My profile"}.get(current_page, current_page)
with st.sidebar:
    st.markdown('<div class="brand-row"><div class="brand-symbol">✳</div><div><div class="brand-word">ELARIS</div><div class="brand-caption">Workspace settings</div></div></div>',unsafe_allow_html=True)
    st.markdown("**Your focus**")
    st.write(profile.get("target_role","Choose a goal"))
    st.caption(profile.get("education","Add your profile")+" · "+profile.get("location",""))
    st.markdown("---")
    st.caption("ELARIS keeps you in control. It never applies or contacts employers for you.")
    with st.expander("API setup & diagnostics"):
        missing = missing_api_keys()
        if missing: st.warning("Missing configuration: "+", ".join(missing))
        st.caption(f"Configured Gemini model: {GEMINI_MODEL}")
        st.caption("Gemini check sends one small request. No API test runs automatically.")
        if st.button("Test Gemini connection",use_container_width=True,disabled="GEMINI_API_KEY" in missing):
            try: st.success(check_gemini_connection())
            except Exception as exc: st.error(str(exc))
        if st.button("Test Olostep connection",use_container_width=True,disabled="OLOSTEP_API_KEY" in missing):
            st.caption("This check uses one search request (5 credits).")
            try: st.success(check_olostep_connection())
            except Exception as exc: st.error(str(exc))


saved_items = get_saved_opportunities()
profile = current_profile()

# ---------- Overview ----------
if page == "Overview":
    greeting_name = profile.get("name","").strip()
    greeting = f", {escape(greeting_name)}" if greeting_name else ""
    st.markdown(f"""<div class="hero"><div class="hero-grid"><div class="hero-inner"><div class="eyebrow">Your career workspace</div><div class="hero-title">Make your next move{greeting} with clarity.</div><div class="hero-copy">Discover meaningful early-career opportunities, understand what they ask for, and keep your preparation organised in one place.</div><div style="margin-top:17px"><span class="tag">Discover</span><span class="tag">Prepare</span><span class="tag">Apply</span><span class="tag">Track</span></div></div><div class="hero-journey"><div class="hero-journey-title">A simple path forward</div><div class="hero-stage"><span class="hero-stage-num">01</span><div><strong>Discover</strong><small>Explore opportunities that fit your direction</small></div></div><div class="hero-stage"><span class="hero-stage-num">02</span><div><strong>Prepare</strong><small>Understand skills and plan your next steps</small></div></div><div class="hero-stage"><span class="hero-stage-num">03</span><div><strong>Move forward</strong><small>Save, apply and track at your own pace</small></div></div></div></div></div>""",unsafe_allow_html=True)
    active_apps = sum(1 for x in saved_items if x.get("status") in ["Applied","Assessment","Interview"])
    interviews = sum(1 for x in saved_items if x.get("status") == "Interview")
    metrics = st.columns(3)
    metrics[0].metric("Saved opportunities",len(saved_items))
    metrics[1].metric("Active applications",active_apps)
    metrics[2].metric("Interviews",interviews)
    st.markdown("### Pick up where you left off")
    if not get_profile():
        next_title,next_copy,next_page = "Add a few profile details","Your profile is optional, but adding your study stage, interests and career direction helps personalise discovery.","My Profile"
    elif not saved_items:
        next_title,next_copy,next_page = "Find your first opportunity","Explore internships, fresher roles, student programmes or credible career-development programmes.","Discover"
    elif active_apps:
        next_title,next_copy,next_page = "Review your application progress","Check upcoming interview dates and update your next actions.","My Opportunities"
    else:
        next_title,next_copy,next_page = "Review your saved opportunities","Revisit eligibility, confirm details with the source and decide what to prepare for next.","My Opportunities"
    with st.container(border=True):
        st.markdown(f"**{next_title}**")
        st.write(next_copy)
        c1,c2 = st.columns(2)
        with c1:
            if st.button("Continue →",key="overview_continue",type="primary",use_container_width=True):
                st.session_state["main_page"]=next_page;st.session_state["main_nav"]=next_page;st.rerun()
        with c2:
            if st.button("Explore opportunities",key="overview_explore",use_container_width=True):
                st.session_state["main_page"]="Discover";st.session_state["main_nav"]="Discover";st.rerun()
    if saved_items:
        st.markdown("### Recently saved")
        for item in saved_items[:3]: render_opportunity(item,f"overview_{item['id']}")


# ---------- Discover ----------
elif page == "Discover":
    st.markdown('<div class="eyebrow">Explore · Discover</div>',unsafe_allow_html=True)
    st.title("Find opportunities worth pursuing.")
    st.markdown('<div class="section-intro">Search internships, entry-level roles, student programmes and credible career-development opportunities for students, freshers and early-career professionals.</div>',unsafe_allow_html=True)
    filters = st.columns(5)
    with filters[0]: category=st.selectbox("Opportunity type",CATEGORIES,key="discover_category")
    with filters[1]: location=st.selectbox("Location",["India","Remote / Anywhere","International","Bengaluru","Other"],key="discover_location")
    with filters[2]: experience=st.selectbox("Experience",["Beginner / No experience","Student","Fresher","0–3 years"],key="discover_experience")
    with filters[3]: work_mode=st.multiselect("Work mode",["Remote","Hybrid","On-site"],default=profile.get("work_mode",["Remote"]),key="discover_work_mode")
    with filters[4]: compensation=st.selectbox("Compensation",["Any","Paid only","Unpaid is okay"],key="discover_compensation")
    default_brief=st.session_state.get("last_request",f"Find {category.lower()} for a {profile.get('education','college student')} interested in {profile.get('target_role','career opportunities')}, located in {location}. Experience: {experience}. Work mode: {', '.join(work_mode) or 'Any'}. Compensation: {compensation}.")
    request=st.text_area("Describe the opportunity you want",value=default_brief,height=95,placeholder="Example: Find beginner-friendly remote data analyst internships in India that accept second-year students.",key="discover_request")
    search_col,note_col=st.columns([1,2])
    with search_col: search_clicked=st.button("Search opportunities →",type="primary",use_container_width=True)
    with note_col: st.caption("Research runs when you search. Nothing is saved until you choose to save it.")
    if search_clicked:
        if not request.strip(): st.warning("Add a short search description first.")
        elif missing_api_keys(): st.error("Search needs the Gemini and Olostep API keys. The rest of your workspace remains available.")
        else:
            filter_context=(f"Structured filters selected by the user: category={category}; location={location}; experience={experience}; work_mode={', '.join(work_mode) if work_mode else 'Any'}; compensation={compensation}; target career={profile.get('target_role','Not specified')}; interests={', '.join(profile.get('interests',[])) or 'Not specified'}.")
            enriched=f"{request.strip()}\n{filter_context}\nExclude hackathons, general competitions, general scholarships and senior roles. Respect the structured filters as constraints; do not silently ignore them."
            try:
                with st.spinner("ELARIS is researching listings and reviewing source evidence..."): result=run_research(enriched)
                st.session_state["last_result"]=result
                st.session_state["last_request"]=request.strip()
                st.session_state["last_search_filters"]={"category":category,"location":location,"experience":experience,"work_mode":work_mode,"compensation":compensation}
                st.rerun()
            except Exception as exc: st.error(f"Research could not be completed: {exc}")
    result=st.session_state.get("last_result")
    if result:
        st.markdown("---")
        result_items=result.get("opportunities",[])
        st.markdown("### Research results")
        sort_order=st.selectbox("Sort results",["Best fit first","Deadline first","As found"],key="discover_sort")
        if sort_order=="Best fit first": result_items=sorted(result_items,key=lambda x:x.get("fit_score") if isinstance(x.get("fit_score"),(int,float)) else -1,reverse=True)
        elif sort_order=="Deadline first": result_items=sorted(result_items,key=lambda x:str(x.get("deadline") or "zzzz"))
        st.caption(f"{len(result_items)} opportunity record(s) returned. Missing details remain marked as not specified; confirm requirements with the original source.")
        with st.expander("View research plan and activity"):
            plan=result.get("plan",{});st.write(plan.get("summary","Search plan"))
            for query in plan.get("search_queries",[]): st.markdown(f"- {query}")
            for event in result.get("activity",[]): st.write("· "+str(event))
        for idx,item in enumerate(result_items): render_opportunity(item,f"result_{idx}",show_save=True)
        if not result_items: st.info("No matching opportunities were returned. Try broadening your location, experience level or search terms.")


# ---------- Opportunity details ----------
elif page == "Opportunity details":
    item=st.session_state.get("selected_opportunity")
    back_col,_=st.columns([1,4])
    with back_col:
        if st.button("← Back to Discover",use_container_width=True):
            st.session_state["main_page"]="Discover";st.session_state["main_nav"]="Discover";st.rerun()
    if not item:
        st.title("Opportunity details")
        st.info("Choose an opportunity from Discover or your shortlist to see its full details.")
    else:
        st.markdown('<div class="eyebrow">Opportunity review</div>',unsafe_allow_html=True)
        st.title(item.get("title") or "Opportunity details")
        st.markdown(f"**{item.get('organization') or 'Organisation not specified'}** · {item.get('opportunity_type') or 'Type not specified'}")
        source=item.get("source_url","")
        if source.startswith(("https://","http://")): st.link_button("Open original opportunity source ↗",source)
        st.markdown("---")
        metrics=st.columns(4)
        metrics[0].metric("Deadline",item.get("deadline") or "Not specified")
        metrics[1].metric("Compensation",item.get("compensation") or "Not specified")
        metrics[2].metric("Location",item.get("location") or "Not specified")
        metrics[3].metric("Verification",item.get("verification_status") or "Not specified")
        left,right=st.columns([1.15,1])
        with left:
            st.markdown("### Eligibility and experience");st.write(item.get("eligibility") or "Not specified by the source.")
            st.markdown("### Required skills");skills=item.get("skills") or [];st.write(", ".join(skills) if skills else "Not specified by the source.")
        with right:
            st.markdown("### Why this may fit");st.write(item.get("fit_reason") or "No personalised match explanation is available.")
            score=item.get("fit_score");st.metric("Profile fit",f"{score}/100" if score is not None else "Not assessed")
            st.caption("Guidance based on available opportunity and profile information; not a hiring prediction.")
        if item.get("unknowns"): st.warning("Details to verify with the original source: "+"; ".join(item["unknowns"]))
        if item.get("source_evidence"):
            with st.expander("Source evidence and verification notes"): st.write(item["source_evidence"])
        st.markdown("---");st.markdown("### Decide your next step")
        left_action,right_action=st.columns(2)
        with left_action:
            if item.get("id"): st.success(f"Saved in your opportunities · Current status: {item.get('status','Saved')}")
            elif st.button("Save opportunity",type="primary",use_container_width=True):
                try:
                    added=save_opportunity(item)
                    saved_match=next((saved for saved in get_saved_opportunities() if saved.get("source_url")==item.get("source_url")),None)
                    if saved_match: st.session_state["selected_opportunity"]=saved_match
                    st.success("Opportunity saved." if added else "This opportunity is already saved.");st.rerun()
                except Exception as exc: st.error(f"Could not save this opportunity: {exc}")
        with right_action:
            if item.get("id"):
                if st.button("Open My Opportunities →",use_container_width=True):
                    st.session_state["main_page"]="My Opportunities";st.session_state["main_nav"]="My Opportunities";st.rerun()
            elif st.button("Save and start preparing →",use_container_width=True):
                try:
                    save_opportunity(item)
                    saved_match=next((saved for saved in get_saved_opportunities() if saved.get("source_url")==item.get("source_url")),None)
                    if saved_match:
                        update_opportunity_tracking(saved_match["id"],status="Interested",application_date=saved_match.get("application_date") or "",interview_date=saved_match.get("interview_date") or "",next_action=saved_match.get("next_action") or "",notes=saved_match.get("notes") or "",resume_version=saved_match.get("resume_version") or "")
                    st.session_state["main_page"]="My Opportunities";st.session_state["main_nav"]="My Opportunities";st.rerun()
                except Exception as exc: st.error(f"Could not add this opportunity to your tracker: {exc}")


# ---------- Saved opportunities ----------
elif page == "My Opportunities":
    st.markdown('<div class="eyebrow">Your workspace</div>',unsafe_allow_html=True)
    st.title("My Opportunities")
    st.markdown('<div class="section-intro">Your saved shortlist and application tracker will come together here in the next review cycle. Your existing saved records remain in the database.</div>',unsafe_allow_html=True)
    st.info("The combined shortlist and application workspace is planned for the next review cycle. Your current saved records and tracker remain available below.")
    st.caption(f"{len(saved_items)} opportunity record(s) currently saved.")
    shortlist_col, tracker_col = st.columns(2)
    with shortlist_col:
        if st.button("Open saved shortlist →", use_container_width=True):
            st.session_state["main_page"] = "Saved opportunities"
            st.rerun()
    with tracker_col:
        if st.button("Open application tracker →", use_container_width=True):
            st.session_state["main_page"] = "Application tracker"
            st.rerun()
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

# ---------- Career companion ----------
elif page == "Career companion":
    st.markdown('<div class="eyebrow">02 / Prepare</div>', unsafe_allow_html=True)
    st.title("Build the skills behind your next step.")
    st.markdown('<div class="section-intro">Career Companion compares your self-reported skills with a target role, highlights development areas and suggests a practical learning sequence. It is guidance, not a hiring verdict.</div>', unsafe_allow_html=True)
    target = st.selectbox("Your target career", list(ROLE_SKILLS.keys()), index=list(ROLE_SKILLS.keys()).index(profile.get("target_role", "Data Analyst")) if profile.get("target_role") in ROLE_SKILLS else 0)
    required = ROLE_SKILLS[target]
    skill_values = profile.get("skills", {})
    st.markdown("### How comfortable are you with these skills?")
    st.caption("Be honest. These ratings are self-assessments, not test results. You can update them as you learn.")
    ratings = {}
    cols = st.columns(2)
    for idx, skill in enumerate(required):
        with cols[idx % 2]:
            existing = skill_values.get(skill, "Not started")
            ratings[skill] = st.select_slider(
                skill,
                options=LEVELS,
                value=existing if existing in LEVELS else "Not started",
                key=f"career_skill_{target}_{skill}",
            )
    if st.button("Assess my readiness", type="primary"):
        profile["target_role"] = target
        profile["skills"] = {**skill_values, **ratings}
        save_profile(profile)
        st.session_state["career_assessed"] = {"target": target, "ratings": ratings}
        st.rerun()
    assessed = st.session_state.get("career_assessed")
    if assessed and assessed.get("target") == target:
        rating_map = assessed["ratings"]
        points = {level: i for i, level in enumerate(LEVELS)}
        average = sum(points.get(v, 0) for v in rating_map.values()) / max(1, len(rating_map))
        readiness = round(average / 4 * 100)
        st.markdown("---")
        st.markdown("### Your development snapshot")
        score_col, insight_col = st.columns([1, 2])
        with score_col:
            st.metric("Self-reported skill progress", f"{readiness}%")
            st.caption("An indicative summary of your selected skill levels — not a job-readiness guarantee.")
        with insight_col:
            low = [s for s, v in rating_map.items() if points.get(v, 0) <= 1]
            mid = [s for s, v in rating_map.items() if points.get(v, 0) == 2]
            strong = [s for s, v in rating_map.items() if points.get(v, 0) >= 3]
            if low:
                st.warning("Give these skills more attention: " + ", ".join(low) + ".")
            if mid:
                st.info("Continue practising: " + ", ".join(mid) + ".")
            if strong:
                st.success("Current strengths: " + ", ".join(strong) + ".")
        st.markdown("### A practical next-step plan")
        if low:
            st.write("**Start here**")
            for skill in low:
                st.markdown(f"- Build the fundamentals of **{skill}**. Use a beginner course, then complete small exercises.")
        if mid:
            st.write("**Strengthen next**")
            for skill in mid:
                st.markdown(f"- Practise **{skill}** through realistic tasks and one small project.")
        if strong:
            st.write("**Put your strengths to work**")
            for skill in strong:
                st.markdown(f"- Demonstrate **{skill}** in a portfolio project and practise explaining your decisions.")
        st.info("You do not need to master every listed skill before applying. Check each opportunity's essential requirements separately; keep building the rest alongside your search.")
    else:
        st.info("Choose your target role and rate your current skills to receive a personalised development snapshot.")

    st.markdown("---")
    st.markdown("### How ELARIS will help you prepare")
    prep_a, prep_b, prep_c = st.columns(3)
    prep_a.markdown("**Skill gap analysis**\n\nCompare your skills with requirements from a specific opportunity.")
    prep_b.markdown("**Learning roadmap**\n\nTurn development areas into achievable weekly milestones.")
    prep_c.markdown("**Application preparation**\n\nPlan resume improvements, portfolio projects and interview practice.")

# ---------- My profile ----------
elif page == "My profile":
    st.markdown('<div class="eyebrow">Personalise your workspace · Step 1</div>', unsafe_allow_html=True)
    st.title("Build your career profile.")
    st.markdown('<div class="section-intro">Tell ELARIS where you are now and what you want to work towards. Your profile is saved locally and reused across Discover, the dashboard and Career Companion. You can change it any time.</div>', unsafe_allow_html=True)
    st.info("You can save a partial profile and come back later. Only add details you are comfortable sharing.")
    with st.form("profile_form"):
        name = st.text_input("Name (optional)", value=profile.get("name", ""))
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
        career_goal = st.text_area("What are you working towards?", value=profile.get("career_goal", ""), placeholder="Example: Find a beginner-friendly data analyst internship and build the skills needed for it.", height=90)
        save_clicked = st.form_submit_button("Save my profile", type="primary")
        if save_clicked:
            updated = {
                "name": name.strip(), "education": education, "field": field.strip(),
                "experience": experience, "location": location.strip(),
                "work_mode": work_mode, "target_role": target_role,
                "interests": interests, "career_goal": career_goal.strip(),
                "skills": profile.get("skills", {}),
            }
            save_profile(updated)
            st.success("Your profile has been saved.")
            st.rerun()
    st.markdown("---")
    st.caption("You can edit your details whenever your goals or experience change. ELARIS does not submit applications or contact employers.")

st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#929baa;font-size:.76rem;padding:8px 0">ELARIS · Find opportunities. Build your future. · Discover → Prepare → Apply → Track</div>',
    unsafe_allow_html=True,
)
