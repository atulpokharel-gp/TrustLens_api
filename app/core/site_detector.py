# app/core/site_detector.py
import logging

logger = logging.getLogger(__name__)

def detect_site(html_content: str, cleaned_text: str) -> str:
    """Detects the site based on HTML content or cleaned text."""
    # Check HTML for strong indicators first
    if 'a-page' in html_content or 'celwidget' in html_content or 's-url' in html_content:
        return "Amazon"
    if 'aliexpress' in html_content or 'ae-' in html_content:
        return "AliExpress"
    if 'temu.com' in html_content or 'temu-' in html_content:
        return "Temu"
    # Fallback to checking cleaned text if HTML wasn't decisive
    if 'Amazon' in cleaned_text or 'ASIN:' in cleaned_text:
        return "Amazon"
    if 'AliExpress' in cleaned_text or 'aliexpress' in cleaned_text.lower():
        return "AliExpress"
    if 'Temu' in cleaned_text:
         return "Temu"
    return "Unknown"