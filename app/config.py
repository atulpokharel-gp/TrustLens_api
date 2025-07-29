# app/config.py
import os
from typing import List

# --- Configuration ---
# --- MANUAL CONFIGURATION ---
# Multiple Fallback Gemini API Keys
FALLBACK_GEMINI_API_KEYS: List[str] = [
    os.getenv("GEMINI_API_KEY_1", 'AIzaSyAHuFwYAxBKg1ulEADN18TCctKvRM1MnaE'), # Key 1
    os.getenv("GEMINI_API_KEY_2", 'AIzaSyDHG8lDdq6WT4aJDR2MagBTKbgxnhYhCd8'), # Key 2
    os.getenv("GEMINI_API_KEY_3", 'AIzaSyBGWaEuPhgC4CWxDBJTJs8T21uWY9EYJhQ'), # Key 3
    os.getenv("GEMINI_API_KEY_4", 'AIzaSyDHG8lDdq6WT4aJDR2MagBTKbgxnhYhCd8')  # Key 4
]
# Hugging Face API Configuration (fallback when Gemini fails)
HF_API_URL = os.getenv("HF_API_URL", "https://router.huggingface.co/hf-inference/models/microsoft/phi-4/v1/chat/completions")
HF_TOKEN = os.getenv("HF_TOKEN", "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") # Replace with your actual HF token
HF_HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

DB_NAME = "app_database.db"
LOG_STORAGE_SIZE = 1000

# --- END CONFIGURATION ---