from fastapi import APIRouter
from app.api.endpoints import stock, reports, portfolio, learn, chat, compare, score, news, watchlist, auth

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(stock.router, prefix="/stock", tags=["stock"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
api_router.include_router(learn.router, prefix="/learn", tags=["learn"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(compare.router, prefix="/compare-stocks", tags=["compare"])
api_router.include_router(score.router, prefix="/stock-score", tags=["score"])
api_router.include_router(news.router, prefix="/news-analysis", tags=["news"])
api_router.include_router(watchlist.router, prefix="/watchlist", tags=["watchlist"])
