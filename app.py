from __future__ import annotations

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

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

# Google Search Console ownership verification.
# Streamlit generates the document head, so add the exact verification
# meta tag to the parent document through a same-origin component.
components.html("""
<script>
(function () {
  const tagName = "google-site-verification";
  const token = "pNT-g1vmk4fLfTR31Yr2-dqsgJtWbLw1admE5bm83nw";
  try {
    const doc = window.parent.document;
    let tag = doc.head.querySelector('meta[name="' + tagName + '"]');
    if (!tag) {
      tag = doc.createElement("meta");
      tag.setAttribute("name", tagName);
      doc.head.appendChild(tag);
    }
    tag.setAttribute("content", token);
  } catch (e) {
    // Verification is best-effort; app remains usable if browser policy blocks it.
  }
})();
</script>
""", height=0, width=0)

undefined