"""Deterministic 0-100 Stock Health Score.

Combines six weighted factors so the score is reproducible and explainable,
rather than relying purely on free-text LLM output (which the audit flagged
as the gap in Module 6).
"""

WEIGHTS = {
    "revenue_growth": 20,
    "profitability": 20,
    "debt": 15,
    "valuation": 15,
    "roe": 15,
    "sentiment": 15,
}


def _score_revenue_growth(value):
    if value is None:
        return 10
    pct = value * 100
    if pct >= 20:
        return 20
    if pct >= 10:
        return 16
    if pct >= 5:
        return 12
    if pct >= 0:
        return 8
    return 2


def _score_profitability(value):
    if value is None:
        return 10
    pct = value * 100
    if pct >= 20:
        return 20
    if pct >= 10:
        return 15
    if pct >= 5:
        return 10
    if pct >= 0:
        return 5
    return 0


def _score_debt(debt_to_equity):
    if debt_to_equity is None:
        return 8
    if debt_to_equity <= 30:
        return 15
    if debt_to_equity <= 60:
        return 12
    if debt_to_equity <= 100:
        return 8
    if debt_to_equity <= 150:
        return 4
    return 0


def _score_valuation(pe_ratio):
    if pe_ratio is None or pe_ratio <= 0:
        return 8
    if pe_ratio <= 15:
        return 15
    if pe_ratio <= 25:
        return 12
    if pe_ratio <= 40:
        return 8
    return 4


def _score_roe(roe):
    if roe is None:
        return 8
    pct = roe * 100
    if pct >= 20:
        return 15
    if pct >= 12:
        return 12
    if pct >= 5:
        return 8
    return 3


def _score_sentiment(sentiment_label: str | None):
    mapping = {"Positive": 15, "Neutral": 8, "Negative": 2}
    return mapping.get(sentiment_label, 8)


def _grade(score: int) -> str:
    if score >= 90:
        return "A+"
    if score >= 80:
        return "A"
    if score >= 70:
        return "B+"
    if score >= 60:
        return "B"
    if score >= 45:
        return "C"
    return "D"


def calculate_health_score(fundamentals: dict, sentiment_label: str | None = None) -> dict:
    breakdown = {
        "revenue_growth": _score_revenue_growth(fundamentals.get("revenue_growth")),
        "profitability": _score_profitability(fundamentals.get("profit_margin")),
        "debt": _score_debt(fundamentals.get("debt_to_equity")),
        "valuation": _score_valuation(fundamentals.get("pe_ratio")),
        "roe": _score_roe(fundamentals.get("roe")),
        "sentiment": _score_sentiment(sentiment_label),
    }
    total = sum(breakdown.values())
    return {
        "score": total,
        "grade": _grade(total),
        "breakdown": breakdown,
        "max_possible": sum(WEIGHTS.values()),
    }
