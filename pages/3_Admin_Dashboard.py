import sys
import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Add project root to the path so the utils folder can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db import (
    init_db, get_leads, get_chat_logs, update_lead_status, delete_lead
)

load_dotenv()
init_db()


st.title("📊 Admin Dashboard")

STATUSES = ["New", "Contacted", "Converted", "Rejected"]

# ---------- Authentication ----------
# Password: Streamlit secrets first (deployed), then .env (local)
try:
    ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD", None)
except Exception:
    ADMIN_PASSWORD = None
if not ADMIN_PASSWORD:
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

if not ADMIN_PASSWORD:
    st.error("ADMIN_PASSWORD is not set. Add it to your .env file.")
    st.stop()

if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False

if not st.session_state.admin_ok:
    pwd = st.text_input("Admin password", type="password")
    if st.button("Login"):
        if pwd == ADMIN_PASSWORD:
            st.session_state.admin_ok = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    st.stop()

# ---------- Sidebar ----------
if st.sidebar.button("🔄 Refresh data"):
    st.rerun()
if st.sidebar.button("Logout"):
    st.session_state.admin_ok = False
    st.rerun()

# ---------- Load data ----------
leads = pd.DataFrame(get_leads())
chats = pd.DataFrame(get_chat_logs())

if not leads.empty:
    leads["created_at"] = pd.to_datetime(leads["created_at"])
    leads["status"] = leads["status"].fillna("New")

# ---------- Metrics ----------
total = len(leads)
if total:
    today = pd.Timestamp.now().normalize()
    leads_today = int((leads["created_at"] >= today).sum())
    leads_week = int((leads["created_at"] >= today - pd.Timedelta(days=6)).sum())
    converted = int((leads["status"] == "Converted").sum())
    conversion = f"{converted / total * 100:.0f}%"
else:
    leads_today = leads_week = 0
    conversion = "0%"

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Total Leads", total)
m2.metric("Leads Today", leads_today)
m3.metric("Last 7 Days", leads_week)
m4.metric("Conversion Rate", conversion)
m5.metric("Total Chats", len(chats))

tab1, tab2, tab3 = st.tabs(["Leads", "Analytics", "Chat Logs"])

# ---------- Tab 1: Leads ----------
with tab1:
    if leads.empty:
        st.info("No leads yet.")
    else:
        # Filters
        f1, f2, f3, f4 = st.columns([2, 2, 2, 3])
        search = f1.text_input("Search name / email")
        interest_f = f2.multiselect("Interest", sorted(leads["interest"].dropna().unique()))
        status_f = f3.multiselect("Status", STATUSES)
        min_d = leads["created_at"].min().date()
        max_d = leads["created_at"].max().date()
        date_range = f4.date_input("Date range", value=(min_d, max_d))

        filtered = leads.copy()
        if search:
            s = search.lower()
            filtered = filtered[
                filtered["name"].str.lower().str.contains(s, na=False)
                | filtered["email"].str.lower().str.contains(s, na=False)
            ]
        if interest_f:
            filtered = filtered[filtered["interest"].isin(interest_f)]
        if status_f:
            filtered = filtered[filtered["status"].isin(status_f)]
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start, end = date_range
            filtered = filtered[
                (filtered["created_at"].dt.date >= start)
                & (filtered["created_at"].dt.date <= end)
            ]

        st.caption(f"Showing {len(filtered)} of {total} leads")
        st.dataframe(filtered, width="stretch", hide_index=True)
        st.download_button(
            "⬇️ Download filtered leads (CSV)",
            filtered.to_csv(index=False).encode("utf-8"),
            file_name="leads.csv",
            mime="text/csv",
        )

        # Manage a lead
        st.divider()
        st.subheader("Manage a lead")
        if filtered.empty:
            st.info("No leads match the filters.")
        else:
            options = {
                f"#{r.id} - {r['name']} ({r.status})": int(r.id)
                for _, r in filtered.iterrows()
            }
            choice = st.selectbox("Select a lead", list(options.keys()))
            lead_id = options[choice]

            c1, c2 = st.columns(2)
            with c1:
                new_status = st.selectbox("New status", STATUSES)
                if st.button("Update status"):
                    update_lead_status(lead_id, new_status)
                    st.success("Status updated.")
                    st.rerun()
            with c2:
                confirm = st.checkbox("I confirm I want to delete this lead")
                if st.button("Delete lead", type="primary", disabled=not confirm):
                    delete_lead(lead_id)
                    st.success("Lead deleted.")
                    st.rerun()

# ---------- Tab 2: Analytics ----------
with tab2:
    if leads.empty:
        st.info("No data for analytics yet.")
    else:
        a1, a2 = st.columns(2)
        with a1:
            st.subheader("Leads by interest")
            st.bar_chart(leads["interest"].value_counts())
        with a2:
            st.subheader("Leads by status")
            st.bar_chart(leads["status"].value_counts())

        st.subheader("Leads per day")
        per_day = leads.groupby(leads["created_at"].dt.date).size()
        st.line_chart(per_day)

# ---------- Tab 3: Chat Logs ----------
with tab3:
    if chats.empty:
        st.info("No chats yet.")
    else:
        q = st.text_input("Search chats (keyword)")
        shown = chats
        if q:
            ql = q.lower()
            shown = chats[
                chats["user_msg"].str.lower().str.contains(ql, na=False)
                | chats["bot_reply"].str.lower().str.contains(ql, na=False)
            ]
        st.caption(f"Showing {len(shown)} of {len(chats)} chats")
        st.dataframe(shown, width="stretch", hide_index=True)
        st.download_button(
            "⬇️ Download chat logs (CSV)",
            shown.to_csv(index=False).encode("utf-8"),
            file_name="chat_logs.csv",
            mime="text/csv",
        )