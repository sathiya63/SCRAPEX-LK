"""Sri Lankan web-scraping and business/data-analysis job directory.

Vacancy details are a curated snapshot of publicly advertised listings.
Employer directory phone numbers are public business contact numbers and do
not imply that the employer currently has an open vacancy.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st


VACANCIES = [
    {
        "category": "Web Scraping",
        "role": "Web Scraping & AI Engineer (Full-Stack)",
        "company": "Vyrian, Inc.",
        "location": "Colombo 01 (Hybrid)",
        "deadline": "2026-12-26",
        "experience": "3+ years software development; 1+ year scraping",
        "requirements": "Python/Node.js/Go, Scrapy/Playwright/Selenium/BeautifulSoup, full-stack, APIs, SQL/NoSQL, cloud and Docker; degree or equivalent experience.",
        "contact": "Apply through the employer/job listing; no verified public phone number found.",
        "url": "https://srilanka.mimusjobs.com/job/web-scraping-ai-engineer-full-stack/",
        "source": "Mimu's Jobs Sri Lanka",
        "status": "Advertised closing date: 26 Dec 2026 — verify before applying",
    },
    {
        "category": "Web Scraping",
        "role": "Junior Content Capture Analyst – Web Scraping",
        "company": "CUBE",
        "location": "Colombo (Hybrid)",
        "deadline": "Not stated",
        "experience": "6 months–1 year; internships/academic projects welcome",
        "requirements": "HTML/CSS and programming knowledge; junior role with mentoring. Check the full advert for complete requirements.",
        "contact": "Apply through the listing; no verified public phone number found.",
        "url": "https://oceanofjobs.com/job/173a2f4b6eab3953",
        "source": "Ocean of Jobs",
        "status": "Availability and closing date not confirmed — check employer listing",
    },
    {
        "category": "Web Scraping",
        "role": "Data Engineer – Web Scraping",
        "company": "Talent Studio",
        "location": "Colombo",
        "deadline": "Not stated",
        "experience": "1–3 years software development",
        "requirements": "Python, BeautifulSoup/lxml/Scrapy, SQL, HTML/JavaScript/APIs, Pandas; cloud and automation experience preferred.",
        "contact": "careers@talentstudio.io — no verified public phone number found.",
        "url": "https://lk.linkedin.com/jobs/view/data-engineer-%E2%80%93-web-scraping-at-talent-studio-4406940681",
        "source": "LinkedIn Jobs",
        "status": "Listing found; current availability must be checked",
    },
    {
        "category": "Business / Data Analysis",
        "role": "Data & Market Analyst",
        "company": "Diligent Recruitment (client vacancy)",
        "location": "Colombo 10",
        "deadline": "2027-01-14",
        "experience": "Not clearly specified in the advert",
        "requirements": "Certificate/diploma in Data Analysis or related field; MS Office, Google Analytics; Tableau/Power BI is an advantage.",
        "contact": "075 933 8810 / WhatsApp 078 731 5163 · sales25@diligroup.com",
        "url": "https://diligent.lk/viewjob.php?job_refno=52419",
        "source": "Diligent Recruitment",
        "status": "Advertised closing date: 14 Jan 2027 — verify before applying",
    },
    {
        "category": "Business / Data Analysis",
        "role": "Data Analyst",
        "company": "SLIC Life Limited",
        "location": "Colombo 02",
        "deadline": "2027-01-25 (one listing; verify with employer)",
        "experience": "1–2 years relevant experience is an advantage",
        "requirements": "SQL, Power BI/Tableau, advanced Excel, data analysis and reporting; insurance experience an advantage.",
        "contact": "careers@sliclife.com · HR Department, No. 21, Vauxhall Street, Colombo 02. No verified vacancy phone number found.",
        "url": "https://jobhub.lk/amp/en/Sri%20Lanka/job/Western%20Province/Colombo/314375/data-analyst-slic-life-limited",
        "source": "Job Hub / SLIC Life listing",
        "status": "Listing reports closing date 25 Jan 2027; confirm directly with SLIC Life",
    },
    {
        "category": "Business / Data Analysis",
        "role": "Senior Data Analyst",
        "company": "Talent Express Recruitments",
        "location": "Colombo",
        "deadline": "Not stated",
        "experience": "Minimum 2 years",
        "requirements": "SQL, Python, Tableau or other visualisation tools, statistics, data modelling and reporting.",
        "contact": "careers@talentexpress.lk · WhatsApp 077 939 1791",
        "url": "https://lk.linkedin.com/jobs/view/senior-data-analyst-at-talent-express-recruitments-4477973340",
        "source": "LinkedIn Jobs",
        "status": "Listing found; current availability must be checked",
    },
    {
        "category": "Business / Data Analysis",
        "role": "Data Analyst",
        "company": "Michelin",
        "location": "Kotugoda, Western Province",
        "deadline": "Not stated",
        "experience": "3–4 years analytics/technical experience",
        "requirements": "Degree in Computer Science/Data Science or equivalent; Power BI/M365, Python and SQL; strong English.",
        "contact": "Apply through the LinkedIn employer listing; no verified public phone number found.",
        "url": "https://lk.linkedin.com/jobs/view/data-analyst-at-michelin-4502916763",
        "source": "LinkedIn Jobs",
        "status": "Recently listed; check employer page for current status",
    },
]

COMPANIES = [
    {"company":"Data Tune (DTLinux)","specialty":"Web data collection, scraping, data mining, analytics and dashboards","phone":"+94 77 794 0449","address":"555/24, Elhenwatta, Ranmuthugala Road, Kadawatha 11850","url":"https://dtlinux.com/"},
    {"company":"Innodata Lanka (Pvt) Ltd","specialty":"Data operations, content processing and IT/BPO services","phone":"+94 11 748 7800","address":"Dawasa Building, 5 Mihindu Mawatha, Colombo 10","url":"https://innodata.com/"},
    {"company":"Uzabase Sri Lanka","specialty":"Business research, data compilation and information services","phone":"+94 11 230 7922","address":"Level 17, Access Tower II, 278/4 Union Place, Colombo 02","url":"https://www.uzabase.com/"},
    {"company":"Cogniata","specialty":"Data science, BI, analytics, API integration and data scraping","phone":"+94 76 558 1023","address":"4/1 De Fonseka Place, Colombo 04","url":"https://cogniata.com/"},
    {"company":"OCTAVE – John Keells Group","specialty":"Advanced analytics and data solutions","phone":"+94 77 206 7512","address":"Level 26, 278 Union Place, Colombo 02","url":"https://www.keells.com/"},
    {"company":"Kainovation Technologies","specialty":"Data engineering, analytics/BI, AI/ML and automation","phone":"+94 77 787 2366","address":"26A Rudra Mawatha, Colombo 06","url":"https://kainovation.com/"},
    {"company":"Fortude","specialty":"Enterprise data, analytics, automation and AI solutions","phone":"+94 11 453 1531","address":"146 Kynsey Road, Colombo 07","url":"https://www.fortude.co/"},
    {"company":"Altria Consulting (Pvt) Ltd","specialty":"Data analytics, BI, data engineering and IT consulting","phone":"+94 11 250 3305","address":"98/3 Sri Sambuddhathva Jayanthi Mawatha, Colombo 05","url":"https://www.altria.lk/"},
    {"company":"dinesQL (Pvt) Ltd","specialty":"Database platforms, SQL, Azure data and Power BI","phone":"+94 77 739 5871","address":"Level 12, Parkland Building, 33 Park Street, Colombo 02","url":"https://dinesql.com/"},
    {"company":"Zkewed","specialty":"Data analytics, BI dashboards and data engineering","phone":"+94 77 734 6324","address":"430/4 Bodhiya Road, Colombo 10","url":"https://zkewed.com/"},
    {"company":"POTENZA","specialty":"Data & analytics, automation, SAP and AI","phone":"+94 11 257 6384","address":"Level 5, 324 Galle Road, Colombo 03","url":"https://potenza.global/"},
    {"company":"Enso Corporation (Pvt) Ltd","specialty":"Business intelligence, data analytics and Qlik solutions","phone":"+94 76 817 2404","address":"5/2 Sri Wickrama Mawatha, Wattala 11300","url":"https://ensocorporation.com/"},
    {"company":"Axiata Digital Labs","specialty":"Data analytics, big data, AI/ML and software engineering","phone":"+94 11 747 0800","address":"Level 9, Butani Capital Tower, 149 Kirulapone Avenue, Colombo 05","url":"https://www.axiatalabs.com/"},
    {"company":"Virtusa Sri Lanka","specialty":"IT engineering, data and digital technology services","phone":"+94 11 460 5500","address":"752 Dr Danister De Silva Mawatha, Colombo 09","url":"https://www.virtusa.com/"},
    {"company":"N-able Private Limited","specialty":"Enterprise IT, data/analytics, automation and cloud services","phone":"+94 11 462 5000","address":"36 Sir Razik Fareed Mawatha, Colombo 01","url":"https://n-able.biz/"},
    {"company":"EFutures","specialty":"Software engineering, AI, cloud and data engineering","phone":"+94 11 784 2542","address":"40/16 Bullers Lane, Colombo 07","url":"https://www.efuturesworld.com/"},
    {"company":"Moody's Analytics Sri Lanka","specialty":"Financial research, information and analytics operations","phone":"+94 11 235 6000","address":"World Trade Center, Bank of Ceylon Mawatha, Colombo 01","url":"https://www.moodys.com/"},
]

def show_sri_lanka_jobs() -> None:
    st.markdown(
        '<div class="hero"><h1>🇱🇰 Sri Lanka Jobs & Company Contacts</h1>'
        '<p>Publicly listed vacancies and public business contact details for web scraping, data analysis and business intelligence.</p></div>',
        unsafe_allow_html=True,
    )
    st.warning(
        "Vacancies can close or change without notice. Check the original advert before applying. "
        "Company phone numbers below are public business contacts; they do not mean that the company has a current vacancy. "
        "This page is a curated snapshot, not a live job-feed."
    )
    tab_jobs, tab_companies = st.tabs(["🔎 Job Vacancies", "🏢 Company Phone Directory"])
    with tab_jobs:
        category = st.selectbox("Filter job category", ["All", "Web Scraping", "Business / Data Analysis"])
        data = [j for j in VACANCIES if category == "All" or j["category"] == category]
        st.metric("Listed vacancy records", len(data))
        for job in data:
            with st.expander(f'{job["role"]} — {job["company"]} · {job["location"]}'):
                st.caption(f'{job["category"]} | Source: {job["source"]} | Deadline: {job["deadline"]}')
                st.write("**Experience:** " + job["experience"])
                st.write("**Requirements:** " + job["requirements"])
                st.write("**Contact:** " + job["contact"])
                st.info(job["status"])
                st.markdown(f'[Open original vacancy / application page]({job["url"]})')
        st.caption("The vacancy list includes roles that may need availability confirmation; always use the original employer or recruitment listing.")
    with tab_companies:
        q = st.text_input("Search company, service, phone or address")
        frame = pd.DataFrame(COMPANIES)
        if q.strip():
            mask = frame.astype(str).apply(lambda col: col.str.contains(q.strip(), case=False, na=False)).any(axis=1)
            frame = frame[mask]
        st.metric("Companies in directory", len(frame))
        for _, company in frame.iterrows():
            with st.container(border=True):
                st.markdown(f'**{company["company"]}**')
                st.write(company["specialty"])
                st.write("**Phone:** " + company["phone"])
                st.write("**Address:** " + company["address"])
                st.markdown(f'[Company website]({company["url"]})')
        st.caption("Phone numbers and addresses are public directory details; call to confirm the correct department and ask whether relevant vacancies are available.")
