from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.analysis import StockAnalysis, NewsAnalysis
from app.services.market_data import get_fundamentals
from app.services.scoring import calculate_health_score

router = APIRouter()


def _latest_sentiment_label(db: Session, ticker: str):
    record = (
        db.query(NewsAnalysis)
        .filter(NewsAnalysis.ticker == ticker)
        .order_by(NewsAnalysis.created_at.desc())
        .first()
    )
    return record.sentiment if record else None


@router.get("/{ticker}")
async def get_stock_score(ticker: str, db: Session = Depends(get_db)):
    try:
        ticker = ticker.upper()
        fundamentals = get_fundamentals(ticker)
        sentiment_label = _latest_sentiment_label(db, ticker)
        result = calculate_health_score(fundamentals, sentiment_label)

        record = db.query(StockAnalysis).filter(StockAnalysis.ticker == ticker).first()
        if record:
            record.health_score = result["score"]
            record.grade = result["grade"]
            record.fundamental_analysis = fundamentals
        else:
            record = StockAnalysis(
                ticker=ticker,
                health_score=result["score"],
                grade=result["grade"],
                fundamental_analysis=fundamentals,
            )
            db.add(record)
        db.commit()

        return {
            "ticker": ticker,
            "fundamentals": fundamentals,
            "health_score": result["score"],
            "grade": result["grade"],
            "breakdown": result["breakdown"],
            "max_possible": result["max_possible"],
            "sentiment_used": sentiment_label,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
