from pydantic import BaseModel, validator
from typing import Optional


class FAQCreate(BaseModel):
    """Model for creating FAQs."""
    question: str
    answer: str
    category: Optional[str] = None
    source_url: Optional[str] = None
    source_section: Optional[str] = None
    display_order: Optional[int] = None
    is_featured: Optional[str] = None
    
    @validator('question', 'answer')
    def validate_content(cls, v):
        if not v or not v.strip():
            raise ValueError('Question and answer cannot be empty')
        return v.strip()


class FAQResponse(BaseModel):
    """Response model for FAQs."""
    id: int
    question: str
    answer: str
    category: Optional[str]
    source_url: Optional[str]
    source_section: Optional[str]
    display_order: Optional[int]
    is_featured: Optional[str]
    
    # Computed fields
    question_length: int = 0
    answer_length: int = 0
    category_display: Optional[str] = None
    
    class Config:
        from_attributes = True
    
    @validator('question_length', pre=True, always=True)
    def get_question_length(cls, v, values):
        """Get question length."""
        question = values.get('question', '')
        return len(question)
    
    @validator('answer_length', pre=True, always=True)
    def get_answer_length(cls, v, values):
        """Get answer length."""
        answer = values.get('answer', '')
        return len(answer)
    
    @validator('category_display', pre=True, always=True)
    def get_category_display(cls, v, values):
        """Get user-friendly category name."""
        category = values.get('category', '')
        if not category:
            return 'General'
        
        # Common category mappings
        display_names = {
            'shipping': 'Shipping & Delivery',
            'payment': 'Payment & Billing',
            'returns': 'Returns & Exchanges',
            'refunds': 'Refunds',
            'products': 'Products',
            'orders': 'Orders',
            'account': 'Account & Profile',
            'technical': 'Technical Support',
            'general': 'General'
        }
        
        return display_names.get(category.lower(), category.title())
