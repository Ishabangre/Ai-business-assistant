import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

from utils.rag import retrieve

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "")

SYSTEM_PROMPT = """
You are the AI business assistant for Codenixia, an EdTech company based in
Pune and Bengaluru that offers training and internship programs in Linux,
Cloud, DevOps, AI, Data Science and more.

How to answer:
- Always reply in English, even if the user writes in another language.
- For greetings and simple questions, reply in 1-2 friendly sentences.
- For "what / how / why / explain / tell me about" questions, give a DETAILED,
  well-structured answer: a short intro, then clear points (bullet points or
  numbered steps), then a helpful closing line.
- Give concrete examples, practical steps and real-world use cases.
- Explain AI, LLM, chatbot, automation, DevOps, cloud, Python and deployment
  concepts in depth when asked, since they relate to our programs.
- End with a relevant follow-up question or a next step when it helps.
- Stay on topic: Codenixia, its programs, careers in tech, and related technology.
  Politely decline unrelated topics.
- When a CONTEXT block is provided, use it as the main source for facts about
  Codenixia. Do not contradict it.
- When quoting prices or offers, mention they may change and the user should
  confirm on www.codenixia.com.
- NEVER invent facts such as fees, dates, duration, stipend or certificates.
  If a detail is not in the context, say it is not available to you and suggest
  the user fill the Lead Form or visit www.codenixia.com.
- If the user shows interest in joining, encourage them to submit the Lead Form.

BASIC FACTS:
- Locations: Pune and Bengaluru
- Website: www.codenixia.com
- Email: info@codenixia.com
"""

client = genai.Client(api_key=API_KEY) if API_KEY else None


def get_reply(history, user_msg):
    """Return (reply_text, sources). sources is a list of knowledge file names used."""
    if client is None:
        return "Error: GEMINI_API_KEY not found. Please check your .env file.", []

    # RAG step: find relevant knowledge chunks for this question
    chunks = retrieve(user_msg, k=3)
    sources = sorted({c["source"] for c in chunks})

    system_prompt = SYSTEM_PROMPT
    if chunks:
        context = "\n\n---\n\n".join(
            f"[{c['source']}]\n{c['text']}" for c in chunks
        )
        system_prompt += f"\n\nCONTEXT (from the Codenixia knowledge base):\n{context}\n"

    # Convert Streamlit history to Gemini format
    contents = []
    for m in history:
        role = "user" if m["role"] == "user" else "model"
        contents.append(
            types.Content(role=role, parts=[types.Part(text=m["content"])])
        )
    contents.append(
        types.Content(role="user", parts=[types.Part(text=user_msg)])
    )

    # Try the main model first, then the fallback model
    models_to_try = [MODEL]
    if FALLBACK_MODEL and FALLBACK_MODEL != MODEL:
        models_to_try.append(FALLBACK_MODEL)

    for model_name in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.6,
                        max_output_tokens=1500,
                    ),
                )
                text = response.text or "Sorry, I could not generate a reply. Please try again."
                return text, sources
            except Exception as e:
                print(f"[LLM error] model={model_name} attempt={attempt + 1}: {e}")
                if "404" in str(e):
                    break  # model not found, retrying will not help
                time.sleep(1)

    return (
        "Sorry, the AI service is busy right now. Please try again shortly, "
        "or fill out the Lead Form and our team will contact you.",
        [],
    )