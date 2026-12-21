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
from scrapex.intelligence import show_analyzer, show_business_intelligence, show_price_tracker, show_public_datasets, show_smart_reports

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
        ["Overview", "Scrape Books", "Import Data", "Data Explorer", "CSV / Excel Analyzer", "Business Intelligence", "Price Tracker", "Public Datasets", "Smart Reports", "Automation Logs"],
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
    header("Data Intelligence Overview", "Collect, organise and analyse your structured product data.")
    df = current_data()
    total = len(df)
    prices = pd.to_numeric(df["price"], errors="coerce").dropna() if total else pd.Series(dtype=float)
    avg_price = float(prices.mean()) if not prices.empty else 0
    median_price = float(prices.median()) if not prices.empty else 0
    categories = int(df["category"].nunique()) if total else 0
    logs = load_logs(1000)
    successful_runs = int((logs["status"] == "Success").sum()) if not logs.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Stored records", f"{total:,}")
    c2.metric("Average price", f"£{avg_price:,.2f}" if not prices.empty else "—")
    c3.metric("Categories", categories)
    c4.metric("Successful activities", successful_runs)

    if df.empty:
        st.info("Your database is empty. Open **Scrape Books** to collect your first sample dataset.")
        return

    st.divider()
    st.subheader("📊 Data Analysis")
    st.caption("Charts are calculated from the records currently stored in your database.")

    if not prices.empty:
        p1, p2, p3 = st.columns(3)
        p1.metric("Highest price", f"£{prices.max():,.2f}")
        p2.metric("Lowest price", f"£{prices.min():,.2f}")
        p3.metric("Median price", f"£{median_price:,.2f}")

    ratings = df["rating"].fillna("Unknown").astype(str).value_counts().rename_axis("Rating").reset_index(name="Books")
    stock = df["stock"].fillna("Unknown").astype(str).str.strip()
    stock_group = stock.replace("", "Unknown").value_counts().rename_axis("Availability").reset_index(name="Books")

    left, right = st.columns(2)
    with left:
        st.subheader("Books by rating — Bar Chart")
        rating_order = ["5 stars", "4 stars", "3 stars", "2 stars", "1 star", "Unknown"]
        ratings["sort"] = ratings["Rating"].apply(lambda x: rating_order.index(x) if x in rating_order else len(rating_order))
        ratings = ratings.sort_values("sort")
        st.plotly_chart(
            px.bar(ratings, x="Rating", y="Books", color="Rating",
                   title="Number of books in each rating group",
                   text="Books"),
            use_container_width=True,
        )
    with right:
        st.subheader("Rating share — Pie Chart")
        st.plotly_chart(
            px.pie(ratings, names="Rating", values="Books",
                   title="Percentage of books by rating", hole=0.35),
            use_container_width=True,
        )

    left, right = st.columns(2)
    with left:
        st.subheader("Stock availability — Pie Chart")
        st.plotly_chart(
            px.pie(stock_group, names="Availability", values="Books",
                   title="Availability status of collected books", hole=0.35),
            use_container_width=True,
        )
    with right:
        st.subheader("Price range — Bar Chart")
        if not prices.empty:
            price_frame = pd.DataFrame({"Price": prices})
            price_frame["Price range"] = pd.cut(
                price_frame["Price"],
                bins=5,
                duplicates="drop",
            )
            price_counts = (
                price_frame.groupby("Price range", observed=False)
                .size().reset_index(name="Books")
            )
            price_counts["Price range"] = price_counts["Price range"].astype(str)
            st.plotly_chart(
                px.bar(price_counts, x="Price range", y="Books",
                       title="Number of books in each price range", text="Books"),
                use_container_width=True,
            )
        else:
            st.info("No valid price values are available for analysis.")

    if not prices.empty:
        st.subheader("Top 10 most expensive books")
        top_books = df.assign(price=pd.to_numeric(df["price"], errors="coerce"))
        top_books = top_books.dropna(subset=["price"]).nlargest(10, "price")
        st.plotly_chart(
            px.bar(top_books.sort_values("price"), x="price", y="title",
                   orientation="h", title="Top 10 books by price",
                   labels={"price": "Price (£)", "title": "Book title"},
                   hover_data=["rating", "stock"]),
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
    uploaded = st.file_uploader("Choose a CSV or JSON file", type=["csv", "json", "xlsx"])
    if uploaded is None:
        st.caption("Expected columns: title, price, rating, stock, category, url. Missing optional fields are filled automatically.")
        return
    try:
        if uploaded.name.lower().endswith(".csv"):
            frame = pd.read_csv(uploaded)
        elif uploaded.name.lower().endswith(".xlsx"):
            frame = pd.read_excel(uploaded)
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
else:
    show_logs()

st.markdown(
    '<p class="muted">SCRAPEX-LK · Built for learning, data exploration and portfolio demonstration.</p>',
    unsafe_allow_html=True,
)
