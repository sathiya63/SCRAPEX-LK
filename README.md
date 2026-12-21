# SCRAPEX-LK — Web Data Intelligence Platform

SCRAPEX-LK is a learning-focused web data collection and analytics platform built as a portfolio project. It demonstrates responsible web scraping, structured data storage, data exploration, visual analytics and export workflows.

## Features

- **Smart CSV / Excel Analyzer:** data quality checks, missing and duplicate detection, distributions, category charts and PDF reports.
- **Business Intelligence:** sales and revenue summaries, category breakdowns, time trends and simple data-based estimates.
- **Price Tracker:** record and import dated prices, visualize price history and calculate price changes.
- **Public Dataset Library:** publish and browse opted-in community datasets with CSV downloads (demo limits apply).
- **Smart Reports:** downloadable PDF summaries for stored or uploaded datasets.
- **Excel support:** import and analyze `.xlsx` files.

- **Catalogue scraper:** collects book title, price, rating, stock status, category and product URL from the public [Books to Scrape](https://books.toscrape.com/) training website.
- **Dashboard:** overview metrics and interactive charts.
- **SQLite database:** stores collected records and activity logs locally.
- **Data import:** imports CSV and JSON datasets.
- **Data explorer:** search and filter stored records.
- **Exports:** download filtered datasets as CSV or JSON.
- **Activity logs:** review scraper and import history.
- **Tests:** basic unit tests for parsing logic.

## Technology

Python · Streamlit · Requests · BeautifulSoup · Pandas · Plotly · SQLite · Pytest-compatible unittest

## Run locally (Windows PowerShell)

1. Install Python 3.10 or newer.
2. Download or clone this repository.
3. Open PowerShell in the project folder.
4. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

6. Start the dashboard:

```powershell
python -m streamlit run app.py
```

The app normally opens at http://localhost:8501.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Deploy online with Streamlit Community Cloud

1. Sign in to Streamlit Community Cloud using GitHub.
2. Create a new app and select this repository.
3. Set the branch to `main` and the main file path to `app.py`.
4. Deploy.

The hosted app can be accessed through its Streamlit URL while your personal computer is switched off. The SQLite database on a free hosted instance should be treated as temporary storage; the instance may restart or rebuild and local files may not persist. For durable multi-user production storage, configure a managed database before relying on it for important records. The public dataset library is shared through the same running app instance; this demo does not provide user accounts, dataset ownership controls or permanent hosted storage.

## Responsible use

This project uses the Books to Scrape training website and is intended for education and demonstration. Keep requests moderate, respect each website's terms and robots guidance, and do not attempt to bypass logins, paywalls, rate limits, CAPTCHAs or other access controls. Only collect data you are permitted to access.

## Project structure

```text
SCRAPEX-LK/
├── app.py
├── requirements.txt
├── scrapex/
│   ├── __init__.py
│   ├── database.py
│   └── scraper.py
└── tests/
    └── test_scraper.py
```

## Project status

Version 1.1.0 — expanded analytics demo release.

## License

MIT
