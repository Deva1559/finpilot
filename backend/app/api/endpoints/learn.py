from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
import os

router = APIRouter()

class LearnRequest(BaseModel):
    concept: str

class LearnResponse(BaseModel):
    concept: str
    explanation: str

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )

@router.post("/explain", response_model=LearnResponse)
async def explain_concept(request: LearnRequest):
    try:
        llm = get_llm()
        prompt = PromptTemplate.from_template(
            "You are a friendly, highly skilled financial educator. "
            "A beginner investor has asked you to explain the concept of '{concept}'.\\n\\n"
            "Explain it to them as if they are 15 years old. Use a clear, real-world analogy (like a lemonade stand, buying a car, or running a bakery). "
            "Format the output in clean Markdown. Include a bold heading, the analogy, and a brief summary of why it matters to investors."
        )
        
        response = llm.invoke(prompt.format(concept=request.concept))
        
        return LearnResponse(
            concept=request.concept,
            explanation=response.content
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
