# app/api/v1/endpoints/logs.py
from fastapi import APIRouter
from typing import List
from app.models.api import LogEntry
# Import log storage (you might need to refactor how logs are stored/accessed)
# e.g., from app.main import log_storage

router = APIRouter()

@app.get("/logs/", response_model=List[LogEntry])
async def get_logs(limit: int = 50): # Removed API key dependency for simplicity
    """Retrieve recent application logs."""
    # Return the most recent `limit` logs from the in-memory storage
    start_index = max(0, len(log_storage) - limit)
    recent_logs = log_storage[start_index:]
    return [LogEntry(**entry) for entry in recent_logs]