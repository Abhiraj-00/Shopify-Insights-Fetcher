from pydantic import BaseModel, validator
from typing import Optional


class PolicyCreate(BaseModel):
    """Model for creating policies."""
    policy_type: str
    title: Optional[str] = None
    content: Optional[str] = None
    url: Optional[str] = None
    key_points: Optional[str] = None
    last_updated: Optional[str] = None
    
    @validator('policy_type')
    def validate_policy_type(cls, v):
        valid_types = {
            'privacy', 'return', 'refund', 'shipping', 'terms', 
            'terms_of_service', 'cookie', 'gdpr', 'ccpa'
        }
        if v.lower() not in valid_types:
            # Don't raise error, accept any policy type
            pass
        return v.lower()


class PolicyResponse(BaseModel):
    """Response model for policies."""
    id: int
    policy_type: str
    title: Optional[str]
    content: Optional[str]
    url: Optional[str]
    key_points: Optional[str]
    last_updated: Optional[str]
    
    # Computed fields
    policy_type_display: Optional[str] = None
    content_length: Optional[int] = None
    has_key_points: bool = False
    
    class Config:
        from_attributes = True
    
    @validator('policy_type_display', pre=True, always=True)
    def get_type_display(cls, v, values):
        """Get user-friendly policy type name."""
        policy_type = values.get('policy_type', '').lower()
        display_names = {
            'privacy': 'Privacy Policy',
            'return': 'Return Policy',
            'refund': 'Refund Policy',
            'shipping': 'Shipping Policy',
            'terms': 'Terms & Conditions',
            'terms_of_service': 'Terms of Service',
            'cookie': 'Cookie Policy',
            'gdpr': 'GDPR Policy',
            'ccpa': 'CCPA Policy'
        }
        return display_names.get(policy_type, policy_type.replace('_', ' ').title())
    
    @validator('content_length', pre=True, always=True)
    def get_content_length(cls, v, values):
        """Get content length."""
        content = values.get('content', '')
        return len(content) if content else 0
    
    @validator('has_key_points', pre=True, always=True)
    def check_key_points(cls, v, values):
        """Check if policy has key points."""
        key_points = values.get('key_points', '')
        return bool(key_points and key_points.strip())
