"""A path parameter identifies a resource; a query parameter usually filters, sorts,
or controls the results."""
#Build your first filtering endpoint:

from fastapi import FastAPI, Path, Query, HTTPException

app = FastAPI(title="Stocks Research API")

stocks = [
    {"ticker": "BEL", "company": "Bharat Electronics",
     "sector": "Defence"},
    {"ticker": "HAL", "company": "Hindustan Aeronautics",
     "sector": "Defence"},
    {"ticker": "HDFCBANK", "company": "HDFC Bank",
     "sector": "Banking"},
    {"ticker": "ICICIBANK", "company": "ICICI Bank",
     "sector": "Banking"},
    {"ticker": "MAXHEALTH", "company": "Max Healthcare",
     "sector": "Healthcare"},
]

"""
- single query param:
- Required: the client must provide a ticker.

@app.get("/stocks")
def get_stock(sector:str| None = None):
    ""Return all stocks or filter by sector.""

    if sector is None:
        return stocks

    return [
        stock
        for stock in stocks
        if stock["sector"].lower() == sector.lower()
    ]
"""
#Muktiple query param:
@app.get("/stocks")
def get_stock(
    sector: str | None = None,
    limit: int = Query(default=10, ge=1, le=100)
):
    
    """Filter stocks and limit the number of results."""
    results = stocks

    if sector is not None:
        results= [
            stock for stock in stocks
            if stock['sector'].lower()== sector.lower()
        ]
    return results[:limit]

"""
- Required: the client must provide a ticker.
def get_stock(ticker: str):
    ...

- Optional: defaults to None if omitted.
def get_stocks(sector: str | None = None):
    ...

- default=10: use 10 if the client doesn't provide a limit.
- ge=1: the limit must be greater than or equal to 1.
- le=100: the limit must be less than or equal to 100.
- If someone requests /stocks?limit=500, FastAPI returns a 422 validation error automatically.
- This is important in production because uncontrolled requests could otherwise 
  cause expensive database queries or excessive responses.
"""

#Combine path and query parameters:
"""
This is a common pattern in production APIs.
Suppose you want to retrieve one stock by its ID and optionally include its sector details.
"""

stocks = {
    1: {"ticker": "BEL", "sector": "Defence"},
    2: {"ticker": "HAL", "sector": "Defence"},
    3: {"ticker": "HDFCBANK", "sector": "Banking"},
}


@app.get("/stocks/{stock_id}")
def get_stock(
    stock_id:int,
    include_sector: bool = Query(default=True),
):
    """Retrieve one stock by ID"""
    stock = stocks.get(stock_id)

    if stock is None:
        raise HTTPException(
            status_code=404,
            detail="stock not found"
        )

    result = {"id":stock_id, "ticker":stock["ticker"]}

    if include_sector:
        result["sector"] = stock["sector"]
        
    return result


