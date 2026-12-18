"""
Lesson 4: Request bodies and Pydantic models.

Demonstrates how FastAPI validates JSON input
before passing it to an endpoint function.
"""

from fastapi import FastAPI, Path, Query
from pydantic import BaseModel, Field
from typing import Annotated, Literal


app = FastAPI(title="Stock analysis API")

class StockRequest(BaseModel):
    """Define the data required for a stock request."""

    ticker: Annotated[str, Field(min_length=1, max_length=20)]

    analysis_type: Literal[
        "fundamental",
        "technical",
        "comprehensive"
    ]

    include_valuation: bool = True

    investment_horizon_months: Annotated[int, Field(ge=1, le=120)] = 36


@app.post("/analyse")
def analysis_stock(request: StockRequest):
    """Accept a validated stock-analysis request."""
    
    return {
        "ticker": request.ticker.strip().upper(),
        "analysis_type":request.analysis_type,
        "include_valuation":request.include_valuation,
        "investment_horizon_months": (request.investment_horizon_months)
    }