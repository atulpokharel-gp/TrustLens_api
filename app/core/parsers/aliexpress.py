# app/core/parsers/aliexpress.py
import logging
from bs4 import BeautifulSoup
from app.models.domain import ProductSummary, ReviewItem

logger = logging.getLogger(__name__)

def parse_aliexpress_with_bs4(html_content: str) -> Optional[ProductSummary]:
    """Custom parser for AliExpress product pages."""
    logger.info("Starting custom AliExpress parsing with BeautifulSoup...")
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        product_name = "Unknown Product"
        title_tag = soup.select_one('.product-title')
        if not title_tag:
             title_tag = soup.select_one('h1')
        if title_tag:
            product_name = title_tag.get_text(strip=True)
        price = "Price not found"
        price_tag = soup.select_one('.product-price-current')
        if not price_tag:
             price_tag = soup.select_one('.price')
        if price_tag:
            price = price_tag.get_text(strip=True)
        rating = None
        rating_tag = soup.select_one('.overview-rating-average, .star-view')
        if rating_tag:
            try:
                rating_text = rating_tag.get_text(strip=True).split()[0]
                rating = float(rating_text)
            except (ValueError, IndexError):
                pass
        product_details = {}
        props_section = soup.select_one('.product-properties')
        if props_section:
            items = props_section.find_all('li')
            for item in items:
                spans = item.find_all('span')
                if len(spans) >= 2:
                    key = spans[0].get_text(strip=True).rstrip(':')
                    value = spans[1].get_text(strip=True)
                    product_details[key] = value
        reviews = []
        review_elements = soup.select('.feedback-item')[:5]
        for i, review_elem in enumerate(review_elements):
            reviewer_name_elem = review_elem.select_one('.user-name, .buyer-name')
            reviewer_name = reviewer_name_elem.get_text(strip=True) if reviewer_name_elem else "Anonymous"
            review_text_elem = review_elem.select_one('.buyer-feedback, .content')
            review_text = review_text_elem.get_text(strip=True)[:200] if review_text_elem else ""
            is_verified_elem = review_elem.select_one('.vf-icon, .verified')
            is_verified = bool(is_verified_elem)
            reviews.append({
                "id": i + 1,
                "reviewer_name": reviewer_name,
                "review_text": review_text,
                "is_verified": is_verified,
                "rating": None
            })
        logger.info("Custom AliExpress parsing completed successfully.")
        return ProductSummary(
            site_name="AliExpress",
            product_name=product_name,
            price=price,
            product_rating=rating,
            product_details=json.dumps(product_details, indent=2) if product_details else None,
            reviews=[ReviewItem(**r) for r in reviews]
        )
    except Exception as e:
        logger.error(f"Error during custom AliExpress parsing: {e}")
        return None