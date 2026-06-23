from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import os
import json
import requests
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from app.db.session import get_db
from app.models.analysis import NewsAnalysis

router = APIRouter()


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )


SENTIMENT_PROMPT = PromptTemplate.from_template(
    "You are a financial news sentiment engine. For each headline below about {ticker}, "
    "classify sentiment (Positive/Neutral/Negative), predict market impact (High/Medium/Low), "
    "and give a confidence score 0-100.\n\n"
    "Headlines:\n{headlines}\n\n"
    "Respond strictly as a JSON array, one object per headline, in the same order, with schema: "
    "[{{\"sentiment\": \"Positive\", \"impact\": \"High\", \"confidence\": 88}}]"
)


def fetch_news(ticker: str, page_size: int = 8):
    api_key = settings.NEWS_API_KEY or os.environ.get("NEWS_API_KEY", "")
    if not api_key:
        return [{
            "title": f"{ticker} announces quarterly results",
            "source": {"name": "Mock Wire"},
            "url": "",
            "publishedAt": datetime.utcnow().isoformat(),
        }]
    resp = requests.get(
        "https://newsapi.org/v2/everything",
        params={"q": ticker, "sortBy": "publishedAt", "pageSize": page_size, "language": "en", "apiKey": api_key},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json().get("articles", [])


@router.get("/{ticker}")
async def news_analysis(ticker: str, db: Session = Depends(get_db)):
    try:
        ticker = ticker.upper()
        articles = fetch_news(ticker)
        if not articles:
            return {"ticker": ticker, "articles": []}

        headlines_text = "\n".join(f"{i+1}. {a.get('title')}" for i, a in enumerate(articles))
        llm = get_llm()
        raw = llm.invoke(SENTIMENT_PROMPT.format(ticker=ticker, headlines=headlines_text)).content
        raw = raw.replace("```json", "").replace("```", "").strip()
        try:
            sentiments = json.loads(raw)
        except Exception:
            sentiments = [{"sentiment": "Neutral", "impact": "Low", "confidence": 50} for _ in articles]

        results = []
        for article, sentiment in zip(articles, sentiments):
            published_at = None
            try:
                published_at = datetime.fromisoformat(article.get("publishedAt", "").replace("Z", "+00:00"))
            except Exception:
                pass

            record = NewsAnalysis(
                ticker=ticker,
                headline=article.get("title", "")[:500],
                source=(article.get("source") or {}).get("name"),
                url=article.get("url"),
                sentiment=sentiment.get("sentiment", "Neutral"),
                impact=sentiment.get("impact", "Low"),
                confidence=sentiment.get("confidence", 50),
                published_at=published_at,
            )
            db.add(record)
            results.append({
                "headline": record.headline,
                "source": record.source,
                "url": record.url,
                "sentiment": record.sentiment,
                "impact": record.impact,
                "confidence": record.confidence,
            })

        db.commit()
        return {"ticker": ticker, "articles": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
