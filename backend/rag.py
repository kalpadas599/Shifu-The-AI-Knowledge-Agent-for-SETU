# backend/rag.py
import os
import json
import faiss
import numpy as np
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Tuple
from sentence_transformers import SentenceTransformer  # local embeddings [web:122]
from web_crawler import crawl_setuschool

from dotenv import load_dotenv

# Load .env from the backend directory
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in environment or .env file")

DATA_JSON_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "setuschool_docs.json")
FAISS_INDEX_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "faiss_index.bin")

#EMBEDDING_MODEL = "models/text-embedding-004"
#EMBEDDING_DIM = 768
#CHAT_MODEL = "gemini-pro"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"  # small, 384-dim [web:122]
_sentence_model = SentenceTransformer(EMBED_MODEL_NAME)
EMBEDDING_DIM = 384


# ------------ Crawl ------------

def is_same_domain(url: str, root: str) -> bool:
    return urlparse(url).netloc == urlparse(root).netloc

def extract_text_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return " ".join(soup.stripped_strings)

def crawl_site(root_url: str, max_pages: int = 30) -> List[dict]:
    """
    Fallback: static docs instead of real crawling (for demo / offline use).
    Use short, realistic text snippets copied from public SetuSchool pages.
    """
    return [
        {
            "url": "https://setuschool.com",
            "text": (
                "SetuSchool is an AI and data upskilling platform focused on "
                "practical, industry-ready programs. It offers live workshops, "
                "hands-on projects, and mentorship for data, AI and GenAI roles."
            )
        },
        {
            "url": "https://ai.setuschool.com/course/107/Vibe_Code_GenAI",
            "text": (
                "Vibe Code GenAI is a workshop on GenAI application development. "
                "Learners build end-to-end GenAI apps, learn prompt engineering, "
                "API integration, and deployment of real-world GenAI projects."
            )
        },
        {
            "url": "https://ai.setuschool.com/contact",
            "text": (
                "For queries about SetuSchool programs, learners can reach out "
                "via the contact form on ai.setuschool.com/contact or use the "
                "email and social links provided on that page."
            )
        }
    ]


# ------------ Embeddings + index build ------------

def get_embeddings(texts: List[str]) -> np.ndarray:
    """
    Local embeddings using sentence-transformers (no Gemini / no OpenAI).
    """
    if isinstance(texts, str):
        texts = [texts]
    vectors = _sentence_model.encode(
        texts,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return vectors.astype("float32")


def build_index(root_url: str = "https://setuschool.com"):
    docs = crawl_site(root_url)
    os.makedirs(os.path.dirname(DATA_JSON_PATH), exist_ok=True)

    if not docs:
        print("No documents crawled from", root_url)
        return

    chunks: List[str] = []
    chunk_sources: List[dict] = []
    max_chunk_len = 600

    for doc_id, doc in enumerate(docs):
        text = doc["text"]
        url = doc["url"]
        start = 0
        while start < len(text):
            chunk = text[start:start + max_chunk_len]
            if len(chunk.strip()) > 0:
                chunks.append(chunk)
                chunk_sources.append({"url": url, "doc_id": doc_id})
            start += max_chunk_len

    print("Number of chunks:", len(chunks))
    if not chunks:
        print("No chunks created, cannot build index.")
        return

    embeddings = get_embeddings(chunks)
    embeddings = np.asarray(embeddings, dtype="float32")
    if embeddings.ndim == 1:
        embeddings = embeddings.reshape(1, -1)

    print("Embeddings shape:", embeddings.shape)

    index = faiss.IndexFlatL2(EMBEDDING_DIM)
    index.add(embeddings)
    faiss.write_index(index, FAISS_INDEX_PATH)

    with open(DATA_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump({"chunks": chunks, "sources": chunk_sources}, f, ensure_ascii=False, indent=2)

    print("Index built successfully.")


# ------------ Load index + retrieve ------------

def load_index() -> Tuple[faiss.IndexFlatL2, List[str], List[dict]]:
    index = faiss.read_index(FAISS_INDEX_PATH)
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return index, data["chunks"], data["sources"]

_index = None
_chunks: List[str] = []
_sources: List[dict] = []

def ensure_index_loaded():
    global _index, _chunks, _sources
    if _index is None:
        _index, _chunks, _sources = load_index()

def retrieve(query: str, k: int = 5):
    ensure_index_loaded()
    q_emb = get_embeddings([query])
    D, I = _index.search(q_emb, k)
    results = []
    for idx in I[0]:
        chunk = _chunks[idx]
        source = _sources[idx]
        results.append((chunk, source))
    return results

# ------------ LLM + answer_query ------------

def call_llm(prompt: str, system_prompt: str = "") -> str:
    """
    Call Groq API to generate natural language responses.
    Uses the openai/gpt-oss-120b model via Groq's API.
    """
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}"
        }
        
        payload = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "model": "openai/gpt-oss-120b",
            "temperature": 1,
            "max_completion_tokens": 8192,
            "top_p": 1
        }
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            print(f"Groq API error: {response.status_code} - {response.text}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again or visit setuschool.com for more information."
            
    except Exception as e:
        print(f"Error calling Groq API: {str(e)}")
        return "I apologize, but I'm experiencing technical difficulties. Please try again later or visit setuschool.com directly."


def answer_query(query: str, chat_history: list):
    # Retrieve top-k chunks from FAISS
    retrieved = retrieve(query, k=5)

    # If nothing was retrieved, return a safe fallback
    if not retrieved:
        fallback = (
            "Right now I do not have enough indexed information to answer this question. "
            "Please check the SetuSchool website for more details or contact their support team."
        )
        return fallback, []

    # Build context from retrieved chunks
    context_texts = [f"Source URL: {r[1]['url']}\n\n{r[0]}" for r in retrieved]
    context_block = "\n\n---\n\n".join(context_texts)

    # Build short conversation history
    history_text = ""
    for turn in chat_history[-5:]:
        history_text += f"{turn['role'].upper()}: {turn['content']}\n"

    system_prompt = (
        "You are Shifu, an AI guide for SetuSchool.\n"
        "Use ONLY the context from setuschool.com below to answer.\n"
        "Be concise and give specific guidance (courses, next steps, contact options).\n"
        "If answer is not in context, say you are not sure and point the user to the website."
    )

    prompt = (
        f"{system_prompt}\n\n"
        f"Conversation so far:\n{history_text}\n\n"
        f"User question: {query}\n\n"
        f"Context:\n{context_block}"
    )

    answer = call_llm(prompt)
    used_sources = [{"url": r[1]["url"], "chunk": r[0]} for r in retrieved]
    return answer, used_sources

# ------------ CLI build ------------

if __name__ == "__main__":
    build_index("https://setuschool.com")
