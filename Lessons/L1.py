"""
Lesson 1: First FastAPI application.

This application demonstrates how to create an API
endpoint and return a JSON response.
"""
from fastapi import FastAPI

# Create the FastAPI application instance.
app = FastAPI(
    title="My first app",
    description="A beginner fastapi learning project",
    version="1.0.0"
)

@app.get("/")
def home():
    """Return a welcome message."""
    return {"message":"Welcome to FastAPI"}

@app.get("/about")
def about():
    """Return basic info about application."""
    return {
        "application":"My first API",
        "purpose":"Learning backend development",
        "language":"python",
    }