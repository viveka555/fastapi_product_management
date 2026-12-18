""" Response models: Control what your API returns"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class StockResponse(BaseModel):
    ticker:str
    company:str
    sector:str

@app.get("/stock", response_model=StockResponse)
def get_stock():
    """Return a response with a defined public schema."""

    return {
        "ticker":"BEL",
        "company":"Bhaarat Electronics",
        "sector":"Defence",
        "internal_note":"This field is not part of the response model"
    }


"""
The client receives only the fields declared in StockResponse. 
The internal_note field is excluded from the response.
"""
