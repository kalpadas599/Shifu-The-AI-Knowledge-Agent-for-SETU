# backend/main.py
import uuid
from datetime import date
from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from db import init_db, get_or_create_conversation, log_message, update_conversation_contact
from rag import answer_query
from reporting import generate_daily_summary

app = FastAPI(title="Shifu - AI Knowledge Agent (Groq)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    history: List[ChatMessage] = []
    user_name: Optional[str] = None
    user_email: Optional[str] = None
    user_phone: Optional[str] = None

class ChatResponse(BaseModel):
    session_id: str
    reply: str

class DailyReportRequest(BaseModel):
    report_date: Optional[str] = None

def infer_intent(message: str) -> str:
    m = message.lower()
    if "course" in m or "program" in m:
        return "course_inquiry"
    if "fees" in m or "price" in m or "cost" in m:
        return "pricing"
    if "roadmap" in m or "career" in m:
        return "career_guidance"
    if "contact" in m or "email" in m:
        return "contact_info"
    return "general"

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    conv_id = get_or_create_conversation(session_id)

    if any([req.user_name, req.user_email, req.user_phone]):
        update_conversation_contact(conv_id, req.user_name, req.user_email, req.user_phone)

    intent = infer_intent(req.message)
    log_message(conv_id, "user", req.message, intent=intent)

    history_dicts = [{"role": h.role, "content": h.content} for h in req.history]
    reply, _sources = answer_query(req.message, history_dicts)

    log_message(conv_id, "assistant", reply, intent=None)

    return ChatResponse(session_id=session_id, reply=reply)

@app.post("/daily-report")
async def daily_report(req: DailyReportRequest):
    if req.report_date:
        target_date = date.fromisoformat(req.report_date)
    else:
        target_date = date.today()
    summary = generate_daily_summary(target_date)
    return {"date": target_date.isoformat(), "summary": summary}
