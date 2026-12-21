from __future__ import annotations

import pandas as pd
import streamlit as st

from scrapex.database import add_log, initialize_database
from scrapex.auth import initialize_auth_tables
from scrapex.admin import admin_password_configured, verify_admin_password, show_admin_dashboard
from scrapex.scraper import ScrapeError, scrape_books
from scrapex.intelligence import show_analyzer, show_business_intelligence, show_smart_reports
from scrapex.jobs import show_sri_lanka_jobs

st.set_page_config(
    page_title="SCRAPEX-LK | Open Data Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --lime:#b7f34a; --yellow:#ffe45c; --ink:#101a16; --panel:#182820; --muted:#b9cbbd; }
.stApp { background: radial-gradient(ellipse at 8% 0%,#344b23 0%,transparent 35%), linear-gradient(145deg,#0b1711,#13251a 55%,#101b16); color:#f4ffe9; font-family:'DM Sans',sans-serif; }

/* Full-page cinematic 3D data-world background */
.stApp {
  position: relative;
  isolation: isolate;
  overflow-x: hidden;
  background: #07110e !important;
}
.stApp::before {
  content: "";
  position: fixed;
  inset: -18%;
  z-index: -2;
  pointer-events: none;
  background:
    radial-gradient(ellipse at 18% 22%, rgba(76, 190, 100, .30), transparent 27%),
    radial-gradient(ellipse at 82% 18%, rgba(100, 65, 190, .25), transparent 25%),
    radial-gradient(ellipse at 70% 78%, rgba(18, 135, 110, .24), transparent 30%),
    radial-gradient(ellipse at 35% 85%, rgba(180, 230, 70, .13), transparent 25%),
    linear-gradient(135deg, #07110e 0%, #10231d 48%, #090f1c 100%);
  background-size: 150% 150%;
  animation: dataNebulaDrift 22s ease-in-out infinite alternate;
  transform: translate3d(0,0,0) scale(1.04);
}
.stApp::after {
  content: "";
  position: fixed;
  left: -25%;
  right: -25%;
  bottom: -34vh;
  height: 78vh;
  z-index: -1;
  pointer-events: none;
  transform-origin: center top;
  transform: perspective(520px) rotateX(61deg);
  background-image:
    linear-gradient(rgba(150, 232, 103, .23) 1px, transparent 1px),
    linear-gradient(90deg, rgba(150, 232, 103, .20) 1px, transparent 1px);
  background-size: 58px 58px;
  -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 28%, #000 75%, transparent 100%);
  mask-image: linear-gradient(to bottom, transparent 0%, #000 28%, #000 75%, transparent 100%);
  animation: cyberGridFlow 13s linear infinite;
  filter: drop-shadow(0 0 12px rgba(119, 226, 100, .18));
}
@keyframes dataNebulaDrift {
  0% { background-position: 0% 20%; filter: hue-rotate(0deg) brightness(.88); }
  50% { background-position: 65% 55%; filter: hue-rotate(13deg) brightness(1.08); }
  100% { background-position: 100% 80%; filter: hue-rotate(-9deg) brightness(.94); }
}
@keyframes cyberGridFlow {
  from { background-position: 0 0, 0 0; }
  to { background-position: 0 116px, 116px 0; }
}
/* Keep the app controls and content above the animated background */
[data-testid="stAppViewContainer"] > .main,
[data-testid="stSidebar"] {
  position: relative;
  z-index: 1;
}
[data-testid="stSidebar"] { z-index: 2; }
[data-testid="stAppViewContainer"] > .main {
  background: transparent !important;
}
@media (max-width: 700px) {
  .stApp::after { opacity: .48; background-size: 42px 42px; }
}
@media (prefers-reduced-motion: reduce) {
  .stApp::before, .stApp::after { animation: none !important; }
}
[data-testid="stSidebar"] { background:linear-gradient(180deg,#17291d,#101b15); border-right:1px solid #54743b; }
[data-testid="stSidebar"] * { color:#efffdf; }
.hero { position:relative; overflow:hidden; padding:30px 32px; border:1px solid #a4d94b; border-radius:24px; background:linear-gradient(120deg,rgba(174,230,63,.22),rgba(255,224,76,.12),rgba(26,65,42,.9)); box-shadow:0 18px 42px rgba(0,0,0,.32),inset 0 1px 0 rgba(255,255,255,.22); transform:perspective(900px) rotateX(1deg); margin:8px 0 22px; }
.hero:after { content:""; position:absolute; width:230px;height:230px;right:-60px;top:-100px;border-radius:50%;background:radial-gradient(circle,rgba(255,230,90,.28),transparent 68%); }
.hero h1 { font-family:'Space Grotesk',sans-serif; color:#f6ffdc; font-size:clamp(2rem,4vw,3.1rem); font-weight:700; letter-spacing:-1.5px; margin:0; text-shadow:0 3px 18px #0008; }
.hero p { color:#d9edc9; font-size:1.02rem; margin:9px 0 0; }
.marquee { overflow:hidden; white-space:nowrap; border-block:1px solid #709d3e; background:linear-gradient(90deg,#d4f75b,#f9e65a,#b4ee56); color:#142313; padding:10px 0; border-radius:12px; font-weight:800; letter-spacing:1.2px; margin:0 0 20px; }
.marquee span { display:inline-block; padding-left:100%; animation:scrapex-marquee 24s linear infinite; }
@keyframes scrapex-marquee { from{transform:translateX(0)} to{transform:translateX(-100%)} }
.feature { min-height:155px; padding:20px; border:1px solid #527c39; border-radius:20px; background:linear-gradient(145deg,#263d2b,#15271d); box-shadow:0 12px 25px #0005,inset 0 1px 0 #ffffff20; transition:transform .25s,box-shadow .25s; }
.feature:hover { transform:translateY(-7px) rotateX(2deg); box-shadow:0 20px 34px #0008,0 0 18px #b7f34a25; }
.feature h3 { color:#e7ffad; font-family:'Space Grotesk',sans-serif; }
.feature p { color:#c2d4c0; }
div[data-testid="stMetric"] { background:linear-gradient(145deg,#263c2b,#14251c); border:1px solid #668d43; padding:15px; border-radius:16px; box-shadow:0 8px 18px #0004; }
div[data-testid="stMetric"] label,div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#eaffbd; }
.stButton>button,.stDownloadButton>button { border:1px solid #b7e85b; border-radius:12px; background:linear-gradient(120deg,#d7f66a,#a9df47); color:#142313; font-weight:800; box-shadow:0 5px 0 #587d2d,0 10px 18px #0004; transition:all .18s; }
.stButton>button:hover,.stDownloadButton>button:hover { transform:translateY(-2px); box-shadow:0 7px 0 #587d2d,0 14px 20px #0005; color:#142313; }
[data-testid="stFileUploader"] { background:#1b3022; border:1px dashed #a8d94e; border-radius:16px; padding:12px; }
[data-testid="stDataFrame"],[data-testid="stTable"] { border:1px solid #53753d; border-radius:12px; overflow:hidden; }
h1,h2,h3 { color:#edffcb; font-family:'Space Grotesk',sans-serif; }
p,li,label { color:#e2efdc; }
.muted { color:#a8c1a9; font-size:.9rem; text-align:center; padding:18px; }
div[data-testid="stAlert"] { border-radius:14px; }

/* Extra depth, glow and a custom high-contrast pointer */
html, body, .stApp, [data-testid="stAppViewContainer"] {
  cursor: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='32' height='32' viewBox='0 0 32 32'%3E%3Cpath d='M5 2 L5 25 L11 19 L16 29 L21 26 L16 16 L25 16 Z' fill='%23d7ff55' stroke='%23132318' stroke-width='2' stroke-linejoin='round'/%3E%3C/svg%3E") 5 2, auto;
}
a, button, [role="button"], input, select, textarea, [data-testid="stFileUploader"] button, label {
  cursor: pointer !important;
}

/* Make the three overview action buttons readable inside bright cards */
.stButton > button,
.stButton > button *,
.stDownloadButton > button,
.stDownloadButton > button * {
  color: #142313 !important;
  -webkit-text-fill-color: #142313 !important;
  font-weight: 800 !important;
}
.stButton > button p,
.stDownloadButton > button p {
  color: #142313 !important;
}
/* Larger, clearer sidebar navigation with a generous click target */
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
  gap: 9px !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
  display: flex !important;
  align-items: center !important;
  min-height: 48px !important;
  padding: 10px 13px !important;
  margin: 2px 0 !important;
  border: 1px solid #47663a !important;
  border-radius: 13px !important;
  background: linear-gradient(135deg, #203a29, #172b20) !important;
  box-shadow: 0 4px 10px #0004 !important;
  transition: all .2s ease !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label p {
  color: #efffdf !important;
  font-family: 'Space Grotesk', sans-serif !important;
  font-size: 1.02rem !important;
  font-weight: 700 !important;
  letter-spacing: .15px !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
  transform: translateX(4px) scale(1.015) !important;
  border-color: #d7f66a !important;
  background: linear-gradient(135deg, #35532e, #203b29) !important;
  box-shadow: 0 7px 16px #0006, 0 0 13px #b7f34a30 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
  border-color: #d7f66a !important;
  background: linear-gradient(120deg, #d7f66a, #a9df47) !important;
  box-shadow: 0 5px 0 #587d2d, 0 9px 18px #0005 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) p {
  color: #142313 !important;
  -webkit-text-fill-color: #142313 !important;
  font-weight: 800 !important;
}
.feature {
  transform-style: preserve-3d;
  perspective: 900px;
  animation: cardFloat 5.5s ease-in-out infinite;
}
.feature:nth-child(2) { animation-delay: .45s; }
.feature:nth-child(3) { animation-delay: .9s; }
.feature:hover {
  transform: perspective(900px) translateY(-10px) rotateX(5deg) rotateY(-3deg) scale(1.025);
  border-color: #e4ff70;
  box-shadow: 0 24px 42px #0009, 0 0 26px #c6f65a55, inset 0 1px 0 #ffffff40;
}
@keyframes cardFloat {
  0%,100% { translate: 0 0; }
  50% { translate: 0 -4px; }
}
.hero {
  transform-style: preserve-3d;
  animation: heroGlow 6s ease-in-out infinite alternate;
}
@keyframes heroGlow {
  from { box-shadow: 0 16px 36px #0006, 0 0 8px #b7f34a20, inset 0 1px 0 #ffffff25; }
  to { box-shadow: 0 22px 48px #0008, 0 0 28px #b7f34a48, inset 0 1px 0 #ffffff35; }
}
.stButton>button, .stDownloadButton>button {
  transform: translateZ(0);
  transition: transform .2s ease, box-shadow .2s ease, filter .2s ease;
}
.stButton>button:hover, .stDownloadButton>button:hover {
  transform: translateY(-4px) scale(1.025);
  filter: saturate(1.15) brightness(1.05);
}
.stButton>button:active, .stDownloadButton>button:active {
  transform: translateY(1px) scale(.985);
}
/* Yellow notice cards now use dark ink for readable text */
div[data-testid="stAlert"] {
  background: linear-gradient(135deg,#fff2a8,#ffe36a) !important;
  border: 1px solid #e5bd36 !important;
  box-shadow: 0 10px 22px #0005, inset 0 1px 0 #ffffffb8 !important;
  color: #192313 !important;
}
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] label,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] div,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] strong {
  color: #192313 !important;
  -webkit-text-fill-color: #192313 !important;
  font-weight: 700 !important;
  opacity: 1 !important;
}
/* Make the account/session note in the sidebar stand out clearly */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #d9f99d !important;
  font-size: .91rem !important;
  font-weight: 700 !important;
  line-height: 1.5 !important;
  letter-spacing: .15px !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
  color: #d9f99d !important;
  -webkit-text-fill-color: #d9f99d !important;
  font-weight: 700 !important;
}
/* High-contrast highlighted notices: bright text on a deep violet panel */
div[data-testid="stAlert"] {
  background: linear-gradient(135deg,#39205f,#24143f) !important;
  border: 1px solid #bd91ff !important;
  border-left: 5px solid #e0bdff !important;
  box-shadow: 0 10px 24px #0007, 0 0 18px #a66cff35, inset 0 1px 0 #ffffff25 !important;
}
div[data-testid="stAlert"] *,
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] label,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
  color: #fff4c9 !important;
  -webkit-text-fill-color: #fff4c9 !important;
  font-weight: 700 !important;
  opacity: 1 !important;
  text-shadow: 0 1px 5px #0008;
}
div[data-testid="stAlert"] svg {
  color: #ffe66d !important;
  fill: #ffe66d !important;
}
div[data-testid="stAlert"] svg { color: #344b16 !important; fill: #344b16 !important; }
[data-testid="stExpander"] {
  border: 1px solid #668d43 !important;
  border-radius: 16px !important;
  background: linear-gradient(145deg,#1d3425,#14251b) !important;
  box-shadow: 0 8px 18px #0004;
}
[data-testid="stExpander"]:hover {
  border-color: #d5f66a !important;
  box-shadow: 0 12px 26px #0006,0 0 15px #b7f34a25;
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
}

</style>
""", unsafe_allow_html=True)

initialize_database()
initialize_auth_tables()  # Legacy admin tables only; visitors do not sign in.

PAGES = [
    "Overview",
    "CSV / Excel Analyzer",
    "Business Intelligence",
    "Smart Reports",
    "Sri Lanka Jobs & Companies",
    "Scrape Books (Demo)",
    "Admin Dashboard",
]

with st.sidebar:
    st.markdown("## 🕸️ SCRAPEX-LK")
    st.caption("OPEN DATA INTELLIGENCE")
    st.markdown("---")
    page = st.radio("EXPLORE", PAGES, label_visibility="collapsed")
    st.markdown("---")
    st.caption("No account • No sign-in • Session-only uploads")
    st.caption("SCRAPEX-LK · 2026")

def header(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def show_marquee():
    st.markdown('<div class="marquee"><span>✦ UPLOAD DATA  ✦ DISCOVER INSIGHTS  ✦ CREATE BEAUTIFUL CHARTS  ✦ SMART BUSINESS REPORTS  ✦ YOUR DATA STAYS IN YOUR SESSION  ✦ SCRAPEX-LK OPEN DATA INTELLIGENCE ✦</span></div>', unsafe_allow_html=True)

def show_overview():
    header("SCRAPEX-LK", "Turn raw files into clear insights. Fast, simple and beautifully visual.")
    show_marquee()
    st.markdown("### ⚡ Explore your data tools")
    c1,c2,c3 = st.columns(3)
    with c1:
        st.markdown('<div class="feature"><h3>📊 Smart Analyzer</h3><p>Upload CSV or Excel files. Explore data quality, distributions, categories and interactive charts.</p></div>',unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="feature"><h3>💼 Business Intelligence</h3><p>Understand totals, averages, category performance and trends with visual reports.</p></div>',unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="feature"><h3>📑 Smart Reports</h3><p>Create a clean PDF summary and download your analysis for later use.</p></div>',unsafe_allow_html=True)
    st.markdown("### 🚀 Start analysing")
    a,b,c=st.columns(3)
    with a:
        if st.button("📁 Upload & Analyse",use_container_width=True):
            st.session_state["scrapex_page"]="CSV / Excel Analyzer"; st.rerun()
    with b:
        if st.button("💼 Business Insights",use_container_width=True):
            st.session_state["scrapex_page"]="Business Intelligence"; st.rerun()
    with c:
        if st.button("📄 Create Report",use_container_width=True):
            st.session_state["scrapex_page"]="Smart Reports"; st.rerun()
    st.info("🔐 No registration or account is needed. Uploaded files are processed for the current app session and are not published to a shared dataset. Download anything you want to keep before leaving.")
    st.markdown("### ✨ Made for data discovery")
    st.write("Use the sidebar to explore job and company information or try the sample Books to Scrape demonstration.")

def show_scraper():
    header("Books to Scrape — Demo","A sample catalogue demonstration, separate from files you upload.")
    show_marquee()
    st.warning("This demo collects sample catalogue data from the public Books to Scrape training website. It does not access your personal files.")
    pages=st.slider("Catalogue pages",min_value=1,max_value=5,value=2)
    if st.button("▶ Start demo scrape",type="primary",use_container_width=True):
        with st.spinner("Collecting public demo records..."):
            try:
                records=scrape_books(max_pages=pages)
                add_log("Demo catalogue scrape",f"Fetched {len(records)} sample records across up to {pages} pages.")
                st.success(f"Demo complete: collected {len(records)} sample records.")
                st.dataframe(pd.DataFrame(records),use_container_width=True,hide_index=True)
            except (ScrapeError,ValueError) as exc:
                add_log("Demo catalogue scrape",str(exc),"Failed"); st.error(str(exc))
            except Exception as exc:
                add_log("Demo catalogue scrape",f"Unexpected error: {exc}","Failed"); st.error(f"Unexpected error: {exc}")

if st.session_state.get("scrapex_page"):
    page=st.session_state.pop("scrapex_page")

if page=="Overview":
    show_overview()
elif page=="CSV / Excel Analyzer":
    header("CSV / EXCEL ANALYZER","Upload a file and explore your data with interactive charts.")
    show_marquee()
    show_analyzer()
elif page=="Business Intelligence":
    header("BUSINESS INTELLIGENCE","Understand your business data through clear metrics and trends.")
    show_marquee()
    show_business_intelligence()
elif page=="Smart Reports":
    header("SMART REPORT GENERATOR","Create downloadable PDF reports from a file you upload.")
    show_marquee()
    show_smart_reports()
elif page=="Sri Lanka Jobs & Companies":
    show_sri_lanka_jobs()
elif page=="Scrape Books (Demo)":
    show_scraper()
elif page=="Admin Dashboard":
    if st.session_state.get("scrapex_is_admin"):
        show_admin_dashboard()
        if st.button("Admin sign out",key="admin_signout"):
            st.session_state.pop("scrapex_is_admin",None); st.rerun()
    else:
        header("SCRAPEX-LK ADMIN","Restricted platform administration.")
        if not admin_password_configured():
            st.error("Admin access is not configured. Add SCRAPEX_ADMIN_PASSWORD to Streamlit App Secrets (minimum 16 characters).")
        else:
            with st.form("scrapex_admin_login"):
                admin_password=st.text_input("Admin password",type="password")
                admin_submit=st.form_submit_button("Open Admin Dashboard",type="primary",use_container_width=True)
            if admin_submit:
                if verify_admin_password(admin_password):
                    st.session_state["scrapex_is_admin"]=True; st.rerun()
                else: st.error("Admin password is incorrect.")

st.markdown('<p class="muted">SCRAPEX-LK · OPEN DATA INTELLIGENCE · Independent data analysis tools</p>',unsafe_allow_html=True)
