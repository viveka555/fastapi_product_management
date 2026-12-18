"""
Demonstration of a reusable API-key header dependency.

The example uses a fixed demonstration key only.
Use secure configuration and proper authentication
for real applications.
"""
from typing import Annotated

from fastapi import FastAPI, Depends, Header, HTTPException

app = FastAPI()

DEMO_API_KEY= "learning-key"

def verify_api_key(
    x_api_key: Annotated[str | None, Header()] = None,
):
    """Reject requests without the demonstration API key."""

    if x_api_key != DEMO_API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid or Missing API key"
        )

    return {"authenticated": True}

@app.get("/private/research")
def private_research(
    user: Annotated[dict, Depends(verify_api_key)]
):
    """Return a protected demonstration resource."""
    return {
        "message":"Research endpoint accessed",
        "user":user,
    }