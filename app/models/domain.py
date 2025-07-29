# app/models/domain.py
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, timezone

class ProsCons(BaseModel):
    pros: List[str]
    cons: List[str]

class ReviewItem(BaseModel):
    id: int
    reviewer_name: str
    review_text: str
    is_verified: bool
    rating: Optional[float] = None

class ProductSummary(BaseModel):
    id: int = 0
    site_name: str
    product_name: Optional[str] = None
    categories: Optional[str] = None
    subcategories: Optional[str] = None
    product_details: Optional[str] = Field(None, description="JSON string of product details")
    pros_cons: Optional[ProsCons] = None
    trust_score: Optional[float] = None
    product_rating: Optional[float] = None
    price: Optional[str] = None
    worth_buying: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat() + "Z")
    reviews: List[ReviewItem] = []

class LLMRawResponse(BaseModel):
    site_name: str
    product_name: Optional[str] = None
    categories: Optional[str] = None
    subcategories: Optional[str] = None
    product_details: Optional[Dict[str, Any]] = None
    product_rating: Optional[float] = None
    price: Optional[str] = None
    reviews: List[Dict[str, Any]] = []
    pros_cons: Optional[Dict[str, List[str]]] = None
    trust_score: Optional[float] = None
    worth_buying: Optional[str] = None

# Add LLMFailureSummary or use ProductSummary with defaults directly in processor