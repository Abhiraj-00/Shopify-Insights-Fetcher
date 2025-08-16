from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class StoreAnalysis(Base):
    """Main store analysis model."""
    
    __tablename__ = "store_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    website_url = Column(String(500), nullable=False, index=True)
    store_name = Column(String(200), nullable=True)
    brand_name = Column(String(200), nullable=True)
    
    # Brand context
    brand_description = Column(Text, nullable=True)
    about_section = Column(Text, nullable=True)
    
    # Important links
    order_tracking_url = Column(String(500), nullable=True)
    contact_us_url = Column(String(500), nullable=True)
    blog_url = Column(String(500), nullable=True)
    
    # Store metadata
    is_shopify_store = Column(Boolean, default=False)
    shopify_theme = Column(String(100), nullable=True)
    currency = Column(String(10), nullable=True)
    country = Column(String(100), nullable=True)
    
    # Analysis metadata
    total_products = Column(Integer, default=0)
    hero_products_count = Column(Integer, default=0)
    analysis_status = Column(String(50), default="pending")  # pending, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Structured data (JSON)
    raw_data = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    products = relationship("Product", back_populates="store_analysis", cascade="all, delete-orphan")
    social_media = relationship("SocialMedia", back_populates="store_analysis", cascade="all, delete-orphan")
    contact_info = relationship("ContactInfo", back_populates="store_analysis", cascade="all, delete-orphan")
    policies = relationship("Policy", back_populates="store_analysis", cascade="all, delete-orphan")
    faqs = relationship("FAQ", back_populates="store_analysis", cascade="all, delete-orphan")
    competitors = relationship("Competitor", back_populates="store_analysis", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<StoreAnalysis(id={self.id}, url='{self.website_url}', store='{self.store_name}')>"
