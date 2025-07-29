# app/core/parsers/temu.py
import logging
from bs4 import BeautifulSoup
from app.models.domain import ProductSummary, ReviewItem

logger = logging.getLogger(__name__)

def parse_temu_with_bs4(html_content: str) -> Optional[ProductSummary]:
    """Custom parser for Temu product pages."""
    logger.info("Starting custom Temu parsing with BeautifulSoup...")
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        product_name = "Unknown Product"
        title_tag = soup.select_one('._3z-8r')
        if not title_tag:
             title_tag = soup.select_one('h1')
        if title_tag:
            product_name = title_tag.get_text(strip=True)
        price = "Price not found"
        price_tag = soup.select_one('._3z-8t')
        if price_tag:
            price = price_tag.get_text(strip=True)
        rating = None
        rating_tag = soup.select_one('._3z-8u')
        if rating_tag:
            try:
                rating_text = rating_tag.get_text(strip=True).split()[0]
                rating = float(rating_text)
            except (ValueError, IndexError):
                pass
        product_details = {}
        detail_rows = soup.select('._3z-8v tr')
        for row in detail_rows:
            th = row.select_one('th')
            td = row.select_one('td')
            if th and td:
                key = th.get_text(strip=True).rstrip(':')
                value = td.get_text(strip=True)
                product_details[key] = value
        reviews = []
        review_elements = soup.select('._3z-8w')[:5]
        for i, review_elem in enumerate(review_elements):
            reviewer_name_elem = review_elem.select_one('.user-name')
            reviewer_name = reviewer_name_elem.get_text(strip=True) if reviewer_name_elem else "Anonymous"
            review_text_elem = review_elem.select_one('.review-content')
            review_text = review_text_elem.get_text(strip=True)[:200] if review_text_elem else ""
            is_verified = False
            reviews.append({
                "id": i + 1,
                "reviewer_name": reviewer_name,
                "review_text": review_text,
                "is_verified": is_verified,
                "rating": None
            })
        logger.info("Custom Temu parsing completed successfully.")
        return ProductSummary(
            site_name="Temu",
            product_name=product_name,
            price=price,
            product_rating=rating,
            product_details=json.dumps(product_details, indent=2) if product_details else None,
            reviews=[ReviewItem(**r) for r in reviews]
        )
    except Exception as e:
        logger.error(f"Error during custom Temu parsing: {e}")
        return None