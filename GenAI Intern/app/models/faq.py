from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class FAQ(Base):
    """Frequently Asked Questions model."""
    
    __tablename__ = "faqs"
    
    id = Column(Integer, primary_key=True, index=True)
    store_analysis_id = Column(Integer, ForeignKey("store_analyses.id"), nullable=False)
    
    # FAQ content
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(200), nullable=True)  # shipping, payment, returns, etc.
    
    # Source information
    source_url = Column(String(500), nullable=True)
    source_section = Column(String(200), nullable=True)  # "FAQ Page", "Product Page", etc.
    
    # Priority/ordering
    display_order = Column(Integer, nullable=True)
    is_featured = Column(String(10), nullable=True)  # highlighted FAQ
    
    # Relationships
    store_analysis = relationship("StoreAnalysis", back_populates="faqs")
    
    def __repr__(self):
        return f"<FAQ(question='{self.question[:50]}...', category='{self.category}')>"
