# Validation with Path() and Query():
"""Validation means checking whether incoming data satisfies your API's rules before
 processing it.
 """

from fastapi import FastAPI, Query, Path
from typing import Annotated


app = FastAPI()

stocks = {
    1: {"ticker": "BEL", "sector": "Defence"},
    2: {"ticker": "HAL", "sector": "Defence"},
    3: {"ticker": "HDFCBANK", "sector": "Banking"},
}

@app.get("/stocks/{stock_id}")
def get_stock(
    stock_id: Annotated[int, Path(gt=0)],
    search: Annotated[str | None, Query(min_length=2, max_length=30)]
):
    """Demonstrate validated path and query parameters."""

    return {"stock_id": stock_id, 
            "search": search,
            }

"""
Here:
- Path(gt=0) requires a stock ID greater than zero.
- Query(min_length=2, max_length=30) validates the search text when supplied.
- Annotated attaches validation rules to the type while keeping the default value separate.
Try:
- /stocks/10 — valid.
- /stocks/0 — invalid stock ID.
- /stocks/10?search=B — search is too short.
- /stocks/10?search=BEL — valid.
"""
