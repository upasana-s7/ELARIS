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
NAV = [
    "Overview",
    "Discover",
    "Career companion",
    "Opportunity details",
    "Saved opportunities",
    "Application tracker",
    "My profile",
]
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
    :root {
      --ink:#17243a; --muted:#718096; --paper:#f7f7f3; --white:#ffffff;
      --line:#e6e9ee; --blue:#315ee8; --blue-soft:#edf1ff; --mint:#dff4ed;
    }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:var(--paper); color:var(--ink); }
    [data-testid="stHeader"] { background:rgba(247,247,243,.92); }
    [data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
    [data-testid="stSidebar"] > div { padding-top:1.1rem; }
    .block-container { max-width:1440px; padding-top:1.7rem; padding-bottom:4rem; }
    h1,h2,h3 { font-family:'Manrope',sans-serif!important; color:var(--ink)!important; letter-spacing:-.045em!important; }
    h1 { font-size:2.65rem!important; font-weight:800!important; line-height:1.08!important; }
    h2 { font-size:1.65rem!important; font-weight:750!important; }
    h3 { font-size:1.12rem!important; font-weight:700!important; }
    p, label, li { color:#46546a; }
    [data-testid="stMetric"] { background:#fff; border:1px solid var(--line); border-radius:16px; padding:15px 17px; box-shadow:0 3px 14px rgba(28,43,68,.035); }
    [data-testid="stMetricLabel"] { color:var(--muted)!important; }
    [data-testid="stMetricValue"] { color:var(--ink)!important; font-family:'Manrope',sans-serif; }
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"]>div>div,[data-testid="stMultiSelect"]>div>div {
      background:#fff!important; border:1px solid #dce2eb!important; border-radius:11px!important; color:var(--ink)!important;
    }
    .stButton>button,.stLinkButton>a { border-radius:11px; border:1px solid #d9dfeb; background:#fff; color:#263650; font-weight:650; min-height:2.55rem; transition:all .18s ease; }
    .stButton>button:hover,.stLinkButton>a:hover { border-color:var(--blue); color:var(--blue); }
    .stButton>button[kind="primary"] { background:var(--blue); border-color:var(--blue); color:#fff; }
    .stButton>button[kind="primary"]:hover { background:#244ed0; color:#fff; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:#fff; border:1px solid var(--line)!important; border-radius:17px!important; }
    [data-testid="stExpander"] { background:#fff; border:1px solid var(--line); border-radius:13px; }
    [data-testid="stTabs"] button[aria-selected="true"] { color:var(--blue); }
    [data-testid="stProgress"]>div>div { background:var(--blue); }
    hr { border-color:var(--line); }
    .topbar-brand { display:flex;align-items:center;gap:12px;padding:8px 0 17px; }
    .topbar-brand .brand-symbol { width:44px;height:44px;flex:0 0 44px;border-radius:14px; }
    .topbar-brand .brand-word { font-size:22px; }
    .topbar-brand .brand-caption { font-size:9px; }
    .topbar-divider { width:1px;height:34px;background:var(--line);margin:0 8px 0 14px; }
    .topbar-promise { color:#7c8798;font-size:.83rem;letter-spacing:.01em; }
    .workspace-rule { height:1px;background:var(--line);margin:0 0 1.7rem; }
    /* The primary workspace navigation is the only radio group styled as tabs. */
    [data-testid="stRadio"] div[role="radiogroup"] { gap:.35rem!important;flex-wrap:wrap!important; }
    [data-testid="stRadio"] div[role="radiogroup"] label { border:1px solid transparent;border-radius:10px;padding:8px 13px!important;background:transparent;transition:all .16s ease; }
    [data-testid="stRadio"] div[role="radiogroup"] label:hover { background:#fff;border-color:var(--line); }
    [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) { background:var(--blue-soft);border-color:#dbe3ff;color:var(--blue)!important;font-weight:700; }
    [data-testid="stRadio"] div[role="radiogroup"] label p { font-size:.88rem!important;font-weight:600!important;white-space:nowrap; }
    [data-testid="stSidebar"] { background:#fff;border-right:1px solid var(--line); }
    [data-testid="stSidebar"] .brand-row { padding-bottom:14px; }
    .journey-strip { display:flex;gap:8px;flex-wrap:wrap;margin:-.35rem 0 1.25rem; }
    .journey-step { display:inline-flex;align-items:center;gap:7px;padding:7px 11px;border:1px solid var(--line);border-radius:999px;background:#fff;color:#748095;font-size:.76rem;font-weight:650; }
    .journey-step.active { background:var(--blue-soft);border-color:#dbe3ff;color:var(--blue); }
    .setup-banner { display:flex;align-items:center;justify-content:space-between;gap:18px;background:#fff;border:1px solid #dbe3ff;border-radius:16px;padding:16px 18px;margin:0 0 1.2rem; }
    .setup-banner strong { color:var(--ink); }
    .setup-banner p { margin:4px 0 0;color:#718096;font-size:.9rem; }
    @media (max-width: 760px) {
      .topbar-promise,.topbar-divider { display:none; }
      .block-container { padding-left:1rem;padding-right:1rem; }
      [data-testid="stRadio"] div[role="radiogroup"] label { padding:6px 9px!important; }
      [data-testid="stRadio"] div[role="radiogroup"] label p { font-size:.78rem!important; }
      .setup-banner { align-items:flex-start;flex-direction:column; }
    }
    .brand-row { display:flex; align-items:center; gap:11px; padding:5px 2px 20px; }
    .brand-symbol { width:42px;height:42px;flex:0 0 42px;display:flex;align-items:center;justify-content:center;border-radius:13px;background:#315ee8;color:white;font-size:23px;font-weight:800;line-height:1; }
    .brand-word { font-family:'Manrope',sans-serif;font-size:21px;line-height:1.05;font-weight:800;letter-spacing:.13em;color:#17243a; }
    .brand-caption { color:#8390a2;font-size:9px;letter-spacing:.16em;text-transform:uppercase;margin-top:5px; }
    .eyebrow { color:var(--blue);font-size:.7rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase; }
    .hero { background:#fff;border:1px solid var(--line);border-radius:23px;padding:2rem 2.1rem;margin-bottom:1.25rem;position:relative;overflow:hidden; }
    .hero:after { content:'✳';position:absolute;right:5%;top:7%;font-size:8rem;line-height:1;color:#f0f3ff;z-index:0; }
    .hero-inner { position:relative;z-index:1;max-width:760px; }
    .hero-title { font-family:'Manrope',sans-serif;font-size:2.75rem;line-height:1.08;font-weight:800;letter-spacing:-.055em;color:#17243a;margin:.45rem 0 .7rem; }
    .hero-copy { font-size:1.02rem;line-height:1.7;color:#69778b;max-width:670px; }
    .tag { display:inline-block;border:1px solid #dce4ff;background:#f2f5ff;color:#3154c9;border-radius:100px;padding:6px 11px;font-size:.72rem;font-weight:700;margin:4px 5px 0 0; }
    .kicker { color:#8a95a5;font-size:.69rem;font-weight:800;letter-spacing:.15em;text-transform:uppercase; }
    .muted { color:#78869a; }
    .section-intro { color:#6d7b8e;max-width:760px;line-height:1.65; }
    .opportunity-title { font-family:'Manrope',sans-serif;font-weight:750;font-size:1.15rem;color:#17243a; }
    .score-number { font-family:'Manrope',sans-serif;font-size:1.8rem;font-weight:800;color:#315ee8; }
    .status-pill { display:inline-block;border-radius:100px;background:#eef2ff;color:#3154c9;padding:5px 10px;font-size:.72rem;font-weight:700; }
    .step-card { border:1px solid var(--line);border-radius:15px;background:#fff;padding:15px 16px;height:100%; }
    .step-num { color:#315ee8;font-family:'Manrope',sans-serif;font-size:.75rem;font-weight:800;letter-spacing:.1em; }
    .small-note { color:#8994a3;font-size:.78rem;line-height:1.5; }
    
    /* ---------- ELARIS visual polish ---------- */
    .stApp {
      background:
        radial-gradient(ellipse at 8% 0%, rgba(219,231,255,.42), transparent 32rem),
        radial-gradient(ellipse at 96% 12%, rgba(221,244,237,.38), transparent 28rem),
        var(--paper);
    }
    .block-container { max-width:1360px; padding-top:1.35rem; }
    .topbar-brand { padding:10px 0 20px; }
    .topbar-brand .brand-symbol {
      background:linear-gradient(145deg,#315ee8 0%,#6c83ed 100%);
      box-shadow:0 7px 18px rgba(49,94,232,.2);
    }
    .topbar-brand .brand-word { letter-spacing:.16em; }
    .topbar-promise { font-size:.82rem; }
    .workspace-rule { margin-bottom:1.45rem; }
    .journey-strip { gap:9px; margin-bottom:1.45rem; }
    .journey-step { padding:8px 13px; font-size:.75rem; }
    .journey-step.active { box-shadow:0 3px 10px rgba(49,94,232,.08); }
    .hero {
      background:linear-gradient(112deg,#fff 0%,#fff 62%,#f0f4ff 100%);
      border-color:#e2e7f0;
      box-shadow:0 10px 32px rgba(30,48,78,.045);
      padding:2.25rem 2.35rem;
    }
    .hero:after { color:#e9eeff; right:4%; top:2%; font-size:9rem; }
    .hero-title { max-width:690px; font-size:clamp(2.15rem,4vw,3.15rem); }
    .hero-copy { max-width:690px; }
    .tag { background:#f3f6ff; border-color:#e0e7ff; }
    .section-intro { margin-top:-.2rem; margin-bottom:1.25rem; }
    [data-testid="stMetric"] {
      min-height:112px; display:flex; flex-direction:column; justify-content:center;
      box-shadow:0 5px 18px rgba(28,43,68,.035);
      transition:transform .16s ease,box-shadow .16s ease;
    }
    [data-testid="stMetric"]:hover {
      transform:translateY(-2px); box-shadow:0 9px 22px rgba(28,43,68,.07);
    }
    [data-testid="stMetricLabel"] p { font-size:.82rem!important; font-weight:600!important; }
    [data-testid="stMetricValue"] { font-size:1.85rem!important; }
    [data-testid="stVerticalBlockBorderWrapper"] {
      box-shadow:0 4px 16px rgba(28,43,68,.035);
      transition:border-color .16s ease,box-shadow .16s ease;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
      border-color:#d6deef!important; box-shadow:0 7px 22px rgba(28,43,68,.055);
    }
    .opportunity-title { line-height:1.4; margin-bottom:3px; }
    .score-number { line-height:1.15; }
    .kicker { margin-bottom:4px; }
    .stButton>button,.stLinkButton>a {
      min-height:2.7rem; padding:.55rem 1rem; box-shadow:0 2px 5px rgba(28,43,68,.025);
    }
    .stButton>button:focus-visible,.stLinkButton>a:focus-visible {
      outline:3px solid rgba(49,94,232,.22); outline-offset:2px;
    }
    .stButton>button[kind="primary"] {
      box-shadow:0 5px 13px rgba(49,94,232,.16);
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
      border-color:#8298f1!important; box-shadow:0 0 0 3px rgba(49,94,232,.09)!important;
    }
    [data-testid="stSelectbox"]>div>div,
    [data-testid="stMultiSelect"]>div>div { min-height:2.65rem; }
    [data-testid="stExpander"] {
      border-color:#e4e8ef; box-shadow:0 2px 8px rgba(28,43,68,.025);
    }
    [data-testid="stExpander"] summary { font-weight:650; }
    [data-testid="stProgress"] { margin-top:.25rem; }
    [data-testid="stProgress"]>div { background:#e8edf5; border-radius:99px; }
    [data-testid="stProgress"]>div>div { border-radius:99px; }
    .setup-banner { box-shadow:0 4px 15px rgba(49,94,232,.045); }
    .step-card { box-shadow:0 3px 12px rgba(28,43,68,.025); }
    [data-testid="stSidebar"] .stButton>button { width:100%; }
    @media (max-width:760px) {
      .block-container { padding-top:1rem; }
      .hero { padding:1.55rem 1.3rem; border-radius:18px; }
      .hero:after { font-size:5rem; right:2%; top:5%; }
      .hero-title { font-size:2.15rem; }
      [data-testid="stMetric"] { min-height:96px; padding:12px; }
      [data-testid="stMetricValue"] { font-size:1.5rem!important; }
      .journey-step { padding:7px 10px; }
    }

    
    /* ---------- Website-style ELARIS shell ---------- */
    .block-container { max-width:1280px; padding-top:1.15rem; }
    .topbar-brand {
      background:rgba(255,255,255,.88); border:1px solid #e5eaf2;
      border-radius:18px; padding:13px 18px; margin:0 0 14px;
      box-shadow:0 5px 22px rgba(26,43,72,.045);
      backdrop-filter:blur(12px);
    }
    .topbar-brand .brand-symbol {
      width:46px;height:46px;flex:0 0 46px;border-radius:15px;
      background:linear-gradient(145deg,#2448c8,#7188f2);
      box-shadow:0 7px 18px rgba(49,94,232,.2);
    }
    .topbar-brand .brand-word { font-size:21px; letter-spacing:.17em; }
    .topbar-brand .brand-caption { font-size:9px; }
    .topbar-divider { margin-left:15px; margin-right:12px; }
    .topbar-promise { font-size:.82rem; color:#65748b; }
    .workspace-rule { display:none; }
    [data-testid="stRadio"] {
      background:rgba(255,255,255,.9); border:1px solid #e5eaf2;
      border-radius:15px; padding:7px 9px; margin:0 0 15px;
      box-shadow:0 4px 16px rgba(26,43,72,.035);
    }
    [data-testid="stRadio"] div[role="radiogroup"] {
      display:flex; gap:5px!important; flex-wrap:wrap!important; align-items:center;
    }
    [data-testid="stRadio"] div[role="radiogroup"] label {
      display:flex!important; align-items:center; border:1px solid transparent;
      border-radius:10px; padding:9px 13px!important;
      background:transparent; transition:all .18s ease; margin:0!important;
    }
    /* Hide Streamlit's native radio indicator: navigation should read as tabs, not form controls. */
    [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child,
    [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child svg {
      display:none!important; width:0!important; min-width:0!important; margin:0!important;
    }
    [data-testid="stRadio"] label[data-baseweb="radio"] > div:last-child { padding-left:0!important; }
    .stButton>button[kind="primary"],.stButton>button[kind="primary"] p { color:#fff!important; }
    [data-testid="stRadio"] div[role="radiogroup"] label:hover {
      background:#f5f7fc; border-color:#e8edf5;
    }
    [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
      background:#edf1ff; border-color:#dbe3ff; color:#3154c9!important;
      box-shadow:inset 0 0 0 1px rgba(49,94,232,.025);
    }
    [data-testid="stRadio"] div[role="radiogroup"] label p {
      font-size:.84rem!important; font-weight:650!important; white-space:nowrap;
    }
    .journey-strip { margin:0 0 1.25rem; gap:8px; }
    .journey-step { background:rgba(255,255,255,.75); }
    .hero {
      color:#fff; border:0; border-radius:25px; padding:2.25rem 2.4rem;
      background:
        radial-gradient(circle at 84% 18%,rgba(128,151,255,.3),transparent 16rem),
        linear-gradient(115deg,#14264a 0%,#203c78 58%,#3154a6 100%);
      box-shadow:0 18px 42px rgba(24,45,91,.16);
      margin:0 0 1.35rem;
    }
    .hero:after { content:""; display:none; }
    .hero-grid { display:grid; grid-template-columns:minmax(0,1.45fr) minmax(250px,.8fr); gap:34px; align-items:center; }
    .hero .eyebrow { color:#aebfff; letter-spacing:.18em; }
    .hero-title { color:#fff!important; font-size:clamp(2.2rem,4.2vw,3.35rem); max-width:660px; margin:.55rem 0 .8rem; }
    .hero-copy { color:#d1dbef; font-size:1rem; line-height:1.75; max-width:650px; }
    .hero .tag { color:#e4eaff; background:rgba(255,255,255,.1); border-color:rgba(255,255,255,.19); }
    .hero-journey {
      padding:19px 19px 16px; border-radius:18px;
      background:rgba(255,255,255,.095); border:1px solid rgba(255,255,255,.17);
      box-shadow:inset 0 1px 0 rgba(255,255,255,.08);
    }
    .hero-journey-title { color:#fff; font-weight:750; font-size:.9rem; margin-bottom:13px; }
    .hero-stage { display:flex; align-items:center; gap:11px; padding:9px 0; border-top:1px solid rgba(255,255,255,.12); }
    .hero-stage:first-of-type { border-top:0; }
    .hero-stage-num {
      display:flex; align-items:center; justify-content:center; width:29px;height:29px;
      border-radius:9px; background:rgba(255,255,255,.13); color:#fff;
      font-size:.72rem; font-weight:800; flex:0 0 29px;
    }
    .hero-stage strong { display:block; color:#fff; font-size:.83rem; }
    .hero-stage small { display:block; color:#c4d0e8; font-size:.72rem; margin-top:2px; }
    h1 { font-size:clamp(2rem,3vw,2.55rem)!important; }
    .section-intro { font-size:.96rem; }
    [data-testid="stMetric"] { border-radius:17px; min-height:106px; }
    [data-testid="stVerticalBlockBorderWrapper"] { border-radius:18px!important; }
    .opportunity-title { font-size:1.13rem; }
    .stButton>button,.stLinkButton>a { border-radius:10px; }
    @media(max-width:850px) {
      .hero-grid { grid-template-columns:1fr; gap:20px; }
      .hero-journey { max-width:none; }
    }
    @media(max-width:650px) {
      .block-container { padding-left:.85rem; padding-right:.85rem; }
      .topbar-brand { padding:11px 12px; border-radius:14px; }
      .topbar-promise,.topbar-divider { display:none; }
      .hero { padding:1.55rem 1.3rem; border-radius:19px; }
      .hero-title { font-size:2.25rem; }
      [data-testid="stRadio"] { padding:6px; }
      [data-testid="stRadio"] div[role="radiogroup"] label { padding:7px 9px!important; }
      [data-testid="stRadio"] div[role="radiogroup"] label p { font-size:.76rem!important; }
    }


    /* ---------- Final layout pass: safe space below Streamlit chrome ---------- */
    [data-testid="stHeader"] {
      background: transparent !important;
      height: 3.5rem !important;
      z-index: 2 !important;
    }
    [data-testid="stToolbar"] {
      background: transparent !important;
    }
    section.main > div.block-container {
      max-width: 1320px !important;
      padding-top: 4.65rem !important;
      padding-bottom: 4rem !important;
      padding-left: clamp(1rem, 3vw, 2.5rem) !important;
      padding-right: clamp(1rem, 3vw, 2.5rem) !important;
    }
    .topbar-brand {
      box-sizing: border-box;
      width: 100%;
      min-height: 82px;
      display: flex;
      align-items: center;
      gap: 13px;
      padding: 15px 20px !important;
      margin: 0 0 16px !important;
      overflow: visible;
      position: relative;
      z-index: 1;
    }
    .topbar-brand > div:nth-child(2) {
      min-width: 0;
      flex: 0 0 auto;
    }
    .topbar-brand .brand-word {
      display: block;
      line-height: 1.15;
      color: #17243a !important;
    }
    .topbar-brand .brand-caption {
      display: block;
      line-height: 1.35;
      margin-top: 5px;
      white-space: nowrap;
    }
    .topbar-divider {
      flex: 0 0 1px;
      height: 36px;
      margin: 0 5px 0 12px !important;
    }
    .topbar-promise {
      min-width: 0;
      line-height: 1.45;
      overflow-wrap: anywhere;
    }
    /* Navigation remains a single clean row on desktop and scrolls on small screens. */
    [data-testid="stRadio"] {
      width: 100%;
      box-sizing: border-box;
      overflow-x: auto;
      overflow-y: hidden;
      scrollbar-width: none;
      -webkit-overflow-scrolling: touch;
    }
    [data-testid="stRadio"]::-webkit-scrollbar { display: none; }
    [data-testid="stRadio"] div[role="radiogroup"] {
      width: max-content;
      min-width: 100%;
      flex-wrap: nowrap !important;
      white-space: nowrap;
    }
    [data-testid="stRadio"] div[role="radiogroup"] label {
      flex: 0 0 auto;
      min-height: 40px;
    }
    [data-testid="stRadio"] div[role="radiogroup"] label p {
      line-height: 1.25 !important;
    }
    /* Consistent form surfaces and readable focus states. */
    [data-testid="stForm"] {
      background: rgba(255,255,255,.72);
      border: 1px solid #e5eaf2;
      border-radius: 18px;
      padding: clamp(14px, 2vw, 24px);
    }
    [data-testid="stTextInput"] label,
    [data-testid="stTextArea"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stMultiSelect"] label,
    [data-testid="stSlider"] label,
    [data-testid="stSelectSlider"] label {
      color: #34435a !important;
      font-weight: 650 !important;
    }
    .stButton > button, .stLinkButton > a {
      font-weight: 650 !important;
      transition: transform .16s ease, box-shadow .16s ease, background .16s ease !important;
    }
    .stButton > button:hover, .stLinkButton > a:hover {
      transform: translateY(-1px);
      box-shadow: 0 6px 16px rgba(28,43,68,.08) !important;
    }
    [data-testid="stAlert"] {
      border-radius: 13px;
    }
    .hero-grid { min-width: 0; }
    .hero-inner, .hero-journey { min-width: 0; }
    @media (max-width: 760px) {
      section.main > div.block-container {
        padding-top: 4.15rem !important;
        padding-left: .9rem !important;
        padding-right: .9rem !important;
      }
      .topbar-brand {
        min-height: 72px;
        padding: 11px 13px !important;
        gap: 10px;
        border-radius: 15px;
      }
      .topbar-brand .brand-symbol {
        width: 40px !important;
        height: 40px !important;
        flex-basis: 40px !important;
        border-radius: 12px !important;
      }
      .topbar-brand .brand-word { font-size: 19px !important; }
      .topbar-brand .brand-caption {
        font-size: 8px !important;
        letter-spacing: .12em !important;
      }
      .topbar-divider, .topbar-promise { display: none !important; }
      [data-testid="stRadio"] { margin-bottom: 13px !important; }
      [data-testid="stRadio"] div[role="radiogroup"] label {
        padding: 7px 10px !important;
      }
      .hero-title { overflow-wrap: anywhere; }
      [data-testid="stForm"] { padding: 13px; }
    }
    @media (min-width: 761px) and (max-width: 1050px) {
      .topbar-promise { font-size: .76rem; }
      .topbar-divider { margin-left: 5px !important; margin-right: 5px !important; }
      [data-testid="stRadio"] div[role="radiogroup"] label { padding: 8px 10px !important; }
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
        left, right = st.columns([5, 1], vertical_alignment="center")
        with left:
            st.markdown(f'<div class="opportunity-title">{safe(item.get("title"), "Untitled opportunity")}</div>', unsafe_allow_html=True)
            st.caption(f'{safe(item.get("organization"))}  ·  {safe(item.get("opportunity_type"))}')
        with right:
            score = item.get("fit_score")
            st.markdown(
                f'<div class="score-number">{safe(score, "—")}{"/100" if score is not None else ""}</div><div class="kicker">Fit</div>',
                unsafe_allow_html=True,
            )
        meta = st.columns(4)
        for col, label, value in zip(
            meta,
            ["Location", "Work mode", "Deadline", "Source status"],
            [item.get("location"), item.get("work_mode"), item.get("deadline"), item.get("verification_status")],
        ):
            with col:
                st.markdown(f'<div class="kicker">{label}</div><div>{safe(value)}</div>', unsafe_allow_html=True)
        with st.expander("View eligibility, skills and evidence"):
            st.write("**Eligibility**")
            st.write(item.get("eligibility") or "Not available in the source.")
            st.write("**Skills mentioned**")
            skills = item.get("skills") or []
            st.write(", ".join(skills) if skills else "Not specified")
            st.write("**Why this may fit**")
            st.write(item.get("fit_reason") or "No fit explanation available yet.")
            if item.get("unknowns"):
                st.warning("Information to confirm: " + "; ".join(item["unknowns"]))
            if item.get("source_evidence"):
                st.caption("Source evidence")
                st.write(item["source_evidence"])
        source = item.get("source_url", "")
        action_cols = st.columns([1, 1] if show_save else [1])
        with action_cols[0]:
            if st.button("View full details →", key=f"details_{key}", use_container_width=True):
                st.session_state["selected_opportunity"] = dict(item)
                st.session_state["nav_target"] = "Opportunity details"
                st.rerun()
        if show_save:
            with action_cols[1]:
                if st.button("＋ Save to shortlist", key=f"save_{key}", type="primary", use_container_width=True):
                    try:
                        added = save_opportunity(item)
                        if added:
                            st.success("Saved to your shortlist.")
                        else:
                            st.info("This opportunity is already saved.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not save this opportunity: {exc}")
        if source.startswith(("https://", "http://")):
            st.link_button("Open original opportunity ↗", source, use_container_width=False)


# ---------- Global workspace navigation ----------
profile = current_profile()
st.markdown(
    """
    <div class="topbar-brand">
      <div class="brand-symbol">✳</div>
      <div>
        <div class="brand-word">ELARIS</div>
        <div class="brand-caption">YOUR CAREER, IN MOTION</div>
      </div>
      <div class="topbar-divider"></div>
      <div class="topbar-promise">Your personal career workspace</div>
    </div>
    """,
    unsafe_allow_html=True,
)
if "nav_target" in st.session_state:
    st.session_state["main_nav"] = st.session_state.pop("nav_target")
page = st.radio(
    "Workspace navigation",
    NAV,
    horizontal=True,
    label_visibility="collapsed",
    key="main_nav",
)
st.markdown(
    '<div class="workspace-rule"></div>',
    unsafe_allow_html=True,
)
journey = [
    ("Discover", "Discover"),
    ("Prepare", "Career companion"),
    ("Shortlist", "Saved opportunities"),
    ("Track", "Application tracker"),
]
active_journey = {
    "Discover": "Discover",
    "Career companion": "Prepare",
    "Saved opportunities": "Shortlist",
    "Application tracker": "Track",
}.get(page)
if page == "Opportunity details":
    active_journey = "Discover"
journey_html = '<div class="journey-strip">' + "".join(
    f'<span class="journey-step {"active" if label == active_journey else ""}">{index:02d} · {label}</span>'
    for index, (label, _) in enumerate(journey, start=1)
) + '</div>'
if page != "My profile":
    st.markdown(journey_html, unsafe_allow_html=True)

# Keep diagnostics available without letting setup controls dominate the product.
with st.sidebar:
    st.markdown(
        '<div class="brand-row"><div class="brand-symbol">✳</div><div><div class="brand-word">ELARIS</div><div class="brand-caption">Workspace settings</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("**Your focus**")
    st.write(profile.get("target_role", "Choose a goal"))
    st.caption(profile.get("education", "Add your profile") + " · " + profile.get("location", ""))
    st.markdown("---")
    st.caption("ELARIS keeps you in control. It never applies or contacts employers for you.")
    with st.expander("API setup & diagnostics"):
        missing = missing_api_keys()
        if missing:
            st.warning("Missing configuration: " + ", ".join(missing))
        st.caption(f"Configured Gemini model: {GEMINI_MODEL}")
        st.caption("Gemini check sends one small request. No API test runs automatically.")
        if st.button("Test Gemini connection", use_container_width=True, disabled="GEMINI_API_KEY" in missing):
            try:
                st.success(check_gemini_connection())
            except Exception as exc:
                st.error(str(exc))
        if st.button("Test Olostep connection", use_container_width=True, disabled="OLOSTEP_API_KEY" in missing):
            st.caption("This check uses one search request (5 credits).")
            try:
                st.success(check_olostep_connection())
            except Exception as exc:
                st.error(str(exc))


saved_items = get_saved_opportunities()
profile = current_profile()

# ---------- Overview ----------
if page == "Overview":
    st.markdown(
        """
        <div class="hero">
          <div class="hero-grid">
            <div class="hero-inner">
              <div class="eyebrow">A clearer path from learning to opportunity</div>
              <div class="hero-title">Your next opportunity starts with a plan.</div>
              <div class="hero-copy">Discover internships and early-career roles that match your direction. Understand the skills you need, organise your applications, and take your next step with confidence.</div>
              <div style="margin-top:17px"><span class="tag">Discover</span><span class="tag">Prepare</span><span class="tag">Apply</span><span class="tag">Track</span></div>
            </div>
            <div class="hero-journey">
              <div class="hero-journey-title">Your career journey</div>
              <div class="hero-stage"><span class="hero-stage-num">01</span><div><strong>Discover what fits</strong><small>Explore relevant opportunities</small></div></div>
              <div class="hero-stage"><span class="hero-stage-num">02</span><div><strong>Prepare with purpose</strong><small>Build skills for your target role</small></div></div>
              <div class="hero-stage"><span class="hero-stage-num">03</span><div><strong>Keep moving forward</strong><small>Shortlist, apply and track progress</small></div></div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not get_profile():
        st.markdown(
            """
            <div class="setup-banner">
              <div><strong>Make ELARIS work for you</strong>
              <p>Add your education, interests and career direction to personalise opportunity discovery and preparation.</p></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Set up my profile →", key="first_profile_setup", type="primary"):
            st.session_state["nav_target"] = "My profile"
            st.rerun()
    applied_count = sum(1 for x in saved_items if x.get("status") in ["Applied", "Assessment", "Interview", "Selected", "Rejected"])
    active_count = sum(1 for x in saved_items if x.get("status") not in ["Rejected", "Withdrawn", "Expired", "Selected"])
    interview_count = sum(1 for x in saved_items if x.get("status") == "Interview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Saved opportunities", len(saved_items))
    c2.metric("Applications in progress", sum(1 for x in saved_items if x.get("status") in ["Applied", "Assessment", "Interview"]))
    c3.metric("Interviews", interview_count)
    c4.metric("Active shortlist", active_count)

    profile_fields = ["education", "field", "experience", "location", "work_mode", "interests", "target_role"]
    stored_profile = get_profile()
    completed_profile = sum(
        1 for field in profile_fields
        if stored_profile.get(field) not in (None, "", [], {})
    )
    profile_progress = round(completed_profile / len(profile_fields) * 100)
    st.markdown("### Your setup")
    setup_left, setup_right = st.columns([4, 1], vertical_alignment="center")
    with setup_left:
        st.progress(profile_progress, text=f"Profile setup · {completed_profile} of {len(profile_fields)} sections completed")
    with setup_right:
        if st.button("Edit profile", key="overview_edit_profile"):
            st.session_state["nav_target"] = "My profile"
            st.rerun()

    if not stored_profile:
        next_title = "Your next step: complete your profile"
        next_copy = "Add your education, interests and career direction before starting a personalised search."
        next_page = "My profile"
        next_key = "next_profile"
    elif not saved_items:
        next_title = "Your next step: discover opportunities"
        next_copy = "Start with internships, fresher roles, student programmes or credible training opportunities."
        next_page = "Discover"
        next_key = "next_discover"
    elif any(x.get("status") in ["Applied", "Assessment", "Interview"] for x in saved_items):
        next_title = "Your next step: review your applications"
        next_copy = "Check upcoming interview dates and update the next action for each active application."
        next_page = "Application tracker"
        next_key = "next_tracker"
    else:
        next_title = "Your next step: review your shortlist"
        next_copy = "Compare saved opportunities, confirm eligibility and decide which one to prepare for."
        next_page = "Saved opportunities"
        next_key = "next_shortlist"
    with st.container(border=True):
        st.markdown(f"**{next_title}**")
        st.write(next_copy)
        if st.button("Continue →", key=next_key, type="primary"):
            st.session_state["nav_target"] = next_page
            st.rerun()

    st.markdown("### Your career workspace")
    st.markdown('<div class="section-intro">Everything is connected: explore opportunities, understand your readiness, and manage your applications without losing track.</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("**01 · Discover**")
            st.write("Find internships, entry-level jobs, student programmes and credible training opportunities.")
            if st.button("Explore opportunities →", key="go_discover", use_container_width=True):
                st.session_state["nav_target"] = "Discover"
                st.rerun()
    with b:
        with st.container(border=True):
            st.markdown("**02 · Prepare**")
            st.write("See skill gaps for your target role and get a practical development plan.")
            if st.button("Open Career Companion →", key="go_companion", use_container_width=True):
                st.session_state["nav_target"] = "Career companion"
                st.rerun()
    with c:
        with st.container(border=True):
            st.markdown("**03 · Track**")
            st.write("Keep application stages, deadlines, interview dates and next actions organised.")
            if st.button("View application tracker →", key="go_tracker", use_container_width=True):
                st.session_state["nav_target"] = "Application tracker"
                st.rerun()
    st.markdown("### Your recent opportunities")
    if saved_items:
        for item in saved_items[:3]:
            render_opportunity(item, f"overview_{item['id']}")
    else:
        st.info("Your workspace is ready. Start by completing your profile or discovering your first opportunity.")

# ---------- Discover ----------
elif page == "Discover":
    st.markdown('<div class="eyebrow">01 / Discover</div>', unsafe_allow_html=True)
    st.title("Find opportunities worth pursuing.")
    st.markdown('<div class="section-intro">Search across internships, entry-level jobs, student programmes and career-development opportunities. ELARIS focuses on students, freshers and early-career professionals.</div>', unsafe_allow_html=True)
    category = st.selectbox("What are you looking for?", CATEGORIES)
    left, right = st.columns(2)
    with left:
        location = st.selectbox("Preferred location", ["India", "Remote / Anywhere", "International", "Bengaluru", "Other"])
        experience = st.selectbox("Experience level", ["Beginner / No experience", "Student", "Fresher", "0–3 years"])
    with right:
        work_mode = st.multiselect("Work mode", ["Remote", "Hybrid", "On-site"], default=profile.get("work_mode", ["Remote"]))
        compensation = st.selectbox("Compensation preference", ["Any", "Paid only", "Unpaid is okay"])
    default_brief = st.session_state.get(
        "last_request",
        f"Find {category.lower()} for a {profile.get('education', 'college student')} interested in {profile.get('target_role', 'career opportunities')}, located in {location}. Experience: {experience}. Work mode: {', '.join(work_mode) or 'Any'}. Compensation: {compensation}.",
    )
    request = st.text_area(
        "Describe what you want in your own words",
        value=default_brief,
        height=115,
        placeholder="For example: Find beginner-friendly remote data analyst internships in India that accept second-year students.",
    )
    search_col, hint_col = st.columns([1, 2])
    with search_col:
        search_clicked = st.button("Search opportunities →", type="primary", use_container_width=True)
    with hint_col:
        st.caption("Your search is researched live when APIs are configured. Nothing is saved until you choose to save it.")
    if search_clicked:
        if not request.strip():
            st.warning("Add a short search description first.")
        elif missing_api_keys():
            st.error("Search needs the Gemini and Olostep API keys. We can test and finish the API setup later; the rest of the workspace is usable now.")
        else:
            filter_context = (
                f"Structured filters selected by the user: category={category}; "
                f"location={location}; experience={experience}; "
                f"work_mode={', '.join(work_mode) if work_mode else 'Any'}; "
                f"compensation={compensation}; target career={profile.get('target_role', 'Not specified')}; "
                f"interests={', '.join(profile.get('interests', [])) or 'Not specified'}."
            )
            enriched = (
                f"{request.strip()}\n{filter_context}\n"
                "Exclude hackathons, general competitions, general scholarships and senior roles. "
                "Respect the structured filters as constraints; do not silently ignore them."
            )
            try:
                with st.spinner("ELARIS is planning searches, inspecting sources and evaluating fit..."):
                    result = run_research(enriched)
                st.session_state["last_result"] = result
                st.session_state["last_request"] = request.strip()
                st.rerun()
            except Exception as exc:
                st.error(f"Research could not be completed: {exc}")
    result = st.session_state.get("last_result")
    if result:
        st.markdown("---")
        st.markdown("### Research results")
        plan = result.get("plan", {})
        with st.expander("See ELARIS's search plan", expanded=False):
            st.write(plan.get("summary", "Search plan"))
            for query in plan.get("search_queries", []):
                st.markdown(f"- {query}")
        activity = result.get("activity", [])
        if activity:
            with st.expander("Research activity"):
                for event in activity:
                    st.write("✓ " + str(event))
        opportunities = result.get("opportunities", [])
        st.caption(f"{len(opportunities)} opportunity record(s) returned. Review the original source and eligibility before proceeding.")
        for idx, item in enumerate(opportunities):
            render_opportunity(item, f"result_{idx}", show_save=True)
        if not opportunities:
            st.info("No matching opportunities were returned. Try broadening your location, experience level or search terms.")

# ---------- Opportunity details ----------
elif page == "Opportunity details":
    item = st.session_state.get("selected_opportunity")
    if not item:
        st.title("Opportunity details")
        st.info("Choose an opportunity from Discover or your shortlist to see its full details.")
        if st.button("Browse opportunities →", type="primary"):
            st.session_state["nav_target"] = "Discover"
            st.rerun()
    else:
        st.markdown('<div class="eyebrow">Opportunity review</div>', unsafe_allow_html=True)
        st.title(item.get("title") or "Opportunity details")
        st.markdown(f"**{item.get('organization', 'Organisation not specified')}** · {item.get('opportunity_type', 'Type not specified')}")
        source = item.get("source_url", "")
        if source.startswith(("https://", "http://")):
            st.link_button("Open official source ↗", source)
        st.markdown("---")
        meta = st.columns(3)
        meta[0].metric("Fit guidance", f"{item.get('fit_score')} / 100" if item.get("fit_score") is not None else "Not assessed")
        meta[1].metric("Verification", item.get("verification_status") or "Unknown")
        meta[2].metric("Deadline", item.get("deadline") or "Unknown")
        left, right = st.columns(2)
        with left:
            st.markdown("### Role and location")
            st.write(f"**Location:** {item.get('location') or 'Unknown'}")
            st.write(f"**Work mode:** {item.get('work_mode') or 'Unknown'}")
            st.write(f"**Compensation:** {item.get('compensation') or 'Unknown'}")
            st.markdown("### Eligibility")
            st.write(item.get("eligibility") or "Not available in the source.")
        with right:
            st.markdown("### Skills")
            skills = item.get("skills") or []
            st.write(", ".join(skills) if skills else "Not specified by the source.")
            st.markdown("### Why it may fit")
            st.write(item.get("fit_reason") or "No fit explanation is available.")
        if item.get("unknowns"):
            st.warning("Confirm these details with the original source: " + "; ".join(item["unknowns"]))
        if item.get("source_evidence"):
            with st.expander("Source evidence"):
                st.write(item["source_evidence"])
        st.markdown("---")
        st.markdown("### Your next step")
        detail_a, detail_b = st.columns(2)
        with detail_a:
            if item.get("id"):
                st.success(f"Already in your shortlist · Status: {item.get('status', 'Saved')}")
            elif st.button("Save to my shortlist", type="primary", use_container_width=True):
                try:
                    added = save_opportunity(item)
                    saved_match = next(
                        (saved for saved in get_saved_opportunities()
                         if saved.get("source_url") == item.get("source_url")),
                        None,
                    )
                    if saved_match:
                        st.session_state["selected_opportunity"] = saved_match
                    if added:
                        st.success("Saved. You can now manage it in your shortlist.")
                    else:
                        st.info("This opportunity is already in your shortlist.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not save this opportunity: {exc}")
        with detail_b:
            if item.get("id"):
                if st.button("Open in application tracker →", use_container_width=True):
                    st.session_state["nav_target"] = "Application tracker"
                    st.rerun()
            elif st.button("Save & add to tracker →", use_container_width=True):
                try:
                    save_opportunity(item)
                    saved_match = next(
                        (saved for saved in get_saved_opportunities()
                         if saved.get("source_url") == item.get("source_url")),
                        None,
                    )
                    if saved_match:
                        update_opportunity_tracking(
                            saved_match["id"], status="Interested",
                            application_date=saved_match.get("application_date") or "",
                            interview_date=saved_match.get("interview_date") or "",
                            next_action=saved_match.get("next_action") or "",
                            notes=saved_match.get("notes") or "",
                            resume_version=saved_match.get("resume_version") or "",
                        )
                    st.session_state["nav_target"] = "Application tracker"
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not add this opportunity to your tracker: {exc}")

# ---------- Saved opportunities ----------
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
