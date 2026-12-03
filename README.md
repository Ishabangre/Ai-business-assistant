# Codenixia AI Assistant

An AI-powered business assistant built for the **Codenixia AI / LLM / Automation Internship Program (Round 1 Assessment)**. It combines an LLM chatbot with Retrieval-Augmented Generation (RAG), a lead capture form, automated email workflows, and an admin dashboard in one Streamlit application.

**Live App:** https://codenixia-ai-assistant.streamlit.app/

**GitHub Repository:** https://github.com/Ishabangre/Ai-business-assistant

**Demo Video:** https://drive.google.com/file/d/1cUEm6X8x-2TjRpZlfCAYdosQzEmygYl_/view?usp=sharing

**Admin Dashboard login password:** Codenixia

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Architecture](#architecture)
4. [Project Structure](#project-structure)
5. [Setup Instructions](#setup-instructions)
6. [Configuration](#configuration)
7. [Changing the Company Email (Email Setup Guide)](#changing-the-company-email-email-setup-guide)
8. [Admin Dashboard Access](#admin-dashboard-access)
9. [Usage Guide](#usage-guide)
10. [Automation Workflows](#automation-workflows)
11. [Deployment](#deployment)
12. [Limitations and Future Improvements](#limitations-and-future-improvements)

---

## Features

### 1. AI Chatbot with RAG
- Answers questions about Codenixia: courses, internships, pricing, FAQs, contact details and how to apply.
- Powered by the Google Gemini API with a custom system prompt.
- **RAG (Retrieval-Augmented Generation):** the company knowledge base (`knowledge/` folder) is split into chunks, embedded with Gemini embeddings, and stored in a local cache. For each question, the most relevant chunks are retrieved using cosine similarity and added to the prompt, so answers are grounded in real company data.
- Keeps chat history within a session for contextual replies.
- Automatic retry and fallback model if the main model is busy or unavailable.
- If retrieval fails, the bot still answers using the base prompt (graceful degradation).
- Every conversation is logged to the database.

### 2. Lead Capture System
- Form with name, email, phone, interest area, and message.
- Input validation (required fields, email format, phone digits).
- Data is stored in SQLite.

### 3. Automation Workflow
- Form submission triggers a chain of automatic actions:
  1. Lead is saved to the database.
  2. A confirmation email is sent to the lead.
  3. A "New Lead" notification email is sent to the admin.
- Chatbot interaction triggers automatic response generation and logging.
- Email failures never block lead storage (graceful error handling).

### 4. Admin Dashboard (password protected)
- Metrics: total leads, leads today, last 7 days, conversion rate, total chats.
- Search and filters by name/email, interest, status, and date range.
- Lead status management: New, Contacted, Converted, Rejected.
- Delete lead (with confirmation).
- Analytics charts: leads by interest, leads by status, leads per day.
- Chat log viewer with keyword search.
- CSV export for leads and chat logs.

### 5. User Interface
- Clean white and blue theme.
- Home page with feature overview and a top navigation bar on every page.

---

## Tech Stack

| Area | Technology |
|---|---|
| Language | Python 3.10+ |
| App Framework / UI | Streamlit |
| AI / LLM | Google Gemini API (`google-genai` SDK) |
| Retrieval (RAG) | Gemini embeddings, cosine similarity with NumPy, JSON embedding cache |
| Database | SQLite |
| Data Handling | pandas, NumPy |
| Email Automation | Python `smtplib` with Gmail SMTP (App Password) |
| Configuration | python-dotenv, Streamlit Secrets |
| Hosting | Streamlit Community Cloud |
| Version Control | Git and GitHub |

---

## Architecture
![Architecture Diagram](docs/architecture_diagram.png)

```
                         +----------------------+
                         |        User          |
                         +----------+-----------+
                                    |
                                    v
                 +------------------+-------------------+
                 |      Streamlit Frontend (app.py)      |
                 |  Home | Chatbot | Lead Form | Admin   |
                 +---+---------------+----------+-------+
                     |               |          |
           +---------v--+     +------v-----+    +----------v---------+
           |  Chatbot   |     | Lead Form  |    | Admin Dashboard    |
           +------+-----+     +------+-----+    +----------+---------+
                  |                  |                     |
                  v                  v                     |
          +-------+--------+  +------+--------+            |
          |    llm.py      |  |    db.py      |<-----------+
          | prompt + retry |  |    SQLite     |  (read, update, delete)
          +---+--------+---+  +------+--------+
              |        |             |
              |        v             v
              |  +-----+------+  +---+---------------+
              |  |  rag.py    |  | email_service.py  |
              |  | embeddings |  | Gmail SMTP        |
              |  | + cosine   |  +---+---------------+
              |  +-----+------+      |
              |        |             +---------------+---------------+
              |        v             v                               v
              |  knowledge/*.md   Confirmation email         New Lead notification
              |  (company data)   (to the lead)              (to the admin)
              v
        Gemini API (generation + embeddings)
```

### Data Flow

1. **Chat:** The user message goes to `llm.py`. `rag.py` embeds the question and retrieves the top 3 relevant chunks from the knowledge base. The chunks, system prompt and chat history are sent to Gemini. The reply is shown to the user and stored in the `chat_logs` table.
2. **Lead:** Form input is validated, saved in the `leads` table, then `email_service.py` sends two emails.
3. **Admin:** The dashboard reads from SQLite, and the admin can filter, update status, delete, and export data.

---

## Project Structure

```
ai-business-assistant/
├── app.py                    # Entry point: theme, navigation, home page
├── pages/
│   ├── 1_Chatbot.py          # Chat interface
│   ├── 2_Lead_Form.py        # Lead capture form and automation trigger
│   └── 3_Admin_Dashboard.py  # Admin panel
├── utils/
│   ├── llm.py                # Gemini integration (prompt, RAG context, retry, fallback)
│   ├── rag.py                # Chunking, embeddings, cosine similarity retrieval
│   ├── db.py                 # SQLite functions
│   └── email_service.py      # Email automation (SMTP)
├── knowledge/                # Company knowledge base used by RAG
│   ├── about_codenixia.md
│   ├── faqs.md
│   ├── courses.md
│   ├── contact.md
│   ├── selection_process.md
│   └── how_to_apply.md
├── data/                     # SQLite database and embedding cache are created here
├── .streamlit/
│   └── config.toml           # Theme configuration
├── requirements.txt
├── .env.example              # Template for environment variables
├── .gitignore
└── README.md
```

---

## Setup Instructions

### Prerequisites
- Python 3.10 or higher
- A Google Gemini API key (from https://aistudio.google.com)
- A Gmail account with 2-Step Verification and an App Password (for emails)

### Steps

1. **Clone the repository**
   ```bash
   git clone YOUR_GITHUB_REPO_LINK
   cd ai-business-assistant
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create the environment file**

   Copy `.env.example` to `.env` and fill in your values (see [Configuration](#configuration)).

5. **Find a Gemini embedding model name (for RAG)**

   Model names change over time, so list the ones available to your key:
   ```python
   import os
   from dotenv import load_dotenv
   from google import genai

   load_dotenv()
   client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
   for m in client.models.list():
       if "embedContent" in (getattr(m, "supported_actions", None) or []):
           print(m.name)
   ```
   Put one of the printed names (without the `models/` prefix) in `EMBEDDING_MODEL`.

6. **Run the app**
   ```bash
   streamlit run app.py
   ```

7. Open http://localhost:8501 in your browser.

---

## Configuration

All secrets are read from environment variables. Nothing is hardcoded.

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Main Gemini model for answers |
| `GEMINI_FALLBACK_MODEL` | Backup model used if the main model fails |
| `EMBEDDING_MODEL` | Gemini embedding model used by RAG |
| `EMAIL_SENDER` | Gmail address that sends the emails |
| `EMAIL_APP_PASSWORD` | 16-character App Password of the sender account |
| `ADMIN_EMAIL` | Address that receives "New Lead" notifications |
| `ADMIN_PASSWORD` | Password for the Admin Dashboard |

Example `.env`:

```
GEMINI_API_KEY=your_gemini_key_here
GEMINI_MODEL=your_main_gemini_model
GEMINI_FALLBACK_MODEL=your_backup_gemini_model
EMBEDDING_MODEL=your_embedding_model
EMAIL_SENDER=your_gmail@gmail.com
EMAIL_APP_PASSWORD=your_16_letter_app_password
ADMIN_EMAIL=admin_email@gmail.com
ADMIN_PASSWORD=choose_a_strong_password
```

The `.env` file is listed in `.gitignore` and is never uploaded to GitHub.

---

## Changing the Company Email (Email Setup Guide)

The sender account, the admin notification address and all credentials are stored as configuration, **not in the code**. A company can plug in its own email without editing any Python file.

### How the email system works

| Setting | Purpose |
|---|---|
| `EMAIL_SENDER` | The "From" address. Every email is sent from this account. |
| `EMAIL_APP_PASSWORD` | The app-specific password of that account (not the normal login password). |
| `ADMIN_EMAIL` | Where the "New Lead" notification is delivered. Can be a different address. |

On every lead submission, two emails are sent:
1. A confirmation to the address the **lead typed in the form**.
2. A "New Lead" notification to `ADMIN_EMAIL`.

### Step 1: Prepare the company sender account

Use a Gmail account or a Google Workspace business email (for example `hr@company.com`).

1. Sign in to the account and open **Google Account, Security**.
2. Turn on **2-Step Verification** (required by Google).
3. Open https://myaccount.google.com/apppasswords.
4. Enter an app name such as `Codenixia App` and click **Create**.
5. Copy the 16-character password and remove the spaces.

> A normal Gmail password will not work with SMTP. An App Password is required.

### Step 2: Update the settings

**Running locally:** edit the `.env` file.

```
EMAIL_SENDER=hr@company.com
EMAIL_APP_PASSWORD=abcdefghijklmnop
ADMIN_EMAIL=admin@company.com
```

Save the file and restart the app (`Ctrl + C`, then `streamlit run app.py`).

**Deployed on Streamlit Community Cloud:** open the app, then **Settings, Secrets**, and set:

```toml
EMAIL_SENDER = "hr@company.com"
EMAIL_APP_PASSWORD = "abcdefghijklmnop"
ADMIN_EMAIL = "admin@company.com"
```

Save. The app restarts automatically and starts sending emails from the new account.

### Step 3: Test

Submit the Lead Form with an email address you can access. You should receive the confirmation email, and the admin address should receive the notification. If sending fails, the lead is still saved and the form shows the error message.

### Notes
- The current implementation uses Gmail SMTP (`smtp.gmail.com`, port 465). Google Workspace accounts work the same way.
- To use another provider (Outlook, Zoho, SendGrid, etc.), change the SMTP host and port in `utils/email_service.py`.
- Gmail allows roughly 500 emails per day on a free account.
- Never commit the App Password to GitHub. If it leaks, delete it in Google Account settings and create a new one.

---

## Admin Dashboard Access

The Admin Dashboard is password protected because it contains personal data (names, emails, phone numbers).

- **Where to find it:** click **Admin Dashboard** in the top navigation bar.
- **Password:** the value of the `ADMIN_PASSWORD` setting.
- **Demo password for evaluators (live app):** `YOUR_DEMO_ADMIN_PASSWORD`

### Setting or changing the password

- **Locally:** set `ADMIN_PASSWORD` in the `.env` file and restart the app.
- **Deployed:** set `ADMIN_PASSWORD = "codenixia"` in **Settings, Secrets** on Streamlit Community Cloud.

The app reads Streamlit Secrets first and falls back to `.env`. If no password is configured, the dashboard refuses to open.

> The demo password above is for evaluation only. In real use, replace it with a strong private password.

---

## Usage Guide

### For visitors
1. Open the **Chatbot** page and ask about courses, internships, pricing, or how to apply.
2. Open the **Lead Form** page, fill in your details, and submit.
3. Check your inbox for the confirmation email.

### For admins
1. Open the **Admin Dashboard** page and log in with the admin password.
2. View metrics and analytics on the Leads and Analytics tabs.
3. Use the filters to find leads, then update a lead's status or delete it under "Manage a lead".
4. Download leads or chat logs as CSV files.
5. Review chatbot conversations in the Chat Logs tab.

### Updating the chatbot's knowledge
Edit or add Markdown (`.md`) or text (`.txt`) files in the `knowledge/` folder and restart the app. New content is embedded automatically and cached in `data/embeddings_cache.json`.

---

## Automation Workflows

| Workflow | Trigger | Actions |
|---|---|---|
| Lead capture to notification | Lead form submitted | Validate, save to SQLite, email the lead, email the admin |
| Chatbot response generation | User sends a chat message | Retrieve knowledge (RAG), call Gemini, display reply, log the exchange in the database |

**Error handling:** if an email fails, the lead is still saved and the user sees a clear message. If a Gemini model is busy, the app retries and then switches to the fallback model. If retrieval fails, the chatbot answers without extra context.

---

## Deployment

The app is deployed on **Streamlit Community Cloud**:

1. Push the code to a public GitHub repository.
2. On https://share.streamlit.io, create a new app and select the repository and `app.py` as the main file.
3. Under *Advanced settings, Secrets*, add all variables from the [Configuration](#configuration) section in TOML format (`NAME = "value"`).
4. Deploy and open the generated live link.

---

## Limitations and Future Improvements

**Current limitations**
- SQLite and the embedding cache on Streamlit Community Cloud are not persistent. Data may reset when the app restarts or redeploys. This is acceptable for a demo but not for production.
- Admin login uses a single shared password.
- Gmail SMTP has a daily sending limit (about 500 emails per day).
- The knowledge base was written from public information on www.codenixia.com (2025). Prices, offers and programs may have changed, so the chatbot advises users to confirm on the website.

**Planned improvements**
- Move storage to a hosted database (PostgreSQL or MongoDB) for persistence.
- Use a dedicated vector database for larger knowledge bases.
- Add a FastAPI backend to separate the API layer from the UI.
- Role-based admin authentication.
- HTML email templates and WhatsApp notification support.

---

## Author

**isha bangre**
Submitted for the Codenixia AI / LLM / Automation Internship Program 
