from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from app.services.market_data import get_fundamentals
from app.services.scoring import calculate_health_score
import os

router = APIRouter()


class CompareRequest(BaseModel):
    tickers: List[str]


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )


SUMMARY_PROMPT = PromptTemplate.from_template(
    "You are an expert equity analyst. Compare the following companies based on this data:\n\n"
    "{rows}\n\n"
    "Write a short 'Winner Summary' (2-3 sentences) naming the strongest pick and why, "
    "followed by one sentence of investment recommendation. Keep it under 80 words."
)


@router.post("/")
async def compare_stocks(request: CompareRequest):
    if len(request.tickers) < 2:
        raise HTTPException(status_code=400, detail="Provide at least 2 tickers to compare.")
    if len(request.tickers) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 tickers per comparison.")

    try:
        comparison = []
        for ticker in request.tickers:
            fundamentals = get_fundamentals(ticker.upper())
            scoring = calculate_health_score(fundamentals)
            comparison.append({
                "ticker": ticker.upper(),
                "name": fundamentals.get("name"),
                "revenue_growth": fundamentals.get("revenue_growth"),
                "profit_margin": fundamentals.get("profit_margin"),
                "pe_ratio": fundamentals.get("pe_ratio"),
                "market_cap": fundamentals.get("market_cap"),
                "debt_to_equity": fundamentals.get("debt_to_equity"),
                "roe": fundamentals.get("roe"),
                "health_score": scoring["score"],
                "grade": scoring["grade"],
            })

        best = max(comparison, key=lambda c: c["health_score"])

        rows_text = "\n".join(
            f"{c['ticker']} ({c['name']}): health_score={c['health_score']}, grade={c['grade']}, "
            f"pe={c['pe_ratio']}, revenue_growth={c['revenue_growth']}, roe={c['roe']}"
            for c in comparison
        )

        llm = get_llm()
        summary = llm.invoke(SUMMARY_PROMPT.format(rows=rows_text)).content

        return {
            "comparison": comparison,
            "winner": best["ticker"],
            "summary": summary,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
