from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from app.database import Base


class Competitor(Base):
    """Competitor analysis model."""
    
    __tablename__ = "competitors"
    
    id = Column(Integer, primary_key=True, index=True)
    store_analysis_id = Column(Integer, ForeignKey("store_analyses.id"), nullable=False)
    
    # Competitor information
    competitor_name = Column(String(200), nullable=False)
    competitor_url = Column(String(500), nullable=False)
    
    # Business details
    industry = Column(String(200), nullable=True)
    business_model = Column(String(200), nullable=True)
    target_market = Column(String(200), nullable=True)
    
    # Competitive metrics
    estimated_monthly_traffic = Column(String(100), nullable=True)
    social_media_following = Column(JSON, nullable=True)  # Platform-wise following
    product_count = Column(Integer, nullable=True)
    price_range = Column(String(100), nullable=True)  # "$10-$100"
    
    # Key differentiators
    unique_selling_points = Column(Text, nullable=True)
    competitive_advantages = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    
    # Analysis data
    similarity_score = Column(Float, nullable=True)  # 0-1 similarity to main store
    threat_level = Column(String(50), nullable=True)  # high, medium, low
    
    # Discovery method
    discovery_method = Column(String(100), nullable=True)  # google_search, similar_stores, manual
    discovery_keywords = Column(JSON, nullable=True)
    
    # Relationships
    store_analysis = relationship("StoreAnalysis", back_populates="competitors")
    
    def __repr__(self):
        return f"<Competitor(name='{self.competitor_name}', url='{self.competitor_url}')>"
