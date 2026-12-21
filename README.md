# SCRAPEX-LK — Web Data Intelligence Platform

SCRAPEX-LK is a community-friendly data analysis workspace. Each visitor can bring their own CSV, Excel or JSON dataset and explore it using interactive charts, data-quality checks, business summaries and downloadable reports.

## Main features

- **CSV / Excel Analyzer:** upload CSV, XLSX, XLS or JSON; inspect rows and columns, missing values, duplicates, numeric distributions and category breakdowns; download cleaned CSV and PDF analysis.
- **Business Intelligence:** upload business data to review totals, averages, grouped results, time trends and simple trend estimates.
- **Price Tracker:** record dated product or service prices, import historical observations and chart price changes.
- **Public Dataset Library:** optionally publish datasets for other visitors to explore and download. Only publish data you have permission to share and which contains no personal or confidential information.
- **Smart Reports:** generate PDF summaries from an uploaded dataset.
- **Books to Scrape demo:** optional sample scraper for learning. It is separate from visitors' own uploaded data.

## Using the website

1. Open the SCRAPEX-LK website.
2. Choose **CSV / Excel Analyzer**.
3. Upload a CSV, Excel or JSON file.
4. Review the dataset preview, quality summary and charts.
5. Download the cleaned CSV or PDF analysis if needed.
6. For business-specific metrics, open **Business Intelligence** and upload the relevant business dataset.
7. Use **Smart Reports** to create a PDF summary.

There is no requirement to use the Books to Scrape demo or its sample data to analyse a personal dataset.

## Data and privacy notes

- Files uploaded to the Analyzer, Business Intelligence and Smart Reports are processed for the current session and are not automatically published to the community library.
- The Public Dataset Library is an intentional sharing feature. Published datasets can be viewed by other visitors to the same running app. Do not publish personal, identifying, confidential or restricted data.
- The demo Price Tracker stores observations in the app database. The hosted demo does not provide individual user accounts or private workspaces, so do not enter sensitive commercial information.
- The hosted free Streamlit instance may restart or rebuild. Local SQLite data should be treated as temporary; use managed persistent storage and access controls before relying on it for important or private records.

## Technology

Python · Streamlit · Requests · BeautifulSoup · Pandas · Plotly · SQLite · ReportLab · NumPy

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
2. Select this repository, branch `main`, and main file `app.py`.
3. Deploy or wait for the connected app to rebuild after a commit.

The hosted demo is not a production multi-user system: it does not currently include user accounts, private dataset ownership, role-based access or guaranteed permanent storage. Add authenticated accounts, per-user storage and managed database access controls before using it for sensitive or business-critical data.

## Responsible use

Only upload data you are allowed to use. Only publish data you have permission to share. Respect website terms, robots guidance, rate limits and privacy requirements. Do not attempt to bypass logins, paywalls, CAPTCHAs or other access controls.

## Project status

Version 2.0 — user-upload-first community analytics release.
