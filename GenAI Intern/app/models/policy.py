from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Policy(Base):
    """Store policies model (privacy, return, refund, etc.)."""
    
    __tablename__ = "policies"
    
    id = Column(Integer, primary_key=True, index=True)
    store_analysis_id = Column(Integer, ForeignKey("store_analyses.id"), nullable=False)
    
    # Policy information
    policy_type = Column(String(100), nullable=False)  # privacy, return, refund, shipping, terms
    title = Column(String(500), nullable=True)
    content = Column(Text, nullable=True)
    url = Column(String(500), nullable=True)
    
    # Key highlights extracted by LLM
    key_points = Column(Text, nullable=True)  # JSON string of key policy points
    
    # Timestamps
    last_updated = Column(String(100), nullable=True)  # Date mentioned in policy
    
    # Relationships
    store_analysis = relationship("StoreAnalysis", back_populates="policies")
    
    def __repr__(self):
        return f"<Policy(type='{self.policy_type}', title='{self.title}')>"
