"""
Pass parameters into a dependency
Dependencies can also accept their own parameters, including 
query parameters. FastAPI resolves those parameters too.
"""

from typing import Annotated 
from fastapi import FastAPI, Depends,Query

app = FastAPI()

def get_pagination(
        limit: Annotated[int, Query(ge=1, le=100)] = 10,
        offset: Annotated[int, Query(ge=0)] = 0,
):
    """Validate and package pagination parameters."""
    return {"limit":limit, "offset":offset}

@app.get("/stocks")
def list_stocks(
    pagination : Annotated[dict, Depends(get_pagination)],
):
    """Return the requested pagination configuration."""
    return pagination

"""
- Notice that the endpoint itself doesn't declare or validate limit and offset. 
  The dependency handles that reusable responsibility.
- In a real application, the endpoint would use those values to query a database or 
  slice a result set.
"""