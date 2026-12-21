from __future__ import annotations

import pandas as pd
import streamlit as st

from scrapex.database import add_log, initialize_database\nfrom scrapex.auth import initialize_auth_tables, create_account, authenticate
from scrapex.scraper import ScrapeError, scrape_books
from scrapex.intelligence import (
    show_analyzer,
    show_business_intelligence,
    show_price_tracker,
    show_public_datasets,
    show_smart_reports,
)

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

PAGES = [
    "Overview",
    "CSV / Excel Analyzer",
    "Business Intelligence",
    "Price Tracker",
    "Public Datasets",
    "Smart Reports",
    "Scrape Books (Demo)",
]

with st.sidebar:
    st.markdown("## 🕸️ SCRAPEX-LK")
    st.caption("Web Data Intelligence Platform")
    page = st.radio("WORKSPACE", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("Upload your own CSV, Excel or JSON files to begin analysing.")
    st.caption("Version 2.0 · Community Data Tools")


def header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def show_overview() -> None:
    header(
        "Welcome to SCRAPEX-LK",
        "A data analysis workspace for everyone. Bring your own dataset and turn it into useful insights.",
    )
    st.markdown("### Start with your own data")
    st.write(
        "Upload a CSV, Excel or JSON file in **CSV / Excel Analyzer**. "
        "The analysis is performed on the file you upload for your current session; "
        "your uploaded file is not automatically added to the public dataset library."
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="feature"><h3>📊 Dataset Analysis</h3><p>Explore rows, columns, missing values, duplicates, distributions and charts.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="feature"><h3>💼 Business Insights</h3><p>Review sales, revenue, costs, categories and time-based trends.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="feature"><h3>📈 Price Tracking</h3><p>Record price observations and compare changes over time.</p></div>', unsafe_allow_html=True)
    st.divider()
    st.markdown("### Available tools")
    st.write(
        "- **CSV / Excel Analyzer:** upload CSV, XLSX, XLS or JSON files for data-quality checks and visualisations.\n"
        "- **Business Intelligence:** analyse numeric business data, group results and view trend estimates.\n"
        "- **Price Tracker:** record and chart dated price observations.\n"
        "- **Public Datasets:** voluntarily publish datasets that are safe to share, or explore community uploads.\n"
        "- **Smart Reports:** create downloadable PDF reports from your own uploaded files.\n"
        "- **Scrape Books (Demo):** an optional demonstration using the public Books to Scrape training catalogue."
    )
    st.info(
        "Privacy note: uploaded files in the Analyzer, Business Intelligence and Smart Reports "
        "are processed for the current session and are not automatically published. "
        "Only use the Public Datasets page when you intentionally want to share a dataset."
    )
    if st.button("Open CSV / Excel Analyzer", type="primary", use_container_width=True):
        st.session_state["workspace_page"] = "CSV / Excel Analyzer"
        st.rerun()


def show_scraper() -> None:
    header(
        "Books to Scrape — Demo",
        "An optional sample-data demonstration. This is separate from analysing your own uploaded files.",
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


# Support the Overview button without changing Streamlit's normal navigation.
if st.session_state.get("workspace_page"):
    page = st.session_state.pop("workspace_page")

if page == "Overview":
    show_overview()
elif page == "CSV / Excel Analyzer":
    show_analyzer()
elif page == "Business Intelligence":
    show_business_intelligence()
elif page == "Price Tracker":
    show_price_tracker()
elif page == "Public Datasets":
    show_public_datasets()
elif page == "Smart Reports":
    show_smart_reports()
elif page == "Scrape Books (Demo)":
    show_scraper()

st.markdown(
    '<p class="muted">SCRAPEX-LK · Independent data analysis tools for learning, exploration and community use.</p>',
    unsafe_allow_html=True,
)
