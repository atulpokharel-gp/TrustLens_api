# app/api/v1/endpoints/summaries.py
from fastapi import APIRouter, HTTPException
from typing import List
from app.models.domain import ProductSummary
from app.database import get_summaries_from_db # Implement this DB function
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@app.get("/summaries/", response_model=List[ProductSummary]) # Use List[] for multiple items
async def get_summaries(limit: int = 10, offset: int = 0):
    """
    Retrieve a list of product summaries from the database.
    Supports pagination using limit and offset query parameters.
    - **limit**: Maximum number of summaries to return (default 10, min 1, max 100).
    - **offset**: Number of summaries to skip before starting to return (default 0, min 0).
    """
    # --- Input Validation ---
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="Limit must be between 1 and 100.")
    if offset < 0:
        raise HTTPException(status_code=422, detail="Offset must be greater than or equal to 0.")
    conn = None
    summaries = []
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row  # Enable dict-like access to rows
        cursor = conn.cursor()
        # Query to fetch summaries with limit and offset
        # Order by created_at DESC to get the newest first (you can change this)
        cursor.execute("""
            SELECT id, site_name, product_name, summary_json, created_at
            FROM product_summaries
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (limit, offset))
        rows = cursor.fetchall()
        for row in rows:
            try:
                # Parse the stored JSON string back into a dictionary
                summary_data = json.loads(row['summary_json'])
                # Add the database ID and created_at (which might not be in the JSON)
                summary_data['id'] = row['id']
                summary_data['created_at'] = row['created_at']
                # Create a ProductSummary Pydantic model instance from the data
                summary_model = ProductSummary(**summary_data)
                summaries.append(summary_model)
            except (json.JSONDecodeError, ValidationError) as e:
                # Log error if a summary in the DB is invalid, but continue processing others
                logger.warning(f"Error loading summary ID {row['id']} from DB: {e}")
                # Optionally, you could append a placeholder or error object here
                # Or just skip it as done here.
            except Exception as e:
                logger.error(f"Unexpected error loading summary ID {row['id']} from DB: {e}")
                # Continue processing other summaries
        logger.info(f"Retrieved {len(summaries)} summaries (limit={limit}, offset={offset}).")
        return summaries
    except sqlite3.Error as e:
        logger.error(f"Database error retrieving summaries: {e}")
        raise HTTPException(status_code=500, detail="Internal server error accessing the database.")
    except Exception as e:
        logger.error(f"Unexpected error retrieving summaries: {e}")
        raise HTTPException(status_code=500, detail="Internal server error.")
    finally:
        if conn:
            conn.close()