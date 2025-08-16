from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class SocialMedia(Base):
    """Social media handles and links model."""
    
    __tablename__ = "social_media"
    
    id = Column(Integer, primary_key=True, index=True)
    store_analysis_id = Column(Integer, ForeignKey("store_analyses.id"), nullable=False)
    
    # Social media platforms
    platform = Column(String(50), nullable=False)  # instagram, facebook, twitter, tiktok, youtube, etc.
    handle = Column(String(200), nullable=True)  # @username
    url = Column(String(500), nullable=False)
    
    # Additional info
    followers_count = Column(String(50), nullable=True)  # Might be text like "10K+"
    verification_status = Column(String(20), nullable=True)  # verified, unverified, unknown
    
    # Relationships
    store_analysis = relationship("StoreAnalysis", back_populates="social_media")
    
    def __repr__(self):
        return f"<SocialMedia(platform='{self.platform}', handle='{self.handle}')>"
