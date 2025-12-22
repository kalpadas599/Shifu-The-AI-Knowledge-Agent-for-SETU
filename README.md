# Shifu – SetuSchool AI Knowledge Agent

Shifu is a simple AI-powered conversational agent for SetuSchool.  
It answers user questions about SetuSchool using only information from a small knowledge base (simulating setuschool.com), and logs all interactions into SQLite for automated daily reporting.

<img width="753" height="889" alt="Image" src="https://github.com/user-attachments/assets/0861c041-a0a2-4f29-bf8d-3403507c7873" />

This project is designed as an interview-friendly, minimal RAG (Retrieval-Augmented Generation) system:

- **Frontend**: HTML/CSS/Vanilla JS chat UI
- **Backend**: FastAPI
- **Retrieval**: SentenceTransformers (`all-MiniLM-L6-v2`) + FAISS vector index
- **LLM layer**: Groq API (`openai/gpt-oss-120b` model)
- **Storage & Reporting**: SQLite (conversations, messages, daily_reports)


## Features

- Chat-like UI for Shifu (customer-facing assistant)
- RAG pipeline:
  - Knowledge stored as static text snippets from SetuSchool public pages
  - Encoded with `all-MiniLM-L6-v2` (384-dim embeddings)
  - Stored and retrieved using FAISS
- Conversation context maintained via `session_id` + last few turns
- Logging to SQLite:
  - `conversations` table (session_id, inferred contact details)
  - `messages` table (user/assistant messages + inferred intent)
- Daily reporting (simple local summarizer):
  - Generates an end-of-day summary
  - Produces example actionable items
  - Stores them in `daily_reports` table


## Project Structure

shifu/<br>
├── backend/ <br>
│   ├── main.py            # FastAPI server (chat endpoint, routing)<br>
│   ├── rag.py             # RAG pipeline: scraping, chunking, embeddings, FAISS<br>
│   ├── db.py              # SQLite database for logging user interactions<br>
│   ├── reporting.py       # Auto daily summary generator<br>
│   ├── venv/              # Virtual environment (ignored in Git)<br>
│   └── __pycache__/       # Cache files<br>
│<br>
├── frontend/<br>
│   └── index.html         # Chat UI<br>
│<br>
├── data/<br>
│   ├── setuschool_docs.json   # Scraped website text chunks<br>
│   └── faiss_index.bin        # Vector index<br>
│<br>
├── requirements.txt       # Python dependencies<br>
└── README.md              # Project documentation<br>

<img width="1018" height="771" alt="Image" src="https://github.com/user-attachments/assets/14d0bf87-147e-4c97-a457-bc4d5eea75a7" />

## 2. requirements.txt
## 3. Data scraping and RAG setup (rag.py)
This module:
- Crawls https://setuschool.com (and https://ai.setuschool.com if you want)
- Extracts clean text
- Splits into chunks
- Embeds chunks
- Builds/saves a FAISS index
- Provides answer_query used by the API.

## 4. SQLite logging and reporting (db.py)
This module defines the logging tables:
- conversations: one row per conversation session
- messages: all user and assistant turns
- daily_reports: store generated end-of-day summaries.
  
## 5. Automated reporting (reporting.py)
This reads messages for a given date and asks the LLM to:
- Summarize the day in natural language
- Emit clear, categorized, actionable items (lead generation, product insights, etc.).

## 6. FastAPI app (main.py)
This exposes:

- POST /chat: Shifu conversational endpoint
- GET /health: simple health check
- POST /daily-report: generate report for a given date (for demo, you can hit it manually or via cron).<br>
Conversation context is maintained by session_id which the frontend stores in localStorage or a cookie.

## ⚙️ Installation & Setup
1️⃣ Clone the repository
```
git clone https://github.com/your-username/shifu.git
cd shifu
```
2️⃣ Create virtual environment
```
cd backend
python -m venv venv
venv\Scripts\activate    # Windows
```
3️⃣ Install dependencies
```
pip install -r requirements.txt
```
4️⃣ Add environment variables

Create a `.env` inside `/backend`:
```
GROQ_API_KEY=your_groq_api_key_here
```
Then run:
```
python db.py
```

5️⃣ Build the knowledge index (RAG)
```
python rag.py
```
This creates:

- data/setuschool_docs.json
- data/faiss_index.bin

6️⃣ Run the backend server
```
uvicorn main:app --reload --port 8000
```
Then check if status is ok:
```
(http://127.0.0.1:8000/health)
```
7️⃣ Open frontend
```
frontend/index.html
http://localhost:5500/index.html
```







