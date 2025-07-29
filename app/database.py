# app/database.py
import sqlite3
import logging
from typing import Optional
import json
from app.models.domain import ProductSummary
from app.config import DB_NAME

logger = logging.getLogger(__name__)

def init_db():
    """Initializes the SQLite database and creates necessary tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Product summaries table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_summaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_name TEXT NOT NULL,
            product_name TEXT,
            summary_json TEXT NOT NULL,
            content_hash TEXT UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    logger.info("Database initialized.")

# --- Database Interaction Functions ---
# (Move functions like save_summary_to_db, get_summary_from_db_by_name,
# get_summary_from_db_by_hash here)
# Example of one function moved:
def save_summary_to_db(summary: ProductSummary, content_hash: Optional[str] = None) -> Optional[int]:
    conn = None
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        summary_dict = summary.model_dump(exclude={'id', 'created_at'}, mode='json')
        summary_json_str = json.dumps(summary_dict, indent=2)
        cursor.execute("""
            INSERT OR REPLACE INTO product_summaries (site_name, product_name, summary_json, content_hash)
            VALUES (?, ?, ?, ?)
        """, (summary.site_name, summary.product_name, summary_json_str, content_hash))
        conn.commit()
        summary_id = cursor.lastrowid
        logger.info(f"Saved/Updated summary for product '{summary.product_name}' (ID: {summary_id}) to DB with hash {content_hash}.")
        return summary_id
    except sqlite3.Error as e:
        logger.error(f"Database error saving summary: {e}")
        if conn:
            conn.rollback()
        return None
    except Exception as e:
        logger.error(f"Unexpected error saving summary to DB: {e}")
        return None
    finally:
        if conn:
            conn.close()

# ... Move other relevant DB functions here ...