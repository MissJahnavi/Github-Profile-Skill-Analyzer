import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

from utils.github_api import fetch_user_profile, fetch_user_repos
from utils.skill_extractor import extract_skills, categorize_skills, get_primary_languages
from utils.repo_analyzer import analyze_repos, compute_portfolio_metrics, get_language_breakdown
from utils.role_predictor import predict_experience_level, recommend_roles, get_tech_stack_summary


# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="GitInsight · GitHub Profile Skill Analyzer",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=Fira+Code:wght@300;400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
  --bg:        #0e0c09;
  --surface-1: #18160f;
  --surface-2: #221f15;
  --surface-3: #2c2819;
  --border:    rgba(245,166,35,0.12);
  --border-hi: rgba(245,166,35,0.35);
  --amber:     #f5a623;
  --gold:      #e8c84a;
  --coral:     #ff6b4a;
  --sage:      #7ecb8f;
  --sky:       #5bb8d4;
  --ivory:     #f0ead6;
  --muted:     #b5ab9a;   
  --faint:     #7a7262;
  --font-display: 'Syne', sans-serif;
  --font-body:    'DM Sans', sans-serif;
  --font-mono:    'Fira Code', monospace;
}

html, body, [class*="css"], .stApp {
  font-family: var(--font-body) !important;
  background-color: var(--bg) !important;
  color: var(--ivory) !important;
}

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--surface-1); }
::-webkit-scrollbar-thumb { background: var(--faint); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--amber); }

#MainMenu, footer, header { visibility: hidden !important; }
.block-container { padding: 1.5rem 2.5rem 3rem !important; max-width: 1400px !important; }

/* HERO */
.hero {
  position: relative;
  padding: 3rem 3.5rem 2.8rem;
  margin-bottom: 2.5rem;
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 4px;
  overflow: hidden;
}
.hero::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 600px 300px at 80% -10%, rgba(245,166,35,0.07) 0%, transparent 70%),
    radial-gradient(ellipse 300px 400px at 100% 80%, rgba(255,107,74,0.04) 0%, transparent 60%);
  pointer-events: none;
}
.hero-eyebrow {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--amber);
  letter-spacing: 0.18em;
  text-transform: uppercase;
  margin-bottom: 0.7rem;
}
.hero-title {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 800;
  line-height: 1;
  color: var(--ivory);
  margin: 0 0 0.5rem 0;
  letter-spacing: -0.02em;
}
.hero-title span { color: var(--amber); }
.hero-sub {
  color: var(--muted);
  font-size: 0.95rem;
  font-weight: 300;
  max-width: 480px;
  line-height: 1.6;
}
.hero-badge {
  position: absolute;
  top: 2.5rem;
  right: 3rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--faint);
  letter-spacing: 0.06em;
}
.hero-badge-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: var(--sage);
  box-shadow: 0 0 8px var(--sage);
  animation: pulse-dot 2s infinite;
}
@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.35; }
}

/* INPUT */
.stTextInput > div > div > input {
  background: var(--surface-2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 3px !important;
  color: var(--ivory) !important;
  font-family: var(--font-mono) !important;
  font-size: 0.9rem !important;
  padding: 0.7rem 1rem !important;
  transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus {
  border-color: var(--amber) !important;
  box-shadow: 0 0 0 2px rgba(245,166,35,0.1) !important;
  outline: none !important;
}
.stTextInput > div > div > input::placeholder { color: var(--faint) !important; }
.stButton > button {
  background: var(--amber) !important;
  color: var(--bg) !important;
  border: none !important;
  border-radius: 3px !important;
  font-family: var(--font-display) !important;
  font-weight: 700 !important;
  font-size: 0.9rem !important;
  letter-spacing: 0.04em !important;
  padding: 0.65rem 1.8rem !important;
  transition: all 0.15s !important;
  text-transform: uppercase !important;
}
.stButton > button:hover {
  background: var(--gold) !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 4px 20px rgba(245,166,35,0.25) !important;
}

/* SECTION HEADER */
.sec-header {
  display: flex; align-items: center; gap: 1rem;
  margin: 2.5rem 0 1.2rem;
}
.sec-num {
  font-family: var(--font-mono); font-size: 0.65rem;
  color: var(--amber); letter-spacing: 0.12em; opacity: 0.7; min-width: 32px;
}
.sec-label {
  font-family: var(--font-display); font-size: 0.78rem; font-weight: 700;
  color: var(--ivory); text-transform: uppercase; letter-spacing: 0.14em;
}
.sec-line {
  flex: 1; height: 1px;
  background: linear-gradient(90deg, var(--border-hi) 0%, transparent 100%);
}

/* PROFILE CARD */
.p-card {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.8rem; position: relative; overflow: hidden;
}
.p-card::after {
  content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, var(--amber), var(--coral), transparent);
}
.p-avatar-wrap { position: relative; display: inline-block; margin-bottom: 1rem; }
.p-avatar {
  width: 88px; height: 88px; border-radius: 4px;
  border: 1px solid var(--border-hi); display: block;
}
.p-avatar-ring {
  position: absolute; inset: -4px; border-radius: 7px;
  border: 1px solid rgba(245,166,35,0.2); pointer-events: none;
}
.p-name {
  font-family: var(--font-display); font-size: 1.45rem; font-weight: 700;
  color: var(--ivory); margin: 0 0 0.15rem; letter-spacing: -0.01em;
}
.p-handle { font-family: var(--font-mono); font-size: 0.78rem; color: var(--amber); margin-bottom: 0.6rem; }
.p-bio { color: var(--muted); font-size: 0.85rem; line-height: 1.55; margin-bottom: 0.6rem; }
.p-meta { display: flex; flex-wrap: wrap; gap: 0.8rem; }
.p-meta-item { font-size: 0.78rem; color: var(--faint); display: flex; align-items: center; gap: 0.3rem; }
.p-link {
  display: inline-flex; align-items: center; gap: 0.3rem; margin-top: 0.8rem;
  font-family: var(--font-mono); font-size: 0.75rem; color: var(--amber);
  text-decoration: none; border-bottom: 1px solid rgba(245,166,35,0.3);
  padding-bottom: 1px;
}

/* STAT TILES */
.stat-tile {
  background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.2rem 1rem 1rem;
  position: relative; overflow: hidden;
}
.stat-tile-corner {
  position: absolute; top: 0; right: 0; width: 28px; height: 28px;
  border-left: 1px solid var(--border); border-bottom: 1px solid var(--border);
  border-bottom-left-radius: 4px; background: var(--surface-1);
}
.stat-val {
  font-family: var(--font-mono); font-size: 2rem; font-weight: 500;
  color: var(--ivory); line-height: 1; margin-bottom: 0.3rem;
}
.stat-label {
  font-size: 0.68rem; color: var(--muted);
  text-transform: uppercase; letter-spacing: 0.1em; font-weight: 500;
}

/* SKILL PILLS */
.pill-wrap { display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0.5rem 0; }
.pill {
  font-family: var(--font-mono); font-size: 0.74rem; color: var(--ivory);
  background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 2px; padding: 0.22rem 0.65rem;
}
.pill-amber { border-color: rgba(245,166,35,0.4); color: var(--amber); background: rgba(245,166,35,0.05); }
.pill-coral { border-color: rgba(255,107,74,0.4);  color: var(--coral); background: rgba(255,107,74,0.05); }
.pill-sage  { border-color: rgba(126,203,143,0.4); color: var(--sage);  background: rgba(126,203,143,0.05); }
.pill-sky   { border-color: rgba(91,184,212,0.4);  color: var(--sky);   background: rgba(91,184,212,0.05); }

.cat-row { margin-bottom: 0.9rem; }
.cat-name {
  font-family: var(--font-mono); font-size: 0.6rem; color: var(--muted);
  text-transform: uppercase; letter-spacing: 0.14em; margin-bottom: 0.35rem;
  display: flex; align-items: center; gap: 0.5rem;
}
.cat-name::after { content: ""; flex: 1; height: 1px; background: var(--border); }

/* EXPERIENCE */
.level-wrap {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.5rem;
}
.level-label {
  font-family: var(--font-mono); font-size: 0.62rem; color: var(--muted);
  text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 0.6rem;
}
.level-value {
  font-family: var(--font-display); font-size: 2.2rem; font-weight: 800;
  letter-spacing: -0.02em; line-height: 1; margin-bottom: 0.5rem;
}
.lv-Expert       { color: var(--gold); }
.lv-Advanced     { color: var(--sage); }
.lv-Intermediate { color: var(--amber); }
.lv-Beginner     { color: var(--muted); }
.score-bar-bg {
  height: 5px; background: var(--surface-3); border-radius: 2px;
  margin: 0.6rem 0; overflow: hidden;
}
.score-bar-fill {
  height: 100%; border-radius: 2px;
  background: linear-gradient(90deg, var(--amber), var(--gold));
}
.level-explain {
  font-size: 0.82rem; color: var(--muted); line-height: 1.6; margin-top: 0.7rem;
  border-left: 2px solid var(--border-hi); padding-left: 0.8rem;
}

/* STACK TILES */
.stack-tile {
  background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 4px; padding: 1rem 1.1rem; margin-bottom: 0.6rem;
  display: flex; align-items: center; gap: 0.9rem;
}
.stack-icon {
  width: 36px; height: 36px; border-radius: 3px;
  background: rgba(245,166,35,0.08); border: 1px solid rgba(245,166,35,0.15);
  display: flex; align-items: center; justify-content: center;
  font-size: 1rem; flex-shrink: 0;
}
.stack-key {
  font-size: 0.68rem; color: var(--faint);
  text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.15rem;
}
.stack-val { font-family: var(--font-display); font-size: 0.9rem; font-weight: 600; color: var(--ivory); }

/* ROLE CARDS */
.role-card {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.1rem 1.2rem; margin-bottom: 0.7rem;
  position: relative; overflow: hidden;
}
.role-card-accent {
  position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
  background: linear-gradient(180deg, var(--amber), var(--coral));
}
.role-num { font-family: var(--font-mono); font-size: 0.6rem; color: var(--faint); margin-bottom: 0.3rem; }
.role-name { font-family: var(--font-display); font-size: 0.98rem; font-weight: 700; color: var(--ivory); margin-bottom: 0.2rem; }
.role-pct { font-family: var(--font-mono); font-size: 0.78rem; color: var(--amber); margin-bottom: 0.5rem; }
.role-prog { height: 3px; background: var(--surface-3); border-radius: 2px; overflow: hidden; margin-bottom: 0.6rem; }
.role-prog-fill { height: 100%; background: linear-gradient(90deg, var(--amber), var(--gold)); border-radius: 2px; }
.role-missing { font-size: 0.72rem; color: var(--faint); margin-top: 0.3rem; }
.role-missing span {
  background: rgba(255,107,74,0.08); border: 1px solid rgba(255,107,74,0.2);
  color: rgba(255,107,74,0.7); padding: 0.1rem 0.45rem; border-radius: 2px;
  font-family: var(--font-mono); font-size: 0.68rem; margin-right: 0.3rem;
}

/* REPO ITEMS */
.repo-item {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 0.85rem 1rem; margin-bottom: 0.5rem;
  display: grid; grid-template-columns: 1fr auto; gap: 0.5rem; align-items: start;
}
.repo-name-text {
  font-family: var(--font-mono); font-size: 0.85rem; font-weight: 500;
  color: var(--amber); margin-bottom: 0.2rem;
}
.repo-desc-text { font-size: 0.78rem; color: var(--muted); line-height: 1.4; margin-bottom: 0.4rem; }
.repo-tags { display: flex; flex-wrap: wrap; gap: 0.3rem; }
.repo-tag {
  font-family: var(--font-mono); font-size: 0.66rem; color: var(--faint);
  background: var(--surface-2); border: 1px solid var(--border);
  padding: 0.1rem 0.4rem; border-radius: 2px;
}
.repo-score-badge { font-family: var(--font-mono); font-size: 1.1rem; font-weight: 500; text-align: right; }

/* PORTFOLIO */
.grade-display {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.2rem; text-align: center; position: relative; overflow: hidden;
}
.grade-display::before {
  content: ""; position: absolute; inset: 0;
  background: radial-gradient(circle at 50% 50%, rgba(245,166,35,0.06) 0%, transparent 70%);
}
.grade-letter {
  font-family: var(--font-display); font-size: 4rem; font-weight: 800;
  line-height: 1; margin-bottom: 0.1rem; position: relative;
}
.grade-A { color: var(--sage); }
.grade-B { color: var(--amber); }
.grade-C { color: var(--gold); }
.grade-D { color: var(--coral); }
.grade-F { color: var(--muted); }
.grade-sublabel {
  font-size: 0.65rem; text-transform: uppercase; letter-spacing: 0.14em;
  color: var(--faint); position: relative;
}

.sw-section {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.3rem; height: 100%;
}
.sw-header {
  font-family: var(--font-display); font-size: 0.72rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 0.9rem;
  padding-bottom: 0.6rem; border-bottom: 1px solid var(--border);
}
.sw-header-s { color: var(--sage); }
.sw-header-w { color: var(--coral); }
.sw-item {
  display: flex; gap: 0.6rem; align-items: flex-start;
  padding: 0.5rem 0; border-bottom: 1px solid rgba(255,255,255,0.03);
  font-size: 0.82rem; line-height: 1.5; color: var(--muted);
}
.sw-item-icon { font-size: 0.75rem; margin-top: 0.12rem; flex-shrink: 0; }

.summary-bar {
  display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.8rem;
  margin-top: 1.5rem; padding: 1.2rem 1.5rem;
  background: var(--surface-2); border: 1px solid var(--border); border-radius: 4px;
}
.sum-item { text-align: center; }
.sum-val { font-family: var(--font-mono); font-size: 1.5rem; color: var(--ivory); font-weight: 500; }
.sum-key { font-size: 0.65rem; color: var(--faint); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.2rem; }

/* LANDING */
.landing { padding: 3rem 1rem 4rem; text-align: center; }
.landing-hint { font-family: var(--font-mono); font-size: 0.82rem; color: var(--faint); margin-bottom: 3rem; letter-spacing: 0.04em; }
.feature-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem;
  max-width: 900px; margin: 0 auto;
}
.feat-card {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 4px; padding: 1.5rem 1.2rem; text-align: left;
  position: relative; overflow: hidden; transition: border-color 0.2s;
}
.feat-card:hover { border-color: var(--border-hi); }
.feat-card::before {
  content: ""; position: absolute; bottom: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, var(--amber), transparent); opacity: 0; transition: opacity 0.2s;
}
.feat-card:hover::before { opacity: 1; }
.feat-icon { font-size: 1.4rem; margin-bottom: 0.7rem; display: block; }
.feat-title { font-family: var(--font-display); font-size: 0.88rem; font-weight: 700; color: var(--ivory); margin-bottom: 0.35rem; }
.feat-desc { font-size: 0.76rem; color: var(--faint); line-height: 1.55; }

/* TABS */
.stTabs [data-baseweb="tab-list"] {
  background: var(--surface-2) !important; border-radius: 3px !important;
  border: 1px solid var(--border) !important; padding: 2px !important; gap: 2px !important;
}
.stTabs [data-baseweb="tab"] {
  font-family: var(--font-mono) !important; font-size: 0.75rem !important;
  letter-spacing: 0.04em !important; color: var(--muted) !important;
  background: transparent !important; border-radius: 2px !important;
  border: none !important; padding: 0.4rem 1rem !important;
}
.stTabs [aria-selected="true"] {
  color: var(--bg) !important; background: var(--amber) !important; font-weight: 600 !important;
}
.stTabs [data-baseweb="tab-panel"] { background: transparent !important; padding: 0 !important; }

/* METRIC */
[data-testid="stMetricValue"] {
  font-family: var(--font-mono) !important; font-size: 1.6rem !important; color: var(--ivory) !important;
}
[data-testid="stMetricLabel"] {
  font-size: 0.68rem !important; color: var(--muted) !important;
  text-transform: uppercase !important; letter-spacing: 0.08em !important;
}

/* ALERTS */
.stSuccess {
  background: rgba(126,203,143,0.07) !important; border: 1px solid rgba(126,203,143,0.25) !important;
  color: var(--sage) !important; border-radius: 3px !important;
  font-family: var(--font-mono) !important; font-size: 0.82rem !important;
}
.stWarning {
  background: rgba(245,166,35,0.07) !important; border: 1px solid rgba(245,166,35,0.25) !important;
  color: var(--amber) !important; border-radius: 3px !important;
}
.stError {
  background: rgba(255,107,74,0.07) !important; border: 1px solid rgba(255,107,74,0.25) !important;
  color: var(--coral) !important; border-radius: 3px !important;
}
.stInfo {
  background: rgba(91,184,212,0.06) !important; border: 1px solid rgba(91,184,212,0.2) !important;
  color: var(--sky) !important; border-radius: 3px !important; font-size: 0.82rem !important;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PLOTLY THEME
# ══════════════════════════════════════════════════════════════════════════════
_T = "rgba(0,0,0,0)"
PLOT_BASE = dict(
    paper_bgcolor=_T,
    plot_bgcolor=_T,
    font=dict(family="Fira Code, monospace", color="#8a8070", size=11),
    margin=dict(l=8, r=8, t=24, b=8),
    legend=dict(
        bgcolor="rgba(24,22,15,0.8)",
        bordercolor="rgba(245,166,35,0.15)",
        borderwidth=1,
        font=dict(size=10),
    ),
)
AMBER_SCALE  = ["#2c1f08","#7a4b0f","#c47d1a","#f5a623","#e8c84a"]
MULTI_COLORS = ["#f5a623","#ff6b4a","#7ecb8f","#5bb8d4","#e8c84a",
                "#c47d1a","#b05c3e","#4f9c6a","#3d8098","#a08a2a"]

_LANG_COLORS = {
    "Python":"#f5a623","JavaScript":"#e8c84a","TypeScript":"#5bb8d4",
    "Go":"#7ecb8f","Rust":"#ff6b4a","Java":"#c47d1a","C++":"#b05c3e",
    "C":"#8a8070","Ruby":"#ff6b4a","Swift":"#f5a623","Kotlin":"#7ecb8f",
    "PHP":"#5bb8d4","Shell":"#4a4438","Jupyter Notebook":"#f5a623",
}
_PILL_STYLES = ["pill-amber","pill-coral","pill-sage","pill-sky"]


# ══════════════════════════════════════════════════════════════════════════════
#  HERO
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero">
  <div class="hero-badge">
    <span class="hero-badge-dot"></span>LIVE &nbsp;·&nbsp; GITHUB REST API v3
  </div>
  <div class="hero-eyebrow">◈ &nbsp; Developer Intelligence Platform</div>
  <h1 class="hero-title">Git<span>Insight</span></h1>
  <p class="hero-sub">
    Analyze any GitHub profile. Get skill maps, experience levels,
    repo quality scores, and career role recommendations — instantly.
  </p>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  INPUT
# ══════════════════════════════════════════════════════════════════════════════
ic1, ic2, ic3 = st.columns([3, 3, 1])
with ic1:
    username = st.text_input("GitHub Username", placeholder="github username  (e.g. torvalds)",
                             label_visibility="collapsed", key="uname")
with ic2:
    token = st.text_input("GitHub Token", placeholder="personal access token  (optional)",
                          type="password", label_visibility="collapsed", key="tok")
with ic3:
    go_btn = st.button("ANALYZE ▶", use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
if go_btn and username.strip():
    uname = username.strip()
    tok_v = token.strip() or None

    with st.spinner(f"Fetching {uname}'s profile…"):
        profile = fetch_user_profile(uname, tok_v)

    if "error" in profile:
        st.error(f"Error — {profile['error']}")
        st.stop()

    with st.spinner("Scanning repositories…"):
        repos = fetch_user_repos(uname, tok_v, max_repos=100)

    skills      = extract_skills(repos)
    categorized = categorize_skills(skills)
    scored_r    = analyze_repos(repos)
    portfolio   = compute_portfolio_metrics(repos, skills)
    experience  = predict_experience_level(profile, repos, portfolio["total_stars"])
    roles       = recommend_roles(skills)
    stack       = get_tech_stack_summary(skills, categorized)
    lang_map    = get_language_breakdown(repos)

    st.success(f"✓  {len(repos)} repositories · {len(skills)} skills detected")

    # ── § 01 PROFILE ─────────────────────────────────────────────────────────
    st.markdown("""<div class="sec-header">
      <span class="sec-num">01</span>
      <span class="sec-label">Profile Overview</span>
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)

    pc, sc = st.columns([2, 5])
    with pc:
        av  = profile.get("avatar_url","")
        nm  = profile.get("name") or uname
        bio = profile.get("bio","")
        loc = profile.get("location","")
        co  = profile.get("company","")
        url = profile.get("html_url","")
        meta = ""
        if loc: meta += f'<span class="p-meta-item">📍 {loc}</span>'
        if co:  meta += f'<span class="p-meta-item">🏢 {co}</span>'
        st.markdown(f"""
        <div class="p-card">
          <div class="p-avatar-wrap">
            <img class="p-avatar" src="{av}" />
            <div class="p-avatar-ring"></div>
          </div>
          <p class="p-name">{nm}</p>
          <p class="p-handle">@{uname}</p>
          {f'<p class="p-bio">{bio}</p>' if bio else ''}
          <div class="p-meta">{meta}</div>
          <a class="p-link" href="{url}" target="_blank">github.com/{uname} ↗</a>
        </div>""", unsafe_allow_html=True)

    with sc:
        stats = [
            ("Public Repos",  profile.get("public_repos",0)),
            ("Followers",     profile.get("followers",0)),
            ("Following",     profile.get("following",0)),
            ("Total Stars",   portfolio["total_stars"]),
            ("Skills Found",  len(skills)),
        ]
        cols = st.columns(5)
        for col,(label,val) in zip(cols, stats):
            col.markdown(f"""
            <div class="stat-tile">
              <div class="stat-tile-corner"></div>
              <div class="stat-val">{val:,}</div>
              <div class="stat-label">{label}</div>
            </div>""", unsafe_allow_html=True)

    # ── § 02 SKILLS ──────────────────────────────────────────────────────────
    st.markdown("""<div class="sec-header">
      <span class="sec-num">02</span>
      <span class="sec-label">Skill Analysis</span>
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)

    sl, sr = st.columns([5, 7])
    with sl:
        if skills:
            top_html = '<div class="pill-wrap">'
            for i, s in enumerate(skills[:20]):
                top_html += f'<span class="pill {_PILL_STYLES[i%4]}">{s}</span>'
            top_html += '</div>'
            st.markdown(top_html, unsafe_allow_html=True)
        else:
            st.info("No skills detected.")

        st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
        for cat, cskills in categorized.items():
            if not cskills: continue
            pills = "".join(f'<span class="pill">{s}</span>' for s in cskills[:7])
            if len(cskills) > 7:
                pills += f'<span class="pill" style="color:var(--faint)">+{len(cskills)-7}</span>'
            st.markdown(f"""
            <div class="cat-row">
              <div class="cat-name">{cat}</div>
              <div class="pill-wrap">{pills}</div>
            </div>""", unsafe_allow_html=True)

    with sr:
        t1, t2, t3 = st.tabs(["BAR CHART","RADAR","LANGUAGES"])

        with t1:
            if skills:
                sdf = pd.DataFrame([{"Skill":s,"Score":max(1,len(skills)-i)} for i,s in enumerate(skills[:14])])
                fig_b = px.bar(sdf, x="Score", y="Skill", orientation="h",
                               color="Score", color_continuous_scale=AMBER_SCALE)
                fig_b.update_layout(**PLOT_BASE, height=340, showlegend=False, coloraxis_showscale=False,
                    xaxis=dict(showgrid=False,showticklabels=False,zeroline=False),
                    yaxis=dict(showgrid=False,tickfont=dict(size=11,color="#f0ead6")))
                fig_b.update_traces(marker_line_width=0)
                st.plotly_chart(fig_b)

        with t2:
            if len(categorized) >= 3:
                cats = [c for c in categorized if categorized[c]][:7]
                vals = [len(categorized[c]) for c in cats]
                cl   = cats+[cats[0]]; vl = vals+[vals[0]]
                fig_r = go.Figure()
                fig_r.add_trace(go.Scatterpolar(r=vl, theta=cl, fill="toself",
                    fillcolor="rgba(245,166,35,0.08)",
                    line=dict(color="#f5a623", width=2)))
                fig_r.update_layout(**PLOT_BASE, height=340,
                    polar=dict(bgcolor=_T,
                        radialaxis=dict(visible=True,showgrid=True,
                            gridcolor="rgba(245,166,35,0.08)",
                            tickfont=dict(color="#4a4438",size=8),color="#4a4438"),
                        angularaxis=dict(gridcolor="rgba(245,166,35,0.07)",
                            tickfont=dict(color="#8a8070",size=10),
                            linecolor="rgba(245,166,35,0.12)")))
                st.plotly_chart(fig_r)

        with t3:
            if lang_map:
                langs  = list(lang_map.keys())[:10]
                counts = [lang_map[l] for l in langs]
                fig_p  = go.Figure(go.Pie(
                    labels=langs, values=counts, hole=0.52,
                    marker=dict(colors=MULTI_COLORS[:len(langs)],
                                line=dict(color="#0e0c09",width=2)),
                    textfont=dict(color="#f0ead6",size=10),
                    textinfo="percent+label",
                    hovertemplate="<b>%{label}</b><br>%{value} repos<extra></extra>"))
                fig_p.add_annotation(text=f"<b>{sum(counts)}</b><br><span>repos</span>",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=14, color="#f0ead6", family="Fira Code"))
                fig_p.update_layout(**{**PLOT_BASE,"legend":dict(font=dict(size=10))}, height=340)
                st.plotly_chart(fig_p)

    # ── § 03 INSIGHTS ────────────────────────────────────────────────────────
    st.markdown("""<div class="sec-header">
      <span class="sec-num">03</span>
      <span class="sec-label">Developer Insights</span>
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)

    il, ir = st.columns([4, 3])
    with il:
        lvl   = experience["level"]
        escore = experience["score"]
        expl  = experience["explanation"]
        icons = {"Expert":"🏆","Advanced":"🚀","Intermediate":"📈","Beginner":"🌱"}
        st.markdown(f"""
        <div class="level-wrap">
          <div class="level-label">Experience Level</div>
          <div class="level-value lv-{lvl}">{icons.get(lvl,"")} {lvl}</div>
          <div class="score-bar-bg"><div class="score-bar-fill" style="width:{escore}%"></div></div>
          <div style="display:flex;justify-content:space-between;margin-top:-.15rem;">
            <span style="font-family:var(--font-mono);font-size:.65rem;color:var(--faint);">0</span>
            <span style="font-family:var(--font-mono);font-size:.65rem;color:var(--amber);">{escore}/100</span>
            <span style="font-family:var(--font-mono);font-size:.65rem;color:var(--faint);">100</span>
          </div>
          <div class="level-explain">{expl}</div>
        </div>""", unsafe_allow_html=True)

    with ir:
        for icon, key, val in [
            ("💻","Primary Language",stack["primary_language"]),
            ("⚙️","Specialization",  stack["specialization"]),
            ("🗂","Stack Type",      stack["stack_type"]),
        ]:
            st.markdown(f"""
            <div class="stack-tile">
              <div class="stack-icon">{icon}</div>
              <div><div class="stack-key">{key}</div><div class="stack-val">{val}</div></div>
            </div>""", unsafe_allow_html=True)

    # ── § 04 ROLES ───────────────────────────────────────────────────────────
    st.markdown("""<div class="sec-header">
      <span class="sec-num">04</span>
      <span class="sec-label">Career Role Recommendations</span>
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)

    if roles:
        rc1, rc2 = st.columns(2)
        for i, role in enumerate(roles):
            col = rc1 if i % 2 == 0 else rc2
            matched = "".join(f'<span class="pill pill-amber" style="font-size:.68rem;">{s}</span>'
                              for s in role["matched_skills"][:6])
            missing = "".join(f"<span>{s}</span>" for s in role["missing_skills"][:4])
            with col:
                st.markdown(f"""
                <div class="role-card">
                  <div class="role-card-accent"></div>
                  <div style="padding-left:.5rem;">
                    <div class="role-num">#{i+1:02d}</div>
                    <div class="role-name">{role['role']}</div>
                    <div class="role-pct">{role['match_pct']}% skill match</div>
                    <div class="role-prog"><div class="role-prog-fill" style="width:{role['match_pct']}%"></div></div>
                    <div class="pill-wrap">{matched}</div>
                    {f'<div class="role-missing">Gap skills: {missing}</div>' if missing else ''}
                  </div>
                </div>""", unsafe_allow_html=True)
    else:
        st.info("Not enough skill data to generate role recommendations.")

    # ── § 05 REPOS ───────────────────────────────────────────────────────────
    st.markdown("""<div class="sec-header">
      <span class="sec-num">05</span>
      <span class="sec-label">Repository Analysis</span>
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)

    rl, rr = st.columns([5, 7])
    with rl:
        for repo in scored_r[:8]:
            sn = repo["quality_score"]
            sc_col = "#7ecb8f" if sn >= 60 else "#f5a623" if sn >= 30 else "#ff6b4a"
            lang   = repo.get("language","")
            ldot_c = _LANG_COLORS.get(lang,"#4a4438")
            tags = ""           
            if lang:
                tags += f'<span class="repo-tag"><span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:{ldot_c};margin-right:.3rem;vertical-align:middle;"></span>{lang}</span>'
                tags += f'<span class="repo-tag">⭐ {repo["stars"]}</span>'
                tags += f'<span class="repo-tag">⑂ {repo["forks"]}</span>'
            desc = repo.get("description","")
            desc_truncated = desc[:90] + ("…" if len(desc) > 90 else "") if desc else ""
            desc_html = f'<div class="repo-desc-text">{desc_truncated}</div>' if desc else ""
            html_code = f"""
            <div class="repo-item">
            <div>
            <div class="repo-name-text">{repo['name']}</div>
            {desc_html}
            <div class="repo-tags">{tags}</div>
            </div>
            <div class="repo-score-badge" style="color:{sc_col};">{sn}</div>
            </div>
"""       
            st.markdown(html_code, unsafe_allow_html=True)

    with rr:
        t_s, t_a = st.tabs(["STARS","ACTIVITY"])

        with t_s:
            top_by_s = sorted(scored_r, key=lambda x:x["stars"], reverse=True)[:12]
            df_s = pd.DataFrame([{"Repo":r["name"],"Stars":r["stars"],"Q":r["quality_score"]}
                                  for r in top_by_s if r["stars"]>0])
            if not df_s.empty:
                fig_sb = go.Figure()
                q_vals = df_s["Q"].tolist()
                q_min, q_max = min(q_vals), max(q_vals)
                # Avoid flat colorscale when all values are identical
                if q_min == q_max:
                    q_colors = ["#f5a623"] * len(q_vals)
                else:
                    q_colors = q_vals
                fig_sb.add_trace(go.Bar(
                    x=df_s["Stars"], y=df_s["Repo"], orientation="h",
                    marker=dict(color=q_colors, colorscale=AMBER_SCALE, line=dict(width=0)),
                    hovertemplate="<b>%{y}</b><br>⭐ %{x}<extra></extra>"))
                fig_sb.update_layout(**PLOT_BASE, height=360,
                    xaxis=dict(showgrid=False,showticklabels=False,zeroline=False),
                    yaxis=dict(showgrid=False,tickfont=dict(color="#f0ead6",size=11)))
                st.plotly_chart(fig_sb)
            else:
                st.info("No starred repos yet.")

        with t_a:
            df_act = pd.DataFrame([{
                "Repo":r["name"],
                "Updated":(r.get("pushed_at") or r.get("updated_at",""))[:10],
                "Stars":max(r["stars"],1),
                "Quality":r["quality_score"],
            } for r in scored_r[:20] if r.get("pushed_at") or r.get("updated_at")])
            if not df_act.empty:
                df_act["Updated"] = pd.to_datetime(df_act["Updated"])
                fig_sc = px.scatter(df_act, x="Updated", y="Quality",
                    size="Stars", size_max=28, hover_name="Repo",
                    color="Quality", color_continuous_scale=AMBER_SCALE)
                fig_sc.update_layout(**PLOT_BASE, height=360, coloraxis_showscale=False,
                    xaxis=dict(showgrid=False,tickfont=dict(color="#8a8070"),zeroline=False),
                    yaxis=dict(showgrid=True,gridcolor="rgba(245,166,35,0.05)",
                               tickfont=dict(color="#8a8070"),
                               title=dict(text="Quality Score",font=dict(color="#4a4438",size=10))))
                fig_sc.update_traces(marker=dict(line=dict(width=1,color="rgba(245,166,35,0.3)")))
                st.plotly_chart(fig_sc)

    # ── § 06 PORTFOLIO ───────────────────────────────────────────────────────
    st.markdown("""<div class="sec-header">
      <span class="sec-num">06</span>
      <span class="sec-label">Portfolio Score</span>
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)

    ps    = portfolio["portfolio_score"]
    grade = "A" if ps>=80 else "B" if ps>=65 else "C" if ps>=50 else "D" if ps>=35 else "F"

    g_col, str_col, wk_col = st.columns([2, 3, 3])

    with g_col:
        fig_g = go.Figure()
        fig_g.add_trace(go.Pie(
            values=[ps, 100-ps], labels=["Score",""],
            hole=0.72,
            marker=dict(colors=["#f5a623","#18160f"], line=dict(color="#0e0c09",width=3)),
            textinfo="none", hoverinfo="none", sort=False))
        fig_g.add_annotation(text=f"<b>{ps}</b>", x=0.5, y=0.55, showarrow=False,
            font=dict(size=36, color="#f0ead6", family="Fira Code"))
        fig_g.add_annotation(text="/ 100", x=0.5, y=0.35, showarrow=False,
            font=dict(size=12, color="#4a4438", family="Fira Code"))
        fig_g.update_layout(paper_bgcolor=_T, showlegend=False,
            height=190, margin=dict(l=0,r=0,t=0,b=0))
        st.plotly_chart(fig_g)
        st.markdown(f"""
        <div class="grade-display">
          <div class="grade-letter grade-{grade}">{grade}</div>
          <div class="grade-sublabel">Portfolio Grade</div>
        </div>""", unsafe_allow_html=True)

    with str_col:
        items = "".join(
            f'<div class="sw-item"><span class="sw-item-icon" style="color:var(--sage);">▲</span>{s}</div>'
            for s in portfolio["strengths"]
        ) or '<div class="sw-item" style="color:var(--faint);font-style:italic;">Keep building — strengths will emerge!</div>'
        st.markdown(f"""
        <div class="sw-section">
          <div class="sw-header sw-header-s">✓ &nbsp; Strengths</div>{items}
        </div>""", unsafe_allow_html=True)

    with wk_col:
        items = "".join(
            f'<div class="sw-item"><span class="sw-item-icon" style="color:var(--coral);">▼</span>{w}</div>'
            for w in portfolio["weaknesses"]
        ) or '<div class="sw-item" style="color:var(--sage);font-style:italic;">No major weaknesses — great work!</div>'
        st.markdown(f"""
        <div class="sw-section">
          <div class="sw-header sw-header-w">⚠ &nbsp; Areas to Improve</div>{items}
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="summary-bar">
      <div class="sum-item"><div class="sum-val">{ps}</div><div class="sum-key">Portfolio Score</div></div>
      <div class="sum-item"><div class="sum-val">{portfolio['original_repos']}</div><div class="sum-key">Original Repos</div></div>
      <div class="sum-item"><div class="sum-val">{portfolio['total_stars']:,}</div><div class="sum-key">Total Stars</div></div>
      <div class="sum-item"><div class="sum-val">{portfolio['total_forks']:,}</div><div class="sum-key">Total Forks</div></div>
      <div class="sum-item"><div class="sum-val">{portfolio['skill_diversity']}</div><div class="sum-key">Skills</div></div>
    </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-top:3rem;padding-top:1.2rem;
                border-top:1px solid rgba(245,166,35,0.08);
                display:flex;justify-content:space-between;flex-wrap:wrap;gap:.5rem;">
      <span style="font-family:'Fira Code',monospace;font-size:.7rem;color:#4a4438;">
        ◈ GitInsight &nbsp;·&nbsp; GitHub Developer Skill Analyzer
      </span>
      <span style="font-family:'Fira Code',monospace;font-size:.7rem;color:#4a4438;">
        GitHub REST API v3 &nbsp;·&nbsp; Streamlit &nbsp;·&nbsp; Plotly
      </span>
    </div>""", unsafe_allow_html=True)

elif go_btn and not username.strip():
    st.warning("⚠ Please enter a GitHub username.")

else:
    st.markdown("""
    <div class="landing">
      <p class="landing-hint">// enter a username above to begin analysis</p>
      <div class="feature-grid">
        <div class="feat-card">
          <span class="feat-icon">◈</span>
          <div class="feat-title">Skill Profiling</div>
          <div class="feat-desc">Extracts languages, frameworks, and tools from repo metadata with multi-signal weighting.</div>
        </div>
        <div class="feat-card">
          <span class="feat-icon">◎</span>
          <div class="feat-title">Role Matching</div>
          <div class="feat-desc">Compares your stack against 12 career roles and ranks by Jaccard similarity score.</div>
        </div>
        <div class="feat-card">
          <span class="feat-icon">◐</span>
          <div class="feat-title">Portfolio Score</div>
          <div class="feat-desc">Composite 0–100 score across quantity, quality, skill diversity, and community signal.</div>
        </div>
        <div class="feat-card">
          <span class="feat-icon">◑</span>
          <div class="feat-title">Repo Analysis</div>
          <div class="feat-desc">Individual quality scores for every repo based on stars, recency, docs, and metadata.</div>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)