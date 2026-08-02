"""
Owner dashboard — run with: streamlit run dashboard.py

Reads from the same clinic.db that booking_agent.py writes to.
Run booking_agent.py in one terminal, this in another, and bookings
made in the chat will show up here on refresh.
"""
import streamlit as st
import pandas as pd
import db

st.set_page_config(page_title="Clinic dashboard", layout="centered")
db.init_db()

st.title("Today's bookings")

bookings = db.get_bookings()
messages = db.get_messages()

# --- metrics row ---
total_bookings = len(bookings)
cancelled = sum(1 for b in bookings if b["status"] == "cancelled")
no_show_rate = f"{round((cancelled / total_bookings) * 100) if total_bookings else 0}%"

response_times = [m["response_seconds"] for m in messages if m["response_seconds"] is not None]
avg_reply = f"{round(sum(response_times) / len(response_times), 1)}s" if response_times else "—"

col1, col2, col3 = st.columns(3)
col1.metric("Bookings", total_bookings)
col2.metric("Cancelled", no_show_rate)
col3.metric("Avg reply time", avg_reply)

st.divider()

# --- bookings table ---
if bookings:
    df = pd.DataFrame([dict(b) for b in bookings])
    df = df[["slot_time", "customer_name", "service", "status"]]
    df.columns = ["Time", "Customer", "Service", "Status"]
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("No bookings yet. Run booking_agent.py and make a test booking, then refresh this page.")

st.divider()
st.caption(f"{len(messages)} messages handled by the agent so far.")