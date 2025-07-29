# app/core/html_cleaner.py
import re
import html
import logging
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

def clean_html_content(html_content: str) -> str:
    """
    Clean HTML content by removing tags and extracting only meaningful text.
    """
    if not html_content:
        return ""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        for script in soup(["script", "style", "meta", "link", "noscript"]):
            script.decompose()
        text = soup.get_text()
        text = html.unescape(text)
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        return text
    except Exception as e:
        logger.warning(f"Error cleaning HTML content: {e}. Falling back to regex cleaning.")
        return clean_html_with_regex(html_content)

def clean_html_with_regex(html_content: str) -> str:
    """
    Fallback method to clean HTML using regex patterns.
    """
    if not html_content:
        return ""
    html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
    html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
    html_content = re.sub(r'<meta[^>]*>', '', html_content, flags=re.IGNORECASE)
    html_content = re.sub(r'<link[^>]*>', '', html_content, flags=re.IGNORECASE)
    html_content = re.sub(r'<[^>]+>', ' ', html_content)
    html_content = html.unescape(html_content)
    html_content = re.sub(r'\s+', ' ', html_content)
    html_content = html_content.strip()
    return html_content

def is_html_content(text: str) -> bool:
    """
    Detect if the content contains HTML tags.
    """
    html_pattern = re.compile(r'<[^>]+>')
    return bool(html_pattern.search(text))

def preprocess_content(content: str) -> str:
    """
    Main preprocessing function that decides whether to clean HTML or return as-is.
    """
    if not content:
        return ""
    if is_html_content(content):
        logger.info("HTML content detected. Cleaning HTML tags...")
        cleaned_content = clean_html_content(content)
        logger.info(f"HTML cleaning complete. Original size: {len(content)}, Cleaned size: {len(cleaned_content)}")
        return cleaned_content
    else:
        logger.info("Plain text content detected. No HTML cleaning needed.")
        return content.strip()