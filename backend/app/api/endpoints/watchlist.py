from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.analysis import Watchlist
from app.models.user_portfolio import User
from app.core.security import get_current_user_optional

router = APIRouter()


class WatchlistAddRequest(BaseModel):
    ticker: str


@router.get("/")
async def list_watchlist(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    query = db.query(Watchlist)
    if current_user is not None:
        query = query.filter(Watchlist.user_id == current_user.id)
    else:
        query = query.filter(Watchlist.user_id.is_(None))
    items = query.order_by(Watchlist.created_at.desc()).all()
    return [{"id": i.id, "ticker": i.ticker, "created_at": i.created_at} for i in items]


@router.post("/")
async def add_to_watchlist(
    request: WatchlistAddRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    ticker = request.ticker.upper()
    user_id = current_user.id if current_user else None
    existing = db.query(Watchlist).filter(
        Watchlist.ticker == ticker, Watchlist.user_id == user_id
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"{ticker} is already in the watchlist.")

    item = Watchlist(ticker=ticker, user_id=user_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "ticker": item.ticker, "created_at": item.created_at}


@router.delete("/{item_id}")
async def remove_from_watchlist(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    query = db.query(Watchlist).filter(Watchlist.id == item_id)
    if current_user is not None:
        query = query.filter(Watchlist.user_id == current_user.id)
    item = query.first()
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found.")
    db.delete(item)
    db.commit()
    return {"message": "Removed from watchlist."}
