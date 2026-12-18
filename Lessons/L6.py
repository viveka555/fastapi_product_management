"""
Demonstration of nested request model
"""
from typing import Annotated, Literal

from fastapi import FastAPI, Query, Path

from pydantic import BaseModel, Field

app = FastAPI(title="Advance Reasearch API")

class ValuationOption(BaseModel):
    """Configure the valuation analysis."""
    include_dcf : bool = True
    include_per_comparison: bool = True
    forcast_years: Annotated[int, Field(ge=1, le=10)] = 5

class ResearchRequest(BaseModel):
    """Represent a complete research request."""
    ticker: Annotated[str, Field(min_length=2, max_length=20)]
    analysis_type: Literal["fundamental", "comprehensive"]
    Valuation: ValuationOption


@app.post("/research")
def create_research(request: ResearchRequest):
    """Accept a nested research request."""

    return {
        "ticker":request.ticker,
        "analysis_type":request.analysis_type,
        "valuation":request.Valuation.model_dump()
    }

