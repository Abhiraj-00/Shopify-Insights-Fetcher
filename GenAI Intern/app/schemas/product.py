from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any


class ProductCreate(BaseModel):
    """Model for creating products."""
    product_id: Optional[str] = None
    handle: Optional[str] = None
    title: str
    description: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: Optional[List[str]] = None
    price: Optional[float] = None
    compare_at_price: Optional[float] = None
    currency: Optional[str] = None
    available: bool = True
    inventory_quantity: Optional[int] = None
    featured_image: Optional[str] = None
    images: Optional[List[str]] = None
    is_hero_product: bool = False
    collection: Optional[str] = None
    variants: Optional[Dict[str, Any]] = None
    options: Optional[Dict[str, Any]] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    product_url: Optional[str] = None
    
    @validator('price', 'compare_at_price')
    def validate_price(cls, v):
        if v is not None and v < 0:
            raise ValueError('Price cannot be negative')
        return v


class ProductResponse(BaseModel):
    """Response model for products."""
    id: int
    product_id: Optional[str]
    handle: Optional[str]
    title: str
    description: Optional[str]
    vendor: Optional[str]
    product_type: Optional[str]
    tags: Optional[List[str]]
    price: Optional[float]
    compare_at_price: Optional[float]
    currency: Optional[str]
    available: bool
    inventory_quantity: Optional[int]
    featured_image: Optional[str]
    images: Optional[List[str]]
    is_hero_product: bool
    collection: Optional[str]
    variants: Optional[Dict[str, Any]]
    options: Optional[Dict[str, Any]]
    seo_title: Optional[str]
    seo_description: Optional[str]
    product_url: Optional[str]
    
    # Computed fields
    discount_percentage: Optional[float] = None
    is_on_sale: bool = False
    
    class Config:
        from_attributes = True
    
    @validator('discount_percentage', pre=True, always=True)
    def calculate_discount(cls, v, values):
        """Calculate discount percentage if compare_at_price exists."""
        price = values.get('price')
        compare_at_price = values.get('compare_at_price')
        
        if price and compare_at_price and compare_at_price > price:
            return round(((compare_at_price - price) / compare_at_price) * 100, 2)
        return None
    
    @validator('is_on_sale', pre=True, always=True)
    def check_on_sale(cls, v, values):
        """Check if product is on sale."""
        price = values.get('price')
        compare_at_price = values.get('compare_at_price')
        return bool(price and compare_at_price and compare_at_price > price)
