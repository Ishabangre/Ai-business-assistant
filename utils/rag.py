import os
import json
import glob
import hashlib
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge")
CACHE_PATH = os.path.join(BASE_DIR, "data", "embeddings_cache.json")

client = genai.Client(api_key=API_KEY) if API_KEY else None

_index = None  # {"chunks": [...], "matrix": np.ndarray} built once, then reused


def _load_chunks(max_chars=700):
    """Read knowledge files and split them into chunks of about max_chars."""
    chunks = []
    files = sorted(
        glob.glob(os.path.join(KNOWLEDGE_DIR, "*.md"))
        + glob.glob(os.path.join(KNOWLEDGE_DIR, "*.txt"))
    )
    for path in files:
        source = os.path.basename(path)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        current = ""
        for block in text.split("\n\n"):
            block = block.strip()
            if not block:
                continue
            if current and len(current) + len(block) > max_chars:
                chunks.append({"source": source, "text": current})
                current = block
            else:
                current = f"{current}\n\n{block}" if current else block
        if current:
            chunks.append({"source": source, "text": current})
    return chunks


def _embed(texts, task_type):
    """Turn a list of texts into a list of vectors using the Gemini embedding model."""
    vectors = []
    for i in range(0, len(texts), 50):  # send in batches
        batch = texts[i:i + 50]
        resp = client.models.embed_content(
            model=EMBED_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(task_type=task_type),
        )
        vectors.extend([e.values for e in resp.embeddings])
    return vectors


def _key(text):
    return hashlib.sha256(f"{EMBED_MODEL}|{text}".encode("utf-8")).hexdigest()


def _build_index():
    """Embed all chunks (using a disk cache so we only embed new/changed text)."""
    chunks = _load_chunks()
    if not chunks:
        return None

    cache = {}
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except Exception:
            cache = {}

    missing = [c for c in chunks if _key(c["text"]) not in cache]
    if missing:
        new_vectors = _embed([c["text"] for c in missing], "RETRIEVAL_DOCUMENT")
        for c, v in zip(missing, new_vectors):
            cache[_key(c["text"])] = v
        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f)

    matrix = np.array([cache[_key(c["text"])] for c in chunks], dtype=float)
    matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)  # normalise
    return {"chunks": chunks, "matrix": matrix}


def retrieve(query, k=3):
    """Return the top-k most relevant chunks for the query: [{source, text, score}]."""
    global _index
    if client is None or not EMBED_MODEL:
        return []
    try:
        if _index is None:
            _index = _build_index()
        if _index is None:
            return []
        q = np.array(_embed([query], "RETRIEVAL_QUERY")[0], dtype=float)
        q = q / np.linalg.norm(q)
        scores = _index["matrix"] @ q  # cosine similarity
        top = np.argsort(scores)[::-1][:k]
        return [
            {
                "source": _index["chunks"][i]["source"],
                "text": _index["chunks"][i]["text"],
                "score": float(scores[i]),
            }
            for i in top
        ]
    except Exception as e:
        print(f"[RAG error] {e}")
        return []  # fall back to a normal answer without context