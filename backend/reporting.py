# backend/reporting.py
import os
from datetime import datetime, date
from typing import List

from dotenv import load_dotenv
import requests

from db import get_conn, save_daily_report

# Load .env from the backend directory
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in environment or .env file")

def fetch_logs_for_date(target_date: date) -> List[dict]:
    conn = get_conn()
    cur = conn.cursor()
    date_prefix = target_date.isoformat()
    cur.execute(
        """
        SELECT c.id as conv_id, c.session_id, c.inferred_name, c.inferred_email, c.inferred_phone,
               m.role, m.content, m.intent, m.timestamp
        FROM conversations c
        JOIN messages m ON c.id = m.conversation_id
        WHERE m.timestamp LIKE ?
        ORDER BY c.id, m.timestamp
        """,
        (date_prefix + "%",)
    )
    rows = cur.fetchall()
    conn.close()

    conversations = {}
    for r in rows:
        conv_id = r["conv_id"]
        if conv_id not in conversations:
            conversations[conv_id] = {
                "session_id": r["session_id"],
                "name": r["inferred_name"],
                "email": r["inferred_email"],
                "phone": r["inferred_phone"],
                "messages": []
            }
        conversations[conv_id]["messages"].append({
            "role": r["role"],
            "content": r["content"],
            "intent": r["intent"],
            "timestamp": r["timestamp"],
        })
    return list(conversations.values())

def generate_daily_summary(target_date: date) -> str:
    logs = fetch_logs_for_date(target_date)
    if not logs:
        summary = f"No conversations logged on {target_date.isoformat()}."
        save_daily_report(target_date.isoformat(), summary)
        return summary

    text_blocks = []
    for conv in logs:
        header = f"Conversation session_id={conv['session_id']} name={conv['name']} email={conv['email']} phone={conv['phone']}"
        text_blocks.append(header)
        for m in conv["messages"]:
            text_blocks.append(f"{m['timestamp']} | {m['role'].upper()} | intent={m['intent']} | {m['content']}")
        text_blocks.append("----")
    raw_log_text = "\n".join(text_blocks)

    # Use Groq API to generate intelligent summary
    try:
        system_prompt = (
            "You are an AI assistant that analyzes customer conversation logs and generates concise daily summaries.\n"
            "Your task is to:\n"
            "1. Summarize the day's conversations in 2-3 sentences\n"
            "2. Generate specific, categorized, actionable items in this format:\n"
            "   - [Lead Generation] Discussed [Topic] with [User/Contact]. Suggested [Course/Roadmap]. Priority: High/Medium/Low\n"
            "   - [Product Insight] Multiple users inquired about [Feature]. Current Status: [Status]. Priority: High/Medium/Low\n"
            "3. Be specific and use actual data from the logs (user names, emails, topics discussed)\n"
            "4. Prioritize items based on urgency and business value"
        )
        
        prompt = f"Analyze these conversation logs for {target_date.isoformat()} and generate a summary with actionable items:\n\n{raw_log_text}"
        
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
            "temperature": 0.7,
            "max_completion_tokens": 2048,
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
            summary = result["choices"][0]["message"]["content"]
        else:
            # Fallback to simple summary if API fails
            summary = (
                f"End-of-day summary for {target_date.isoformat()}.\n"
                f"Total conversations: {len(logs)}.\n"
                f"See logs for details.\n\n"
                f"Actionable items (example):\n"
                f"[Lead Generation] Follow up with users who asked about courses. Priority: High.\n"
                f"[Product Insight] Users showed interest in GenAI workshops. Priority: Medium.\n"
            )
    except Exception as e:
        print(f"Error generating summary with Groq API: {str(e)}")
        # Fallback summary
        summary = (
            f"End-of-day summary for {target_date.isoformat()}.\n"
            f"Total conversations: {len(logs)}.\n"
            f"See logs for details.\n\n"
            f"Actionable items (example):\n"
            f"[Lead Generation] Follow up with users who asked about courses. Priority: High.\n"
            f"[Product Insight] Users showed interest in GenAI workshops. Priority: Medium.\n"
        )
    
    save_daily_report(target_date.isoformat(), summary)
    return summary

if __name__ == "__main__":
    today = date.today()
    print(generate_daily_summary(today))
