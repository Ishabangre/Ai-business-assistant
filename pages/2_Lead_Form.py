import sys
import os
import re
import streamlit as st

# Add project root to the path so the utils folder can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db import init_db, add_lead
from utils.email_service import send_user_confirmation, send_admin_notification

init_db()


st.title("📝 Submit Your Details")
st.caption("Our team will contact you shortly.")

INTERESTS = [
    "AI / LLM Internship",
    "Automation Internship",
    "Python Training",
    "Other",
]

EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")

with st.form("lead_form", clear_on_submit=True):
    name = st.text_input("Full Name *")
    email = st.text_input("Email *")
    phone = st.text_input("Phone")
    interest = st.selectbox("Interest", INTERESTS)
    message = st.text_area("Message")
    submitted = st.form_submit_button("Submit")

if submitted:
    name = name.strip()
    email = email.strip()
    phone = phone.strip()
    message = message.strip()

    # Validation
    if not name or not email:
        st.error("Name and Email are required.")
    elif not EMAIL_PATTERN.match(email):
        st.error("Please enter a valid email (e.g. name@example.com).")
    elif phone and not phone.replace("+", "").replace(" ", "").isdigit():
        st.error("Phone number should contain digits only.")
    else:
        # Step 1: save lead to the database
        add_lead(name, email, phone, interest, message)
        st.success(f"Thank you, {name}! Your details have been saved.")

        # Step 2: automation - email the user and the admin
        ok_user, err_user = send_user_confirmation(name, email, interest)
        ok_admin, err_admin = send_admin_notification(
            name, email, phone, interest, message
        )
        if ok_user:
            st.info("A confirmation email has been sent to you.")
        else:
            st.warning(f"Could not send confirmation email: {err_user}")
        if not ok_admin:
            st.warning(f"Could not send admin notification: {err_admin}")