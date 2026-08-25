import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI  # Used with HuggingFace Router (OpenAI-compatible)
from pydantic import BaseModel

import database
import agent_router

# Load environment variables from .env file
load_dotenv()

app = FastAPI(
    title="CRM AI Agent API",
    description="Phase 5 & 6 — CRM Tools + SQLite Integration",
    version="2.0.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


# In-memory conversation history (kept for the lifetime of the server process)
MAX_HISTORY = 20  # System prompt + up to 19 conversation messages
conversation_history = [
    {"role": "system", "content": agent_router.SYSTEM_PROMPT}
]


def get_ai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(
        api_key=api_key,
        base_url="https://router.huggingface.co/v1",
    )


@app.get("/")
def read_root():
    """
    Root status check endpoint.
    """
    api_configured = bool(get_ai_client())
    return {
        "status": "online",
        "message": "FastAPI CRM Backend is running",
        "database": "SQLite (crm.db)",
        "ai_enabled": api_configured
    }


@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    """
    POST /chat - Process user message with HuggingFace model + SQLite CRM tools + Memory.
    """
    client = get_ai_client()

    if not client:
        return {
            "response": f"[AI Response Placeholder]: Received '{request.message}'. Please set a valid HuggingFace token in backend/.env."
        }

    try:
        ai_reply = agent_router.process_chat_message(
            client=client,
            history=conversation_history,
            user_message=request.message
        )

        # Trim history — keep system prompt (index 0) + latest 19 messages
        if len(conversation_history) > MAX_HISTORY:
            conversation_history[:] = [
                conversation_history[0]
            ] + conversation_history[-(MAX_HISTORY - 1):]

        return {"response": ai_reply}
    except Exception as e:
        return {
            "response": f"AI Agent Error: {str(e)}"
        }

