from __future__ import annotations

import pandas as pd
import streamlit as st

from scrapex.database import add_log, initialize_database
from scrapex.auth import initialize_auth_tables, create_account, authenticate
from scrapex.admin import admin_password_configured, verify_admin_password, show_admin_dashboard
from scrapex.scraper import ScrapeError, scrape_books
from scrapex.intelligence import (
    show_analyzer,
    show_business_intelligence,
    show_price_tracker,
    show_public_datasets,
    show_smart_reports,
    show_private_workspace,
)
from scrapex.jobs import show_sri_lanka_jobs

st.set_page_config(
    page_title="SCRAPEX-LK | Data Intelligence",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .stApp { background: #0b1020; }
      [data-testid="stSidebar"] { background: #111a30; }
      .hero {
        padding: 1.5rem 1.7rem; border: 1px solid #243657;
        border-radius: 18px; background: linear-gradient(120deg,#14294a,#142039);
        margin-bottom: 1rem;
      }
      .hero h1 { color: #f5f8ff; margin: 0; font-size: 2.1rem; }
      .hero p { color: #a9bad5; margin: .4rem 0 0; }
      .muted { color: #91a4c4; font-size: .9rem; }
      div[data-testid="stMetric"] {
        background: #121d33; border: 1px solid #243657;
        padding: 14px; border-radius: 14px;
      }
      .feature {
        background: #121d33; border: 1px solid #243657;
        padding: 1rem; border-radius: 14px; min-height: 125px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

initialize_database()
initialize_auth_tables()

# Guest mode: visitors can explore public tools without signing in.
current_user = st.session_state.get("scrapex_user")

def show_account_gate(context_title: str = "Sign in to continue") -> bool:
    st.markdown("### 🔐 " + context_title)
    st.caption("Create a free SCRAPEX-LK account or sign in to use private account features.")
    login_tab, register_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("scrapex_login"):
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if login_submit:
            user = authenticate(login_username, login_password)
            if user:
                st.session_state["scrapex_user"] = user
                st.session_state["scrapex_login_notice"] = f"Welcome back, {user['username']}! You are now signed in."
                st.rerun()
            else:
                st.error("Username or password is incorrect.")
    with register_tab:
        with st.form("scrapex_register"):
            new_username = st.text_input("Choose a username (3–32 characters)", key="new_username")
            new_password = st.text_input("Choose a password (at least 12 characters)", type="password", key="new_password")
            confirm_password = st.text_input("Confirm password", type="password", key="confirm_password")
            register_submit = st.form_submit_button("Create account", type="primary", use_container_width=True)
        if register_submit:
            if new_password != confirm_password:
                st.error("The passwords do not match.")
            else:
                try:
                    ok, message = create_account(new_username, new_password)
                    if ok:
                        # Sign in immediately after successful registration. This avoids
                        # users having to re-enter credentials and confirms the account
                        # can be read back from the database.
                        user = authenticate(new_username, new_password)
                        if user:
                            st.session_state["scrapex_user"] = user
                            st.session_state["scrapex_login_notice"] = (
                                f"Account created successfully. Welcome, {user['username']}!"
                            )
                            st.rerun()
                        else:
                            st.error(
                                "Account creation was reported as successful, but the new "
                                "account could not be read back. Please refresh and try again."
                            )
                    else:
                        st.error(message)
                except Exception as exc:
                    st.error("Account could not be created because the database returned an error.")
                    st.caption(f"Technical detail: {type(exc).__name__}: {exc}")
    st.info("No email verification or password recovery is available in this demo. Use a unique password.")
    return False

PAGES = [
    "Overview",
    "My Private Workspace",
    "CSV / Excel Analyzer",
    "Business Intelligence",
    "Price Tracker",
    "Public Datasets",
    "Smart Reports",
    "Sri Lanka Jobs & Companies",
    "Scrape Books (Demo)",
    "Admin Dashboard",
]

with st.sidebar:
    st.markdown("## 🕸️ SCRAPEX-LK")
    st.caption("Web Data Intelligence Platform")
    if current_user:
        st.caption(f"Signed in as: {current_user['username']}")
        if st.button("Sign out", use_container_width=True):
            st.session_state.pop("scrapex_user", None)
            st.rerun()
    else:
        st.caption("Browsing as guest")
    st.divider()
    page = st.radio("WORKSPACE", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("Browse freely. Sign in only when you need private account features.")
    st.caption("Version 2.1 · Accounts & Private Workspace")


# Keep a visible confirmation after Streamlit reruns, including on mobile browsers.
if st.session_state.get("scrapex_login_notice"):
    st.success(st.session_state.pop("scrapex_login_notice"))
elif current_user:
    st.success(f"Signed in as **{current_user['username']}** · Your private account features are available.")

def header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def show_overview() -> None:
    if current_user:
        header(
            f"Welcome back, {current_user['username']} 👋",
            "Your SCRAPEX-LK workspace is ready. Choose a tool below to explore, analyse and manage data.",
        )
    else:
        header(
            "Welcome to SCRAPEX-LK",
            "A data analysis workspace for everyone. Explore the tools and sign in only when you need account features.",
        )

    st.markdown("### Your data workspace")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="feature"><h3>📊 Dataset Analysis</h3><p>Upload CSV or Excel files, inspect data quality, explore distributions and create charts.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="feature"><h3>💼 Business Intelligence</h3><p>Explore business data, compare categories and discover useful trends.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="feature"><h3>🔒 Private Workspace</h3><p>Keep your own datasets and price records organised under your account.</p></div>', unsafe_allow_html=True)

    st.markdown("### Quick access")
    q1, q2, q3 = st.columns(3)
    with q1:
        if st.button("📁 Open Private Workspace", use_container_width=True):
            st.session_state["workspace_page"] = "My Private Workspace"
            st.rerun()
    with q2:
        if st.button("📈 Open Data Analyzer", use_container_width=True):
            st.session_state["workspace_page"] = "CSV / Excel Analyzer"
            st.rerun()
    with q3:
        if st.button("💼 Sri Lanka Jobs", use_container_width=True):
            st.session_state["workspace_page"] = "Sri Lanka Jobs & Companies"
            st.rerun()

    st.divider()
    st.markdown("### All platform tools")
    tools = [
        ("My Private Workspace", "Save, view, download and manage your account's datasets."),
        ("CSV / Excel Analyzer", "Analyse CSV, XLSX, XLS and JSON files with charts and data-quality checks."),
        ("Business Intelligence", "Review business metrics, grouped results and trends."),
        ("Price Tracker", "Record and analyse price observations privately in your account."),
        ("Public Datasets", "Explore datasets intentionally shared with other app visitors."),
        ("Smart Reports", "Generate downloadable reports from uploaded files."),
        ("Sri Lanka Jobs & Companies", "Explore the Sri Lankan jobs and company research section."),
        ("Scrape Books (Demo)", "Try the sample catalogue data demonstration."),
    ]
    for name, description in tools:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(description)


def show_scraper() -> None:
    header(
        "Books to Scrape — Demo",
        "An optional sample-data demonstration, separate from your uploaded datasets.",
    )
    st.warning(
        "This demo only collects sample catalogue data from the public Books to Scrape training website. "
        "It does not analyse visitors' personal files or represent a real business dataset."
    )
    pages = st.slider("Catalogue pages", min_value=1, max_value=5, value=2)
    if st.button("▶ Start demo scrape", type="primary", use_container_width=True):
        with st.spinner("Collecting public demo records..."):
            try:
                records = scrape_books(max_pages=pages)
                add_log("Demo catalogue scrape", f"Fetched {len(records)} sample records across up to {pages} pages.")
                st.success(f"Demo complete: collected {len(records)} sample records.")
                st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
            except (ScrapeError, ValueError) as exc:
                add_log("Demo catalogue scrape", str(exc), "Failed")
                st.error(str(exc))
            except Exception as exc:
                add_log("Demo catalogue scrape", f"Unexpected error: {exc}", "Failed")
                st.error(f"Unexpected error: {exc}")


if st.session_state.get("workspace_page"):
    page = st.session_state.pop("workspace_page")

if page == "Overview":
    show_overview()
elif page == "My Private Workspace":
    if current_user:
        show_private_workspace(current_user)
    else:
        st.markdown('<div class="hero"><h1>🔒 My Private Workspace</h1><p>Sign in is required only when you want to save and access your private datasets.</p></div>', unsafe_allow_html=True)
        show_account_gate("Sign in to save private datasets")
elif page == "CSV / Excel Analyzer":
    if current_user:
        show_analyzer()
    else:
        header("CSV / Excel Analyzer", "Sign in only when you are ready to upload a dataset for analysis.")
        show_account_gate("Sign in to upload and analyze data")
elif page == "Business Intelligence":
    if current_user:
        show_business_intelligence()
    else:
        header("Business Intelligence", "Sign in when you are ready to upload a business dataset.")
        show_account_gate("Sign in to upload business data")
elif page == "Price Tracker":
    if current_user:
        show_price_tracker(current_user)
    else:
        st.markdown('<div class="hero"><h1>🔒 My Private Price Tracker</h1><p>Your price records are private to your account.</p></div>', unsafe_allow_html=True)
        show_account_gate("Sign in to use your private Price Tracker")
elif page == "Public Datasets":
    if current_user:
        show_public_datasets()
    else:
        header("Public Dataset Library", "Sign in is required to publish a dataset. Public library access is available after sign-in in this demo.")
        show_account_gate("Sign in to publish datasets")
elif page == "Smart Reports":
    if current_user:
        show_smart_reports()
    else:
        header("Smart Reports", "Sign in when you are ready to upload a file and generate a report.")
        show_account_gate("Sign in to upload files and generate reports")
elif page == "Sri Lanka Jobs & Companies":
    show_sri_lanka_jobs()
elif page == "Scrape Books (Demo)":
    show_scraper()
elif page == "Admin Dashboard":
    if st.session_state.get("scrapex_is_admin"):
        show_admin_dashboard()
        if st.button("Admin sign out", key="admin_signout"):
            st.session_state.pop("scrapex_is_admin", None)
            st.rerun()
    else:
        header("SCRAPEX-LK Admin", "Restricted platform administration.")
        if not admin_password_configured():
            st.error("Admin access is not configured. Add SCRAPEX_ADMIN_PASSWORD to Streamlit App Secrets (minimum 16 characters).")
        else:
            with st.form("scrapex_admin_login"):
                admin_password = st.text_input("Admin password", type="password")
                admin_submit = st.form_submit_button("Open Admin Dashboard", type="primary", use_container_width=True)
            if admin_submit:
                if verify_admin_password(admin_password):
                    st.session_state["scrapex_is_admin"] = True
                    st.rerun()
                else:
                    st.error("Admin password is incorrect.")

st.markdown(
    '<p class="muted">SCRAPEX-LK · Independent data analysis tools for learning, exploration and portfolio demonstration.</p>',
    unsafe_allow_html=True,
)
