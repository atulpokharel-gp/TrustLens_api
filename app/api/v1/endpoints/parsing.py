# app/api/v1/endpoints/parsing.py
import hashlib
from fastapi import APIRouter, File, UploadFile, HTTPException, status
import logging
from app.models.domain import ProductSummary
from app.core import processor, html_cleaner # Import core logic
from app.database import get_summary_from_db_by_hash, save_summary_to_db # Import DB functions

router = APIRouter()
logger = logging.getLogger(__name__)

@app.post("/parse-and-summarize/", response_model=ProductSummary)
async def parse_and_summarize_file(file: UploadFile = File(...)):
    """
    Endpoint to upload a review HTML/text file.
    Processes the file synchronously and returns the result.
    Includes caching based on content hash.
    """
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    try:
        content = await file.read()
        try:
            text_data = content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                text_data = content.decode('latin-1')
                logger.warning(f"File {file.filename} decoded using latin-1.")
            except UnicodeDecodeError:
                raise HTTPException(status_code=400, detail="File encoding not supported. Please upload a UTF-8 encoded text file.")
    except Exception as e:
        logger.error(f"Error reading file {file.filename}: {e}")
        raise HTTPException(status_code=500, detail="Internal error reading file.")
    logger.info(f"File {file.filename} read successfully. Raw size: {len(text_data)} characters.")

    # --- NEW: Generate Content Hash ---
    import hashlib
    content_hash = hashlib.sha256(text_data.encode('utf-8')).hexdigest()
    logger.debug(f"Generated content hash: {content_hash}")
    # --- END NEW ---

    # --- NEW: Check Cache First (Duplicate check before processing) ---
    cached_summary = get_summary_from_db_by_hash(content_hash)
    if cached_summary:
        logger.info(f"Cached result found for hash {content_hash}. Returning cached result.")
        return cached_summary
    # --- END NEW ---

    # --- 4. NEW: Clean HTML Content ---
    cleaned_text = preprocess_content(text_data)
    logger.info(f"Content preprocessing complete. Final size: {len(cleaned_text)} characters.")

    # Process the data
    try:
        # Pass raw HTML, cleaned text, and the content hash
        final_summary = await process_product_data(text_data, cleaned_text, content_hash)
        logger.info(f"Processing complete for file {file.filename}.")
        return final_summary
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during processing: {e}")
        failure_summary = create_llm_failure_summary()
        # Save failure summary with hash for consistency
        db_id = save_summary_to_db(failure_summary, content_hash)
        if db_id:
            failure_summary.id = db_id
        return failure_summary
