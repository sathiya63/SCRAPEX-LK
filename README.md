# SCRAPEX-LK — Web Data Intelligence Platform

SCRAPEX-LK is a data analysis workspace where visitors can create an account, sign in and keep their own saved datasets in a private, account-scoped workspace.

## Accounts and private workspace

- Register with a unique username and a password of at least 12 characters.
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, not plaintext.
- **My Private Workspace** lets a signed-in user upload CSV, Excel or JSON data, save it to their account, view charts, download it or delete it.
- Private dataset reads, listings and deletes are filtered by the signed-in account ID.
- This demo currently has no email verification, password reset, account recovery, two-factor authentication or account deletion feature. Keep your password safe and do not reuse a password from another service.

## Main features

- **CSV / Excel Analyzer:** upload CSV, XLSX, XLS or JSON; inspect rows and columns, missing values, duplicates, numeric distributions and category breakdowns; download cleaned CSV and PDF analysis.
- **Business Intelligence:** upload business data to review totals, averages, grouped results, time trends and simple trend estimates.
- **Price Tracker:** record dated product or service prices, import historical observations and chart price changes. This demo tracker is shared by app visitors; do not enter confidential information.
- **Public Dataset Library:** intentionally publish datasets for other visitors to explore and download. Only publish data you have permission to share and which contains no personal or confidential information.
- **Smart Reports:** generate PDF summaries from an uploaded dataset.
- **Books to Scrape demo:** optional sample scraper for learning.

## Using the website

1. Create an account or sign in.
2. Open **My Private Workspace** to upload and save a dataset privately to your account.
3. Select a saved dataset to preview it, view available charts, download it or delete it.
4. Use **CSV / Excel Analyzer**, **Business Intelligence** and **Smart Reports** for session-based analysis of files you upload on those pages.
5. Use **Public Datasets** only when you deliberately want to share data with other visitors.

## Important security and storage limitations

This is an educational demo, not a production-grade secure data hosting service. The private workspace separates dataset access by account in the application, but the current SQLite database is not encrypted at rest and is stored on the same app server. The hosted free Streamlit instance may restart or rebuild, so database records may be temporary or lost. There is no email verification, password recovery, multi-factor authentication, administrative moderation or formal security audit.

Before storing important, confidential or commercially sensitive data, the project needs a managed persistent database, encryption at rest, secure session management, rate limiting, account recovery, backups, monitoring and an independent security review. Do not upload highly sensitive personal, financial, health or confidential business records to this demo.

Files uploaded to the Analyzer, Business Intelligence and Smart Reports are processed for the current session and are not automatically published. The Public Dataset Library and Price Tracker are shared features, not private account storage.

## Technology

Python · Streamlit · Requests · BeautifulSoup · Pandas · Plotly · SQLite · ReportLab · NumPy · Python hashlib PBKDF2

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

For a real multi-user production service, migrate away from the demo SQLite file to a managed database with user-level access controls, persistent encrypted storage and backups. Configure secrets outside the repository and conduct a security review before launch.

## Responsible use

Only upload data you are allowed to use. Only publish data you have permission to share. Respect website terms, robots guidance, rate limits and privacy requirements. Do not attempt to bypass logins, paywalls, CAPTCHAs or other access controls.

## Project status

Version 2.1 — account registration and account-scoped private dataset workspace (demo).
