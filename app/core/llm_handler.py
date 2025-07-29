# app/core/llm_handler.py
import asyncio
import re
import json
import logging
from typing import Optional, List, Tuple, Dict, Any
import google.generativeai as genai
import aiohttp
from app.models.domain import LLMRawResponse
from app.config import FALLBACK_GEMINI_API_KEYS, HF_API_URL, HF_TOKEN, HF_HEADERS
from app.core.utils import extract_json_from_response # Assuming you move this

logger = logging.getLogger(__name__)



# --- Context Manager for Temporary LLM Model ---
# --- UPDATED: Context manager now accepts a key directly ---
@contextmanager
def temporary_gemini_model(api_key: str):
    """
    Context manager to temporarily configure and yield a Gemini model using a specific key.
    """
    temp_model = None
    try:
        if api_key:
            logger.debug(f"Configuring temporary Gemini model with key (ending in ...{api_key[-4:] if api_key else 'None'})")
            genai.configure(api_key=api_key)
            temp_model = genai.GenerativeModel('gemini-1.5-flash') # Or 'gemini-pro'
        yield temp_model
    finally:
        logger.debug("Finished using temporary Gemini model configuration.")

# --- Core LLM Logic ---
# --- UPDATED: parse_with_llm_core to accept a key and handle rotation ---
async def call_gemini_with_key(prompt: str, api_key: str, model_name: str = 'gemini-1.5-flash') -> Optional[tuple[str, bool]]: # Returns (response_text, success_flag)
    """Call Gemini with a specific key and handle potential rate limits."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(None, lambda: model.generate_content(prompt))
        return response.text.strip(), True
    except Exception as e:
        error_message = str(e)
        logger.warning(f"Gemini API error with key (ending ...{api_key[-4:]}): {error_message}")
        # Check if it's a rate limit error (this check might need adjustment based on actual error messages)
        if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message or "quota" in error_message.lower():
             logger.info(f"Rate limit hit for key (ending ...{api_key[-4:]}).")
             return None, False # Indicate rate limit
        else:
             # Other error, might still be usable
             return None, True # Indicate other error, but key might be ok

async def call_huggingface_api(prompt: str, attempt: int = 1) -> Optional[str]:
    """
    Call Hugging Face API as fallback when Gemini fails.
    """
    if not HF_TOKEN:
        logger.error("HF_TOKEN not configured for Hugging Face API fallback.")
        return None
    payload = {
        "model": "microsoft/phi-4",
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant that extracts product information from text data. Always respond with valid JSON enclosed in ```json ... ```."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 4000,
        "temperature": 0.1,
        "top_p": 0.9
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                HF_API_URL,
                headers=HF_HEADERS,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    if 'choices' in result and len(result['choices']) > 0:
                        content = result['choices'][0]['message']['content']
                        logger.info(f"Successfully received response from Hugging Face API (attempt {attempt})")
                        return content
                    else:
                        logger.error(f"Invalid response format from Hugging Face API: {result}")
                        return None
                else:
                    error_text = await response.text()
                    logger.error(f"Hugging Face API error {response.status}: {error_text}")
                    return None
    except asyncio.TimeoutError:
        logger.error(f"Timeout calling Hugging Face API (attempt {attempt})")
        if attempt < 2:
            await asyncio.sleep(2)
            return await call_huggingface_api(prompt, attempt + 1)
        return None
    except Exception as e:
        logger.error(f"Error calling Hugging Face API (attempt {attempt}): {e}")
        if attempt < 2:
            await asyncio.sleep(2)
            return await call_huggingface_api(prompt, attempt + 1)
        return None

# --- UPDATED: parse_with_llm_core to cycle keys ---
async def parse_with_llm_core(content: str, attempt: int = 1, used_keys: List[str] = None) -> Optional[LLMRawResponse]:
    """
    Core logic for parsing content with LLM, cycling through fallback keys.
    Includes Hugging Face API as final fallback when all Gemini keys fail.
    """
    if used_keys is None:
        used_keys = []

    prompt = f"""
    You are given clean text data from a product review website.
    Your task is to extract comprehensive product information and reviews, then return the data in JSON format.
    **Instructions:**
    1. Identify the website (e.g., "Amazon", "AliExpress", "Temu", "Unknown").
    2. Extract Product Information:
        - `product_name`: Main product title/name
        - `categories`: Primary category (if available)
        - `subcategories`: Subcategories (if available)
        - `product_details`: Key-value pairs (e.g., {{"brand": "Sony", "color": "Black"}})
        - `product_rating`: Overall rating (1-5 scale, if available)
        - `price`: Current price with currency (if available)
    3. Analyze Reviews:
        - Extract common `pros` and `cons` from review content
        - Create review list with:
            - `reviewer_name`: Customer name or "Anonymous"
            - `review_text`: Review summary (max 200 chars)
            - `is_verified`: Verified purchase status if mentioned
            - `rating`: rate this review  in scale of 5 with comparasion of product details 
    4. Generate Insights:
        - `trust_score`: Reliability score based on reviews (1-5)
        - `worth_buying`: Recommendation ("Yes", "No", "Maybe")
    **Important:**
    - Focus on factual information. If data isn't clearly present, use null/empty values.
    - Respond ONLY with the JSON object enclosed in a code block like this:
    ```json
    {{
      "site_name": "Amazon",
      "product_name": "Product Title",
      "categories": "Electronics",
      "subcategories": "Electronics > Audio > Headphones",
      "product_details": {{
        "brand": "Sony",
        "model": "WH-1000XM4",
        "color": "Black"
      }},
      "pros_cons": {{
        "pros": ["Great sound quality", "Comfortable fit"],
        "cons": ["Expensive", "Heavy"]
      }},
      "trust_score": 4.3,
      "product_rating": 4.3,
      "price": "$299.99",
      "worth_buying": "Yes",
      "reviews": [
        {{
          "reviewer_name": "John Smith",
          "review_text": "Excellent headphones with amazing noise cancellation.",
          "is_verified": true,
          "rating":3,
        }}
      ]
    }}
    ```
    **Text Content:**
    {content}
    """

    # Try available fallback keys, skipping used ones
    available_keys = [k for k in FALLBACK_GEMINI_API_KEYS if k not in used_keys]
    logger.info(f"Attempting LLM parsing with {len(available_keys)} available keys (attempt {attempt}).")

    for api_key in available_keys:
        logger.debug(f"Trying Gemini key (ending ...{api_key[-4:]})")
        response_text, is_rate_limited = await call_gemini_with_key(prompt, api_key)
        if response_text:
            logger.debug(f"Gemini LLM Raw Response preview: {response_text[:300]}...")
            data = extract_json_from_response(response_text)
            if data is not None:
                llm_response = LLMRawResponse(**data)
                logger.info("Successfully parsed content with Gemini API")
                return llm_response
            else:
                logger.warning(f"No valid JSON object found in Gemini LLM response for key (ending ...{api_key[-4:]}).")
        elif is_rate_limited:
            logger.info(f"Key (ending ...{api_key[-4:]}) is rate-limited, adding to used_keys and trying next.")
            used_keys.append(api_key) # Mark this key as used/rate-limited for this attempt cycle
        else:
            logger.warning(f"Gemini API error (non-rate-limit) with key (ending ...{api_key[-4:]}). Trying next key.")

    # If all available keys failed due to rate limits or errors, try HF or retry
    if len(used_keys) == len(FALLBACK_GEMINI_API_KEYS):
        logger.warning("All fallback Gemini keys exhausted or rate-limited.")
        # Fallback to Hugging Face API
        logger.info("Attempting to use Hugging Face API as final fallback...")
        hf_response_text = await call_huggingface_api(prompt, attempt)
        if hf_response_text:
            try:
                data = extract_json_from_response(hf_response_text)
                if data is not None:
                    llm_response = LLMRawResponse(**data)
                    logger.info("Successfully parsed content with Hugging Face API fallback")
                    return llm_response
                else:
                    logger.error(f"No valid JSON object found in Hugging Face response.")
                    logger.error(f"Problematic HF response preview: {hf_response_text[:500] if hf_response_text else 'None'}...")
            except json.JSONDecodeError as e:
                logger.error(f"Hugging Face JSON decode error: {e}")
                logger.error(f"Problematic HF response preview: {hf_response_text[:500] if hf_response_text else 'None'}...")
            except Exception as e:
                logger.error(f"Error processing Hugging Face response: {e}")

    # Retry logic if attempts are left and we haven't exhausted keys completely (e.g., transient errors)
    if attempt < 3:
        wait_time = 2 ** attempt
        logger.info(f"All available keys failed or HF failed, retrying in {wait_time} seconds (attempt {attempt + 1}/3)...")
        await asyncio.sleep(wait_time)
        # Retry with the same `used_keys` list to avoid re-using rate-limited keys from this cycle
        return await parse_with_llm_core(content, attempt + 1, used_keys)
    else:
        logger.error("Failed to parse content after retries with all available Gemini keys and Hugging Face API.")
        return None