# app/models/api.py
from typing import List, Optional
from pydantic import BaseModel
from app.models.domain import ProductSummary # Import domain model if needed in API response

# API-specific models
class LogEntry(BaseModel):
    timestamp: str
    level: str
    message: str
    module: str
    function: str
    line: int

class HealthMetrics(BaseModel):
    status: str
    fallback_gemini_keys_configured: int
    huggingface_token_configured: bool
    db: str
    html_cleaning: str
    cache_size_estimate: int

# If you had a ProcessingStatus for async processing, it would go here.
# class ProcessingStatus(BaseModel):
#     task_id: str
#     status: str
#     result: Optional[ProductSummary] = None
#     error_message: Optional[str] = None