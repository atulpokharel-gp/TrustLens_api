# app/api/v1/routes.py
from fastapi import APIRouter
from app.api.v1.endpoints import parsing, summaries, health, logs # Import endpoint modules

api_router = APIRouter()

# Include routers from endpoint modules
api_router.include_router(parsing.router, prefix="", tags=["parsing"]) # Adjust prefix/tags as needed
api_router.include_router(summaries.router, prefix="", tags=["summaries"])
api_router.include_router(health.router, prefix="", tags=["health"])
api_router.include_router(logs.router, prefix="", tags=["logs"])

# Add other endpoint routers here as they are created