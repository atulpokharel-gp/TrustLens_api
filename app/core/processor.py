# app/core/processor.py
import hashlib
import logging
from typing import Optional
from app.models.domain import ProductSummary, LLMRawResponse # Import relevant models
from app.core import html_cleaner, site_detector
from app.core.parsers import amazon, aliexpress, temu
from app.core import llm_handler
from app.database import save_summary_to_db, get_summary_from_db_by_hash, get_summary_from_db_by_name # Import DB functions
# Import necessary functions from llm_handler if not calling directly

logger = logging.getLogger(__name__)

# Move functions like create_llm_failure_summary, finalize_summary, process_product_data here
# Ensure they use imports from the new structure

async def process_product_data(html_content: str, cleaned_text: str, content_hash: str) -> ProductSummary:
    """Main logic to process product data, including caching."""
    # --- NEW: Check Cache First ---
    logger.info(f"Checking cache/database for content hash: {content_hash}")
    cached_summary = get_summary_from_db_by_hash(content_hash)
    if cached_summary:
        logger.info("Found cached/DB summary for content hash. Returning cached result.")
        return cached_summary

    site = site_detector.detect_site(html_content, cleaned_text)
    logger.info(f"Detected site: {site}")
    # ... rest of the logic from main.py, using imports ...
    # Use parsers: amazon.parse_amazon_with_bs4 etc.
    # Use LLM: llm_handler.parse_with_llm_core etc.
    # Use DB: save_summary_to_db etc.
    # Use utils: finalize_summary etc.
    # ...
    return final_summary # Return the processed summary