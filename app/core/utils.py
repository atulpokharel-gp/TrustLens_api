# app/core/utils.py
import re
import json
import logging

logger = logging.getLogger(__name__)

def extract_json_from_response(response_text: str) -> Optional[Dict]:
    """Extracts JSON from a response string, handling ```json ... ``` wrapper."""
    if not response_text:
        return None
    # First, try to find content within ```json ... ```
    json_match = re.search(r"```(?:json)?\s*({.*?})\s*```", response_text, re.DOTALL)
    if json_match:
        json_str = json_match.group(1)
        logger.debug(f"Found JSON within code block: {json_str[:100]}...")
    else:
        # If not found, try to find the first top-level object
        first_brace = response_text.find('{')
        last_brace = response_text.rfind('}')
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            json_str = response_text[first_brace:last_brace+1]
            logger.debug(f"Found JSON by brace matching: {json_str[:100]}...")
        else:
            # Fallback regex search (less reliable)
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                logger.debug(f"Found JSON by regex search: {json_str[:100]}...")
            else:
                json_str = None
    if json_str:
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode extracted JSON string: {e}")
            logger.debug(f"Problematic JSON string: {json_str}")
    return None
