import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
import streamlit as st


DB_PATH = Path("msme.db")


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS compliance_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    business_name TEXT NOT NULL,
                    monthly_revenue REAL NOT NULL,
                    gst_paid REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )


def insert_entry(business_name: str, monthly_revenue: float, gst_paid: float) -> None:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute(
                """
                INSERT INTO compliance_entries (business_name, monthly_revenue, gst_paid)
                VALUES (?, ?, ?)
                """,
                (business_name, monthly_revenue, gst_paid),
            )


def fetch_entries() -> pd.DataFrame:
    with closing(sqlite3.connect(DB_PATH)) as conn:
        df = pd.read_sql_query(
            """
            SELECT
                id,
                business_name AS "Business Name",
                monthly_revenue AS "Monthly Revenue",
                gst_paid AS "GST Paid",
                created_at AS "Created At"
            FROM compliance_entries
            ORDER BY created_at DESC
            """,
            conn,
        )
    return df


def configure_page():
    st.set_page_config(
        page_title="MSME GST Compliance Tracker",
        page_icon="📊",
        layout="centered",
    )

    # Simple, sleek UI styling
    st.markdown(
        """
        <style>
        .main {
            background: radial-gradient(circle at top left, #0f172a, #020617);
            color: #e5e7eb;
        }
        section[data-testid="stSidebar"] {
            background-color: #020617;
        }
        .stApp header {
            background: transparent;
        }
        div[data-testid="stForm"] {
            border-radius: 1rem;
            padding: 1.5rem 1.75rem;
            background: rgba(15,23,42,0.85);
            border: 1px solid rgba(148,163,184,0.35);
            box-shadow: 0 18px 45px rgba(15,23,42,0.9);
        }
        h1, h2, h3 {
            color: #e5e7eb !important;
        }
        .metric-label {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: .09em;
            color: #9ca3af;
        }
        .metric-value {
            font-size: 1.2rem;
            font-weight: 600;
            color: #e5e7eb;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header():
    st.markdown(
        """
        ### MSME GST Compliance Tracker
        Keep a quick pulse on your GST collections vs. payments, month by month.
        """.strip()
    )


def render_form():
    with st.form("gst_form"):
        st.markdown("#### New GST Entry")
        business_name = st.text_input("Business Name", placeholder="Eg. Sunrise Traders")
        monthly_revenue = st.number_input(
            "Monthly Revenue (₹)",
            min_value=0.0,
            step=1000.0,
            format="%.2f",
            help="Total taxable turnover for the month.",
        )
        gst_paid = st.number_input(
            "GST Paid (₹)",
            min_value=0.0,
            step=500.0,
            format="%.2f",
            help="Actual GST paid to the government for the month.",
        )

        submitted = st.form_submit_button("Save Entry")

        if submitted:
            if not business_name.strip():
                st.error("Business Name is required.")
                return
            if monthly_revenue <= 0:
                st.error("Monthly Revenue must be greater than 0.")
                return
            if gst_paid < 0:
                st.error("GST Paid cannot be negative.")
                return

            insert_entry(business_name.strip(), float(monthly_revenue), float(gst_paid))
            st.success("Entry saved successfully.")


def render_metrics(df: pd.DataFrame):
    if df.empty:
        return

    total_revenue = float(df["Monthly Revenue"].sum())
    total_gst = float(df["GST Paid"].sum())
    effective_rate = (total_gst / total_revenue * 100) if total_revenue > 0 else 0.0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="metric-label">Total Revenue</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="metric-value">₹{total_revenue:,.2f}</div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown('<div class="metric-label">Total GST Paid</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="metric-value">₹{total_gst:,.2f}</div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown('<div class="metric-label">Effective GST Rate</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="metric-value">{effective_rate:,.2f}%</div>',
            unsafe_allow_html=True,
        )


def render_chart(df: pd.DataFrame):
    st.markdown("#### GST vs Revenue (by Business)")

    if df.empty:
        st.info("No data yet. Add an entry above to see the chart.")
        return

    chart_df = (
        df[["Business Name", "Monthly Revenue", "GST Paid"]]
        .groupby("Business Name", as_index=False)
        .sum()
    )
    chart_df = chart_df.set_index("Business Name")

    st.bar_chart(chart_df, height=360)


def render_table(df: pd.DataFrame):
    with st.expander("View raw entries", expanded=False):
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


def main():
    configure_page()
    init_db()

    render_header()

    col_form, col_chart = st.columns([1.1, 1.4], gap="large")

    with col_form:
        render_form()

    df = fetch_entries()

    with col_chart:
        render_metrics(df)
        render_chart(df)

    render_table(df)


if __name__ == "__main__":
    main()

