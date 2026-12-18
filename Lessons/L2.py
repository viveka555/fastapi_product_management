
"""
Lesson 2: HTTP methods and CRUD operations with FastAPI.

This example stores stock-analysis requests in memory.
Data will be lost when the application restarts.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel


app = FastAPI(title="Stock Research API")


# Temporary in-memory storage.
# In a production application, use a database.
stocks:dict[int,dict] = {}

class StockCreate(BaseModel):
    """Fields required to create a stock record."""
    company:str
    ticker:str
    sector:str

class StockUpdate(BaseModel):
    """Fields that may be updated individually."""
    company:str | None=None
    tucker:str | None=None
    sector:str | None=None

@app.get("/")
def home():
    """Return the API welcome message."""
    return {"message":"Stock Research API is running"}

@app.get("/stocks")
def grt_all_stocks():
    """Retrieve all stocks records."""
    return [
        {"id":stock_id, **stock}
        for stock_id, stock in stocks.items()
    ]

@app.get("/stocks/{stocks_id}")
def get_stock(stock_id:int):
    """Retrieve a single stock by its ID."""
    if stock_id not in stocks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock not found",
        )
    return {"id":stock_id, **stocks[stock_id]}

@app.post("/stocks", status_code=status.HTTP_201_CREATED)
def create_stock(stock: StockCreate):
    """Create a new stock record."""
    stock_id = max(stocks.keys(), default=0) + 1
    #This line of code converts a Pydantic model instance into a standard Python 
    # dictionary and saves it into your in-memory stocks dictionary under 
    # a specific stock_id
    stocks[stock_id]= stock.model_dump()

    return {id:"stock_id", **stocks[stock_id]}

@app.put("/stocks/{stock_id}")
def replace_stock(stock_id:int, stock: StockCreate):
    """Replace all editable fields of an existing record."""
    if stock_id not in stocks:
        raise HTTPException(
            status_code=404,
            detail="Stock not found",
        )
    stocks[stock_id] = stock.model_dump()
    return {"id":stock_id, **stocks[stock_id]}

@app.patch("/stocks/{stock_id}")
def update_stock(stock_id:int, stock: StockUpdate):
    """Update only the fields supplied by the client."""
    if stock_id not in stocks:
        raise HTTPException(
            status_code=404,
            detail="Stock not found",
        )

    changes = stock.model_dump(exclude_unset=True)
    stocks[stock_id].update(changes)

    return {"id":stock_id, **stocks[stock_id]}

@app.delete("/stocks/{stock_id}")
def delete_stock(stock_id:int):
    """Delete an existing stock record."""
    if stock_id not in stocks:
        raise HTTPException(
            status_code=404,
            detail="Stock not found"
        )
    del stocks[stock_id]
    return {"message":f"stock {stock_id} deleted"}