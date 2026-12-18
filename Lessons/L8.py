"""
Lesson 5: Introduction to dependency injection.

Demonstrates how multiple endpoints can reuse
a common dependency function.
"""

from fastapi import FastAPI, Depends, Query
from typing import Annotated

app = FastAPI(title="Equity Research API")

def get_research_settings():
    """Provide shared research configuration."""

    return {
        "default_horizon_year": 5,
        "include__validation": True,
    }

@app.get("/settings")
def read_settings(
    settings: Annotated[dict, Depends(get_research_settings)]
):
    """Return the shared research settings."""
    return settings

@app.get("/research")
def get_research(
    settings: Annotated[dict, Depends(get_research_settings)]
):
    """Return research configuration for a request."""
    return {
        "message":"Research service ready",
        "settings":settings,
    }


"""
- settings is the value the endpoint receives.
- dict describes the expected Python type.
- Depends(get_research_settings) tells FastAPI to resolve the dependency.
- get_research_settings is the function that provides the value.

FastAPI calls the dependency and passes its result into the endpoint. You don't 
have to call get_research_settings() manually inside each endpoint.
"""

#Pass parameters into a dependency:
