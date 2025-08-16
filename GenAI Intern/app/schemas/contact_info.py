from pydantic import BaseModel, validator, EmailStr
from typing import Optional, Dict, Any


class ContactInfoCreate(BaseModel):
    """Model for creating contact information."""
    contact_type: str
    value: str
    label: Optional[str] = None
    is_primary: Optional[str] = None
    availability: Optional[str] = None
    address_data: Optional[Dict[str, Any]] = None
    
    @validator('contact_type')
    def validate_contact_type(cls, v):
        valid_types = ['email', 'phone', 'address', 'chat', 'whatsapp', 'telegram']
        if v.lower() not in valid_types:
            # Don't raise error, accept any type
            pass
        return v.lower()
    
    @validator('value')
    def validate_value(cls, v, values):
        """Basic validation for contact values."""
        contact_type = values.get('contact_type', '').lower()
        
        if contact_type == 'email':
            # Basic email validation
            if '@' not in v or '.' not in v.split('@')[-1]:
                raise ValueError('Invalid email format')
        elif contact_type == 'phone':
            # Remove common phone formatting
            clean_phone = ''.join(filter(str.isdigit, v))
            if len(clean_phone) < 7:  # Minimum phone number length
                raise ValueError('Phone number too short')
        
        return v


class ContactInfoResponse(BaseModel):
    """Response model for contact information."""
    id: int
    contact_type: str
    value: str
    label: Optional[str]
    is_primary: Optional[str]
    availability: Optional[str]
    address_data: Optional[Dict[str, Any]]
    
    # Computed fields
    formatted_value: Optional[str] = None
    contact_type_display: Optional[str] = None
    
    class Config:
        from_attributes = True
    
    @validator('formatted_value', pre=True, always=True)
    def format_contact_value(cls, v, values):
        """Format contact value for display."""
        contact_type = values.get('contact_type', '').lower()
        value = values.get('value', '')
        
        if contact_type == 'phone':
            # Format phone number
            clean = ''.join(filter(str.isdigit, value))
            if len(clean) == 10:  # US format
                return f"({clean[:3]}) {clean[3:6]}-{clean[6:]}"
            elif len(clean) == 11 and clean.startswith('1'):  # US with country code
                return f"+1 ({clean[1:4]}) {clean[4:7]}-{clean[7:]}"
            else:
                return value  # Return original if can't format
        elif contact_type == 'email':
            return value.lower()
        else:
            return value
    
    @validator('contact_type_display', pre=True, always=True)
    def get_type_display(cls, v, values):
        """Get user-friendly contact type name."""
        contact_type = values.get('contact_type', '').lower()
        display_names = {
            'email': 'Email',
            'phone': 'Phone',
            'address': 'Address',
            'chat': 'Live Chat',
            'whatsapp': 'WhatsApp',
            'telegram': 'Telegram'
        }
        return display_names.get(contact_type, contact_type.title())
