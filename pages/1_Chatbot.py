import sys
import os
import streamlit as st

# Add project root to the path so the utils folder can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db import init_db, log_chat
from utils.llm import get_reply

init_db()

st.title("🤖 Codenixia AI Assistant")
st.caption("Ask anything about our courses, internships and services.")

# Keep chat history in the session
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show previous messages
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

user_msg = st.chat_input("Type your question...")

if user_msg:
    with st.chat_message("user"):
        st.markdown(user_msg)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply, _sources = get_reply(st.session_state.messages, user_msg)
        st.markdown(reply)

    st.session_state.messages.append({"role": "user", "content": user_msg})
    st.session_state.messages.append({"role": "assistant", "content": reply})

    # Automation: every chat is logged in the database
    log_chat(user_msg, reply)