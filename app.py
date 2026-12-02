import streamlit as st

st.set_page_config(
    page_title="Codenixia AI Assistant",
    page_icon="🏢",
    layout="wide",
)

# ---------- Global styling (white background, blue accents) ----------
st.markdown(
    """
<style>
/* Force white background everywhere */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"],
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: #FFFFFF !important;
}

/* Normal text: black */
html, body, .stApp, .stApp p, .stApp span, .stApp li, .stApp label,
.stApp div[data-testid="stMarkdownContainer"],
.stApp div[data-testid="stMarkdownContainer"] * ,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"],
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] span {
    color: #111111 !important;
}

/* Bold text and all headings: bright blue */
.stApp strong, .stApp b,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
.stApp div[data-testid="stMarkdownContainer"] strong,
.stApp div[data-testid="stMarkdownContainer"] h1,
.stApp div[data-testid="stMarkdownContainer"] h2,
.stApp div[data-testid="stMarkdownContainer"] h3,
[data-testid="stHeading"] * {
    color: #1E63E9 !important;
}

/* Input boxes: white with blue border */
input, textarea {
    background: #FFFFFF !important;
    color: #111111 !important;
    border: 1px solid #BCD2FF !important;
}
[data-testid="stChatInput"] {background: #FFFFFF !important;}
[data-testid="stChatInput"] textarea {border: none !important;}

/* Chat bubbles: white with thin blue border */
[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid #D6E4FF;
    border-radius: 12px;
}

/* Streamlit buttons: blue */
.stButton button, .stDownloadButton button,
[data-testid="stFormSubmitButton"] button {
    background: #1E63E9 !important;
    border: none !important;
    border-radius: 8px !important;
}
.stButton button:hover, .stDownloadButton button:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background: #1450C4 !important;
}

/* Push content below Streamlit's fixed header so buttons are not cut */
.block-container {max-width: 1100px; padding-top: 5rem !important;}

/* Brand */
.brand {font-size: 1.7rem; font-weight: 800; letter-spacing: 1px;
        padding-top: 0.2rem;}
.stApp .brand {color: #1E63E9 !important;}
.stApp .brand span {color: #111111 !important;}

/* Top navigation buttons */
a[data-testid="stPageLink-NavLink"] {
    background: #1E63E9; border-radius: 10px; justify-content: center;
    padding: 0.55rem 1rem; transition: 0.15s;
}
a[data-testid="stPageLink-NavLink"]:hover {background: #1450C4;}
a[data-testid="stPageLink-NavLink"][aria-current="page"] {background: #0B3A8F;}

/* Home page */
.hero {background: #FFFFFF;
       border: 1px solid #D6E4FF; border-radius: 20px;
       padding: 4rem 2rem; text-align: center; margin: 1.5rem 0;}
.hero h1 {font-size: 3.6rem; font-weight: 800; margin: 0; letter-spacing: 2px;}
.hero h3 {font-weight: 600; margin-top: 0.6rem;}
.hero p {color: #444444 !important; font-size: 1.1rem; max-width: 650px;
         margin: 0.8rem auto 0;}
.card {background: #FFFFFF; border: 1px solid #D6E4FF; border-radius: 16px;
       padding: 1.5rem; height: 100%; box-shadow: 0 2px 8px rgba(30,99,233,0.08);}
.card h4 {margin: 0 0 0.4rem 0;}
.card p {color: #444444 !important; margin: 0;}
.footer {text-align: center; color: #666666 !important; margin-top: 2.5rem;
         font-size: 0.9rem;}

/* Dropdowns, multiselect, date input: white with black text */
[data-baseweb="select"] > div,
[data-baseweb="select"] input,
[data-testid="stDateInput"] > div,
[data-testid="stDateInput"] input,
[data-baseweb="input"],
[data-baseweb="input"] > div {
    background: #FFFFFF !important;
    color: #111111 !important;
    border-color: #BCD2FF !important;
}
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] ul,
[data-baseweb="popover"] li,
[data-baseweb="calendar"],
[data-baseweb="calendar"] * {
    background: #FFFFFF !important;
    color: #111111 !important;
}
[data-baseweb="select"] svg,
[data-testid="stDateInput"] svg {
    fill: #111111 !important;
}
/* Selected options inside multiselect: blue chip, white text */
[data-baseweb="tag"] {background: #1E63E9 !important;}
[data-baseweb="tag"] span,
[data-baseweb="tag"] svg {color: #FFFFFF !important; fill: #FFFFFF !important;}

/* Keep text inside blue buttons white (must stay last) */
a[data-testid="stPageLink-NavLink"] p,
a[data-testid="stPageLink-NavLink"] span,
.stButton button p,
.stDownloadButton button p,
[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------- Front page ----------
def home():
    st.markdown(
        """
<div class="hero">
  <h1>CODENIXIA</h1>
  <h3>AI-Powered Business Assistant</h3>
  <p>Ask our AI chatbot about courses and internships, submit your details,
     and let our team reach out to you automatically.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.markdown(
        '<div class="card"><h4>🤖 AI Chatbot</h4>'
        "<p>Get instant answers about our AI / LLM / Automation programs.</p></div>",
        unsafe_allow_html=True,
    )
    c2.markdown(
        '<div class="card"><h4>📝 Lead Form</h4>'
        "<p>Share your details and get an automatic confirmation email.</p></div>",
        unsafe_allow_html=True,
    )
    c3.markdown(
        '<div class="card"><h4>📊 Admin Dashboard</h4>'
        "<p>Track leads, update status and view analytics in one place.</p></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="footer">Codenixia · Pune · www.codenixia.com</div>',
        unsafe_allow_html=True,
    )


# ---------- Pages ----------
home_page = st.Page(home, title="Home", icon="🏢", default=True)
chatbot_page = st.Page("pages/1_Chatbot.py", title="Chatbot", icon="🤖")
lead_page = st.Page("pages/2_Lead_Form.py", title="Lead Form", icon="📝")
admin_page = st.Page("pages/3_Admin_Dashboard.py", title="Admin Dashboard", icon="📊")

# Hide the default sidebar menu; we use our own top buttons
pg = st.navigation([home_page, chatbot_page, lead_page, admin_page], position="hidden")

# ---------- Top bar (shown on every page) ----------
b0, b1, b2, b3 = st.columns([2.2, 1, 1, 1.3], vertical_alignment="center")
with b0:
    st.markdown('<div class="brand">CODE<span>NIXIA</span></div>', unsafe_allow_html=True)
with b1:
    st.page_link(chatbot_page, label="Chatbot", icon="🤖", use_container_width=True)
with b2:
    st.page_link(lead_page, label="Lead Form", icon="📝", use_container_width=True)
with b3:
    st.page_link(admin_page, label="Admin Dashboard", icon="📊", use_container_width=True)
st.divider()

pg.run()