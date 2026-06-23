from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from app.db.session import get_db
from app.models.analysis import ChatHistory
from app.services.rag.pipeline import retrieve_context
from app.core.security import get_current_user_optional
from app.models.user_portfolio import User
import os

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    ticker: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[str]
    ticker: Optional[str] = None


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )


CHAT_PROMPT = PromptTemplate.from_template(
    "You are FinPilot AI, a personal investment research copilot for retail investors.\n"
    "Answer the user's question clearly and concisely, citing the context below when relevant.\n"
    "If the context doesn't contain enough information, rely on your general financial knowledge but say so.\n\n"
    "Context from uploaded reports / research for {ticker}:\n{context}\n\n"
    "User question: {message}\n\n"
    "Respond in clean Markdown. Be direct and avoid hedging excessively."
)


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    try:
        ticker = request.ticker or "GENERAL"
        sources = retrieve_context(request.message, ticker, k=4) if request.ticker else []

        llm = get_llm()
        prompt = CHAT_PROMPT.format(
            ticker=ticker,
            context="\n---\n".join(sources) if sources else "No specific document context available.",
            message=request.message,
        )
        result = llm.invoke(prompt)
        answer = result.content

        chat_record = ChatHistory(
            user_id=current_user.id if current_user else None,
            query=request.message,
            response=answer,
            context_used=sources,
        )
        db.add(chat_record)
        db.commit()

        return ChatResponse(response=answer, sources=sources, ticker=request.ticker)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_chat_history(
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    query = db.query(ChatHistory)
    if current_user is not None:
        query = query.filter(ChatHistory.user_id == current_user.id)
    records = query.order_by(ChatHistory.created_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "query": r.query,
            "response": r.response,
            "created_at": r.created_at,
        }
        for r in records
    ]
