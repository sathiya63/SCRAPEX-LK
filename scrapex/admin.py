"""Admin-only dashboard for SCRAPEX-LK.

Configure SCRAPEX_ADMIN_PASSWORD in Streamlit Cloud App Secrets.
Never commit the password to the repository.
"""
from __future__ import annotations

import hmac
import os

import pandas as pd
import plotly.express as px
import streamlit as st

from scrapex.database import database_connection, load_logs


def _configured_password() -> str:
    try:
        value = st.secrets.get("SCRAPEX_ADMIN_PASSWORD", "")
    except Exception:
        value = ""
    return str(value or os.environ.get("SCRAPEX_ADMIN_PASSWORD", ""))


def admin_password_configured() -> bool:
    password = _configured_password()
    return len(password) >= 16


def verify_admin_password(candidate: str) -> bool:
    expected = _configured_password()
    return len(expected) >= 16 and hmac.compare_digest(candidate, expected)


def show_admin_dashboard() -> None:
    st.markdown(
        """
        <div style="padding:22px;border:1px solid #29466f;border-radius:18px;
        background:linear-gradient(120deg,#14294a,#101a2e);margin:12px 0 20px">
          <h1 style="color:#f5f8ff;margin:0">🛡️ SCRAPEX-LK Admin</h1>
          <p style="color:#a9bad5;margin:6px 0 0">Platform overview · User accounts · Private storage</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with database_connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS private_price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            product TEXT NOT NULL, observed_on TEXT NOT NULL, price REAL NOT NULL,
            currency TEXT DEFAULT 'LKR', source TEXT DEFAULT '', created_at TEXT NOT NULL,
            UNIQUE(user_id, product, observed_on, source))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS public_datasets (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            description TEXT DEFAULT '', owner TEXT DEFAULT 'Community member',
            created_at TEXT NOT NULL, row_count INTEGER NOT NULL,
            columns_json TEXT NOT NULL, data_json TEXT NOT NULL)""")
        users = pd.read_sql_query(
            """SELECT u.id, u.username, u.created_at,
               (SELECT COUNT(*) FROM private_datasets d WHERE d.user_id=u.id) AS private_datasets,
               (SELECT COUNT(*) FROM private_price_history p WHERE p.user_id=u.id) AS price_records
               FROM users u ORDER BY u.id DESC""",
            conn,
        )
        dataset_total = int(conn.execute("SELECT COUNT(*) FROM private_datasets").fetchone()[0])
        price_total = int(conn.execute("SELECT COUNT(*) FROM private_price_history").fetchone()[0])
        public_total = int(conn.execute("SELECT COUNT(*) FROM public_datasets").fetchone()[0])
        product_total = int(conn.execute("SELECT COUNT(*) FROM products").fetchone()[0])

    user_total = len(users)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Registered users", f"{user_total:,}")
    c2.metric("Private datasets", f"{dataset_total:,}")
    c3.metric("Private price records", f"{price_total:,}")
    c4.metric("Public datasets", f"{public_total:,}")
    c5.metric("Demo products", f"{product_total:,}")

    st.subheader("👥 User Management")
    st.caption("This view shows account metadata only. Passwords and private dataset contents are never displayed here.")
    if users.empty:
        st.info("No registered users yet.")
    else:
        st.dataframe(users, use_container_width=True, hide_index=True)
        counts = users[["username", "private_datasets", "price_records"]].melt(
            id_vars="username", var_name="Record type", value_name="Count"
        )
        st.plotly_chart(
            px.bar(counts, x="username", y="Count", color="Record type",
                   barmode="group", title="Private records by account"),
            use_container_width=True,
        )

    st.subheader("📊 Platform Activity")
    logs = load_logs(200)
    if logs.empty:
        st.info("No activity log entries yet.")
    else:
        st.dataframe(logs, use_container_width=True, hide_index=True)
        action_counts = logs["action"].value_counts().rename_axis("Action").reset_index(name="Events")
        st.plotly_chart(
            px.pie(action_counts, names="Action", values="Events", hole=0.45,
                   title="Recent activity distribution"),
            use_container_width=True,
        )

    st.warning(
        "Admin access is protected by a separate secret. This dashboard is a demo-level control panel; "
        "it does not provide account deletion, suspension, email verification, or password recovery."
    )
