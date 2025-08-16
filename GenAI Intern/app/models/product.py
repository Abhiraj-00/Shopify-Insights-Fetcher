from sqlalchemy import Column, Integer, String, Text, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Product(Base):
    """Product model for storing product information."""
    
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    store_analysis_id = Column(Integer, ForeignKey("store_analyses.id"), nullable=False)
    
    # Product identifiers
    product_id = Column(String(100), nullable=True)  # Shopify product ID
    handle = Column(String(200), nullable=True, index=True)
    title = Column(String(500), nullable=False)
    
    # Product details
    description = Column(Text, nullable=True)
    vendor = Column(String(200), nullable=True)
    product_type = Column(String(200), nullable=True)
    tags = Column(JSON, nullable=True)  # List of tags
    
    # Pricing
    price = Column(Float, nullable=True)
    compare_at_price = Column(Float, nullable=True)
    currency = Column(String(10), nullable=True)
    
    # Availability
    available = Column(Boolean, default=True)
    inventory_quantity = Column(Integer, nullable=True)
    
    # Images
    featured_image = Column(String(1000), nullable=True)
    images = Column(JSON, nullable=True)  # List of image URLs
    
    # Categorization
    is_hero_product = Column(Boolean, default=False)  # Featured on homepage
    collection = Column(String(200), nullable=True)
    
    # Product variants
    variants = Column(JSON, nullable=True)  # Product variants data
    options = Column(JSON, nullable=True)  # Product options (size, color, etc.)
    
    # SEO
    seo_title = Column(String(500), nullable=True)
    seo_description = Column(Text, nullable=True)
    
    # URLs
    product_url = Column(String(1000), nullable=True)
    
    # Relationships
    store_analysis = relationship("StoreAnalysis", back_populates="products")
    
    def __repr__(self):
        return f"<Product(id={self.id}, title='{self.title}', price={self.price})>"
