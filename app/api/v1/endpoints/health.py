# app/api/v1/endpoints/health.py
import os
from fastapi import APIRouter
from app.models.api import HealthMetrics
from app.config import DB_NAME
from app.database import get_cache_size_estimate # Implement this

router = APIRouter()

@app.get("/health", response_model=HealthMetrics)
async def health_check():
    fallback_keys_configured = len([k for k in FALLBACK_GEMINI_API_KEYS if k and k != 'YOUR_ACTUAL_GEMINI_API_KEY'])
    hf_token_configured = bool(HF_TOKEN) and HF_TOKEN != 'YOUR_HF_TOKEN'
    db_status = "connected" if os.path.exists(DB_NAME) else "disconnected"

    # --- NEW: Estimate Cache Size (simplified) ---
    cache_size = get_cache_size_estimate()
    # --- END NEW ---

    return HealthMetrics(
        status="ok",
        fallback_gemini_keys_configured=fallback_keys_configured,
        huggingface_token_configured=hf_token_configured,
        db=db_status,
        html_cleaning="enabled",
        # Removed redis and queue_length
        # redis=redis_status,
        # queue_length=queue_len,
        cache_size_estimate=cache_size
    )
