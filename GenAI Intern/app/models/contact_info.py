from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class ContactInfo(Base):
    """Contact information model."""
    
    __tablename__ = "contact_info"
    
    id = Column(Integer, primary_key=True, index=True)
    store_analysis_id = Column(Integer, ForeignKey("store_analyses.id"), nullable=False)
    
    # Contact types
    contact_type = Column(String(50), nullable=False)  # email, phone, address, chat
    
    # Contact details
    value = Column(String(500), nullable=False)  # email address, phone number, etc.
    label = Column(String(200), nullable=True)  # "Customer Service", "Sales", etc.
    
    # Additional information
    is_primary = Column(String(10), nullable=True)  # primary, secondary
    availability = Column(String(200), nullable=True)  # "24/7", "Mon-Fri 9-5", etc.
    
    # Structured data for addresses
    address_data = Column(JSON, nullable=True)  # {street, city, state, country, zip}
    
    # Relationships
    store_analysis = relationship("StoreAnalysis", back_populates="contact_info")
    
    def __repr__(self):
        return f"<ContactInfo(type='{self.contact_type}', value='{self.value}')>"
