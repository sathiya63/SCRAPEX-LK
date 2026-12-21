from __future__ import annotations

import io
import json
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import streamlit as st

from scrapex.database import (
    add_log,
    clear_products,
    initialize_database,
    load_logs,
    load_products,
    save_products,
)
from scrapex.scraper import ScrapeError, scrape_books

st.set_page_config(
    page_title="SCRAPEX-LK | Web Data Intelligence",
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
    </style>
    """,
    unsafe_allow_html=True,
)

initialize_database()

with st.sidebar:
    st.markdown("## 🕸️ SCRAPEX-LK")
    st.caption("Web Data Intelligence Platform")
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Scrape Books", "Import Data", "Data Explorer", "Automation Logs"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Training source**")
    st.caption("Books to Scrape — a public demo catalogue")
    st.markdown("[Open training website](https://books.toscrape.com/)")
    st.caption("Version 1.0.0 · Educational portfolio project")


def header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def current_data() -> pd.DataFrame:
    return load_products()


def show_overview() -> None:
    header("Data Intelligence Overview", "Collect, organise and explore structured product data.")
    df = current_data()
    total = len(df)
    avg_price = float(df["price"].dropna().mean()) if total and df["price"].notna().any() else 0
    categories = int(df["category"].nunique()) if total else 0
    logs = load_logs(1000)
    successful_runs = int((logs["status"] == "Success").sum()) if not logs.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Stored records", f"{total:,}")
    c2.metric("Average price", f"£{avg_price:,.2f}" if total else "—")
    c3.metric("Categories", categories)
    c4.metric("Successful activities", successful_runs)

    if df.empty:
        st.info("Your database is empty. Open **Scrape Books** to collect your first sample dataset.")
        return

    left, right = st.columns(2)
    with left:
        st.subheader("Price distribution")
        st.plotly_chart(
            px.histogram(df, x="price", nbins=18, title="Book prices", color_discrete_sequence=["#4f9cf9"]),
            use_container_width=True,
        )
    with right:
        st.subheader("Ratings")
        rating_counts = df["rating"].value_counts().rename_axis("Rating").reset_index(name="Books")
        st.plotly_chart(
            px.bar(rating_counts, x="Rating", y="Books", title="Books by rating"),
            use_container_width=True,
        )
    st.subheader("Recently collected records")
    st.dataframe(df.head(8), use_container_width=True, hide_index=True)


def show_scraper() -> None:
    header("Catalogue Scraper", "Collect sample product records from the Books to Scrape training website.")
    st.warning(
        "This demo scraper is limited to the public Books to Scrape training catalogue. "
        "It uses ordinary requests, a short delay and a maximum of five pages."
    )
    pages = st.slider("Catalogue pages", min_value=1, max_value=5, value=2)
    if st.button("▶ Start scraping", type="primary", use_container_width=True):
        with st.spinner("Collecting catalogue records..."):
            try:
                records = scrape_books(max_pages=pages)
                changed = save_products(records)
                add_log("Catalogue scrape", f"Fetched {len(records)} records across up to {pages} pages.")
                st.success(f"Completed. Processed {len(records)} records; database updated ({changed} row operations).")
                st.session_state["last_scrape_preview"] = records[:10]
            except (ScrapeError, ValueError) as exc:
                add_log("Catalogue scrape", str(exc), "Failed")
                st.error(str(exc))
            except Exception as exc:
                add_log("Catalogue scrape", f"Unexpected error: {exc}", "Failed")
                st.error(f"Unexpected error: {exc}")

    preview = st.session_state.get("last_scrape_preview", [])
    if preview:
        st.subheader("Latest scrape preview")
        st.dataframe(pd.DataFrame(preview), use_container_width=True, hide_index=True)


def show_import() -> None:
    header("Import Dataset", "Bring your own CSV or JSON records into the local SQLite database.")
    uploaded = st.file_uploader("Choose a CSV or JSON file", type=["csv", "json"])
    if uploaded is None:
        st.caption("Expected columns: title, price, rating, stock, category, url. Missing optional fields are filled automatically.")
        return
    try:
        if uploaded.name.lower().endswith(".csv"):
            frame = pd.read_csv(uploaded)
        else:
            frame = pd.read_json(uploaded)
        required = {"title", "url"}
        missing = required - set(frame.columns)
        if missing:
            st.error("Missing required columns: " + ", ".join(sorted(missing)))
            return
        frame = frame.copy()
        defaults = {
            "price": None,
            "rating": "Unknown",
            "stock": "Unknown",
            "category": "Uncategorised",
        }
        for column, default in defaults.items():
            if column not in frame:
                frame[column] = default
        frame["scraped_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        frame["price"] = pd.to_numeric(frame["price"], errors="coerce")
        st.subheader("Import preview")
        st.dataframe(frame.head(20), use_container_width=True, hide_index=True)
        if st.button("Import records", type="primary"):
            records = frame[["title", "price", "rating", "stock", "category", "url", "scraped_at"]].fillna("").to_dict("records")
            count = save_products(records)
            add_log("Dataset import", f"Imported or updated {len(records)} rows from {uploaded.name}.")
            st.success(f"Import complete. Processed {len(records)} records ({count} row operations).")
    except (ValueError, json.JSONDecodeError) as exc:
        st.error(f"Could not read this file: {exc}")


def show_explorer() -> None:
    header("Data Explorer", "Search, filter and export the records stored in your database.")
    df = current_data()
    if df.empty:
        st.info("No records available yet. Scrape the training catalogue or import a dataset.")
        return
    search = st.text_input("Search titles or categories")
    ratings = sorted(df["rating"].dropna().unique().tolist())
    chosen_ratings = st.multiselect("Filter by rating", ratings, default=ratings)
    filtered = df[df["rating"].isin(chosen_ratings)]
    if search:
        mask = (
            filtered["title"].astype(str).str.contains(search, case=False, na=False)
            | filtered["category"].astype(str).str.contains(search, case=False, na=False)
        )
        filtered = filtered[mask]
    st.caption(f"{len(filtered):,} matching records")
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    json_bytes = filtered.to_json(orient="records", indent=2).encode("utf-8")
    c1, c2 = st.columns(2)
    c1.download_button("⬇ Download CSV", csv_bytes, "scrapex_export.csv", "text/csv", use_container_width=True)
    c2.download_button("⬇ Download JSON", json_bytes, "scrapex_export.json", "application/json", use_container_width=True)
    st.divider()
    if st.button("Clear stored product records", type="secondary"):
        clear_products()
        add_log("Database maintenance", "Cleared all stored product records.")
        st.success("Product records cleared. Refresh the page to update the view.")


def show_logs() -> None:
    header("Automation & Activity Logs", "Review recent scraper and data-management activity.")
    logs = load_logs(200)
    if logs.empty:
        st.info("No activity has been recorded yet.")
    else:
        st.dataframe(logs, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇ Export activity log",
            logs.to_csv(index=False).encode("utf-8"),
            "scrapex_activity_logs.csv",
            "text/csv",
        )


if page == "Overview":
    show_overview()
elif page == "Scrape Books":
    show_scraper()
elif page == "Import Data":
    show_import()
elif page == "Data Explorer":
    show_explorer()
else:
    show_logs()

st.markdown(
    '<p class="muted">SCRAPEX-LK · Built for learning, data exploration and portfolio demonstration.</p>',
    unsafe_allow_html=True,
)
