from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Any
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.agents.crew import run_stock_research_crew
from app.services.market_data import get_fundamentals
from app.services.scoring import calculate_health_score
from app.models.analysis import StockAnalysis

router = APIRouter()

class StockAnalysisRequest(BaseModel):
    ticker: str

class StockAnalysisResponse(BaseModel):
    ticker: str
    report: Any
    health_score: int
    grade: str

@router.post("/analyze-stock", response_model=StockAnalysisResponse)
async def analyze_stock(request: StockAnalysisRequest, db: Session = Depends(get_db)):
    try:
        ticker = request.ticker.upper()

        # Run CrewAI multi-agent pipeline (Financial, News, Risk, Technical, Advisor)
        result = run_stock_research_crew(ticker)
        report_text = str(result)

        # Deterministic health score from live fundamentals
        fundamentals = get_fundamentals(ticker)
        scoring = calculate_health_score(fundamentals)

        record = db.query(StockAnalysis).filter(StockAnalysis.ticker == ticker).first()
        if record:
            record.health_score = scoring["score"]
            record.grade = scoring["grade"]
            record.fundamental_analysis = fundamentals
            record.crew_report = report_text
        else:
            record = StockAnalysis(
                ticker=ticker,
                health_score=scoring["score"],
                grade=scoring["grade"],
                fundamental_analysis=fundamentals,
                crew_report=report_text,
            )
            db.add(record)
        db.commit()

        return StockAnalysisResponse(
            ticker=ticker,
            report=report_text,
            health_score=scoring["score"],
            grade=scoring["grade"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
