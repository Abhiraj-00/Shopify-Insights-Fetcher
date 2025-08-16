from pydantic import BaseModel, HttpUrl, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from .product import ProductResponse
from .social_media import SocialMediaResponse
from .contact_info import ContactInfoResponse
from .policy import PolicyResponse
from .faq import FAQResponse
from .competitor import CompetitorResponse


class StoreAnalysisRequest(BaseModel):
    """Request model for store analysis."""
    website_url: HttpUrl = Field(..., description="The Shopify store URL to analyze")
    include_competitors: bool = Field(default=False, description="Whether to include competitor analysis")
    deep_analysis: bool = Field(default=True, description="Whether to perform deep content analysis")
    
    @field_validator('website_url')
    @classmethod
    def validate_url(cls, v):
        url_str = str(v)
        if not url_str.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v


class StoreAnalysisCreate(BaseModel):
    """Model for creating store analysis."""
    website_url: str
    store_name: Optional[str] = None
    brand_name: Optional[str] = None
    brand_description: Optional[str] = None
    about_section: Optional[str] = None
    order_tracking_url: Optional[str] = None
    contact_us_url: Optional[str] = None
    blog_url: Optional[str] = None
    is_shopify_store: bool = False
    shopify_theme: Optional[str] = None
    currency: Optional[str] = None
    country: Optional[str] = None
    analysis_status: str = "pending"
    raw_data: Optional[Dict[str, Any]] = None


class StoreAnalysisUpdate(BaseModel):
    """Model for updating store analysis."""
    store_name: Optional[str] = None
    brand_name: Optional[str] = None
    brand_description: Optional[str] = None
    about_section: Optional[str] = None
    total_products: Optional[int] = None
    hero_products_count: Optional[int] = None
    analysis_status: Optional[str] = None
    error_message: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class StoreAnalysisSummary(BaseModel):
    """Summary model for store analysis."""
    id: int
    website_url: str
    store_name: Optional[str]
    brand_name: Optional[str]
    total_products: int
    hero_products_count: int
    analysis_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class StoreAnalysisResponse(BaseModel):
    """Complete response model for store analysis."""
    id: int
    website_url: str
    store_name: Optional[str]
    brand_name: Optional[str]
    brand_description: Optional[str]
    about_section: Optional[str]
    
    # Important links
    order_tracking_url: Optional[str]
    contact_us_url: Optional[str]
    blog_url: Optional[str]
    
    # Store metadata
    is_shopify_store: bool
    shopify_theme: Optional[str]
    currency: Optional[str]
    country: Optional[str]
    
    # Analysis metadata
    total_products: int
    hero_products_count: int
    analysis_status: str
    error_message: Optional[str]
    
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Related data
    products: List[ProductResponse] = []
    hero_products: List[ProductResponse] = []
    social_media: List[SocialMediaResponse] = []
    contact_info: List[ContactInfoResponse] = []
    policies: List[PolicyResponse] = []
    faqs: List[FAQResponse] = []
    competitors: List[CompetitorResponse] = []
    
    # Analytics summary
    insights: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True
