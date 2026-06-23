import yfinance as yf


def get_fundamentals(ticker: str) -> dict:
    """Fetch core fundamentals for a ticker via yfinance. Falls back to a
    neutral placeholder dict if the network/ticker lookup fails (e.g. offline
    dev environment) so downstream scoring never crashes.
    """
    try:
        info = yf.Ticker(ticker).info
        return {
            "ticker": ticker,
            "name": info.get("longName") or info.get("shortName") or ticker,
            "sector": info.get("sector"),
            "market_cap": info.get("marketCap"),
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "revenue_growth": info.get("revenueGrowth"),
            "profit_margin": info.get("profitMargins"),
            "roe": info.get("returnOnEquity"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
            "dividend_yield": info.get("dividendYield"),
        }
    except Exception:
        return {
            "ticker": ticker,
            "name": ticker,
            "sector": None,
            "market_cap": None,
            "pe_ratio": None,
            "forward_pe": None,
            "revenue_growth": None,
            "profit_margin": None,
            "roe": None,
            "debt_to_equity": None,
            "current_price": None,
            "fifty_two_week_high": None,
            "fifty_two_week_low": None,
            "dividend_yield": None,
            "data_unavailable": True,
        }
