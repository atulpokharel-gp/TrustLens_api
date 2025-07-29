# app/core/parsers/amazon.py
import logging
from bs4 import BeautifulSoup
from app.models.domain import ProductSummary, ReviewItem

logger = logging.getLogger(__name__)

def parse_amazon_with_bs4(html_content: str) -> Optional[ProductSummary]:
    """Custom parser for Amazon product pages."""
    logger.info("Starting custom Amazon parsing with BeautifulSoup...")
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        product_name = "Unknown Product"
        # --- Enhanced Product Name Extraction ---
        # 1. Try the standard product title ID first
        title_tag = soup.select_one("#productTitle")
        if title_tag and title_tag.get_text(strip=True):
            product_name = title_tag.get_text(strip=True)
            logger.debug(f"Product name found using #productTitle: {product_name[:100]}...")
        else:
            logger.debug("#productTitle not found or empty.")
        # 2. Fallback: Try other common selectors
        if product_name == "Unknown Product":
            title_selectors = [
                "h1[data-automation-id='product-title']",
                ".a-size-large.product-title-word-break",
                "h1[data-a-text-word-break='normal']",
                "h1" # Very generic fallback
            ]
            for selector in title_selectors:
                title_tag = soup.select_one(selector)
                if title_tag and title_tag.get_text(strip=True):
                    product_name = title_tag.get_text(strip=True)
                    logger.debug(f"Product name found using fallback selector '{selector}': {product_name[:100]}...")
                    break
        # 3. Last Resort Fallback: Check the HTML <title> tag
        if product_name == "Unknown Product":
             html_title_tag = soup.find("title")
             if html_title_tag and html_title_tag.string:
                 # Amazon titles often follow the pattern "Product Name: Buy ... at Amazon.com"
                 # Let's try to extract the part before the colon or specific Amazon text
                 full_title = html_title_tag.string.strip()
                 if ':' in full_title:
                     potential_name = full_title.split(':', 1)[0].strip()
                     if potential_name and not potential_name.lower().startswith("amazon") and "buy" not in potential_name.lower():
                         product_name = potential_name
                         logger.debug(f"Product name extracted from <title> tag: {product_name[:100]}...")
                 elif "amazon" not in full_title.lower() and full_title.lower() != "amazon.com":
                     # If no colon, just use the title if it doesn't look like a generic page title
                     product_name = full_title
                     logger.debug(f"Product name extracted from <title> tag (no colon): {product_name[:100]}...")
        # 4. Final Fallback: Meta tag (if present in the snippet)
        if product_name == "Unknown Product":
             meta_title = soup.find("meta", attrs={"name": "title"})
             if meta_title and meta_title.get("content"):
                  product_name = meta_title["content"].strip()
                  logger.debug(f"Product name found in meta tag: {product_name[:100]}...")
        # If still unknown after all attempts, log the snippet for debugging
        if product_name == "Unknown Product":
            logger.warning(f"Product name could not be extracted. Snippet of HTML provided: {html_content[:500]}...")
        price = "Price not found"
        price_tag = soup.select_one(".a-price .a-offscreen")
        if not price_tag:
             price_tag = soup.select_one(".a-price-whole")
        if price_tag:
            price = price_tag.get_text(strip=True)
        # --- Enhanced Rating Extraction ---
        rating = None
        # Look for the a-icon-alt that contains the rating text
        rating_tag = soup.select_one(".a-icon-alt")
        if rating_tag:
            rating_text = rating_tag.get_text()
            # Extract the numerical part (e.g., "4.5 out of 5 stars")
            rating_match = re.search(r"(\d+\.?\d*)\s*out\s*of\s*\d+", rating_text, re.IGNORECASE)
            if rating_match:
                try:
                    rating = float(rating_match.group(1))
                    logger.debug(f"Rating extracted: {rating}")
                except ValueError:
                    pass # Keep rating as None if conversion fails
        # --- Extract Product Details (Key Specs) ---
        product_details = {}
        # Try the main product details table first
        details_section = soup.select_one("#productDetails_detailBullets_sections1")
        if not details_section:
             # Fallback to the feature bullets section
             details_section = soup.select_one("#feature-bullets")
        if details_section:
            # Handle detailBullets table
            if details_section.get('id') == 'productDetails_detailBullets_sections1':
                rows = details_section.find_all('tr')
                for row in rows:
                     th = row.find('th')
                     td = row.find('td')
                     if th and td:
                         key = th.get_text(strip=True).rstrip(':')
                         value = td.get_text(strip=True)
                         product_details[key] = value
            # Handle feature-bullets list
            elif details_section.get('id') == 'feature-bullets':
                 lis = details_section.select('ul li')
                 for i, li in enumerate(lis):
                      text = li.get_text(strip=True)
                      if text:
                          # Use bullet point index or try to find key:value in text
                          if ':' in text:
                              parts = text.split(':', 1)
                              key = parts[0].strip()
                              value = parts[1].strip()
                          else:
                              key = f"Feature {i+1}"
                              value = text
                          product_details[key] = value
        # --- Extract Reviews ---
        reviews = []
        # Target the main review container for better accuracy
        review_container = soup.select_one("#cm_cr-review_list") # Main review list container
        if review_container:
             review_elements = review_container.select('[data-hook="review"]')[:5] # Limit to first 5
        else:
             # Fallback if container not found
             review_elements = soup.select('[data-hook="review"]')[:5]
        for i, review_elem in enumerate(review_elements):
            reviewer_name_elem = review_elem.select_one('.a-profile-name')
            reviewer_name = reviewer_name_elem.get_text(strip=True) if reviewer_name_elem else "Anonymous"
            review_text_elem = review_elem.select_one('[data-hook="review-body"] .review-text-content') # More specific
            if not review_text_elem:
                 review_text_elem = review_elem.select_one('[data-hook="review-body"]') # Fallback
            review_text = review_text_elem.get_text(strip=True)[:200] if review_text_elem else ""
            # Check for verified purchase badge within the review element
            is_verified = bool(review_elem.select_one('[data-hook="avp-badge"]'))
            reviews.append({
                "id": i + 1,
                "reviewer_name": reviewer_name,
                "review_text": review_text,
                "is_verified": is_verified,
                "rating": None # Placeholder if individual rating is needed
            })
        logger.info(f"Custom Amazon parsing completed. Product Name: '{product_name}', Reviews Found: {len(reviews)}")
        return ProductSummary(
            site_name="Amazon",
            product_name=product_name,
            price=price,
            product_rating=rating,
            product_details=json.dumps(product_details, indent=2) if product_details else None,
            reviews=[ReviewItem(**r) for r in reviews]
        )
    except Exception as e:
        logger.error(f"Error during custom Amazon parsing: {e}", exc_info=True) # Log full traceback
        return None