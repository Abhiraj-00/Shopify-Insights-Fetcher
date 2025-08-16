from pydantic import BaseModel, HttpUrl, validator
from typing import Optional


class SocialMediaCreate(BaseModel):
    """Model for creating social media entries."""
    platform: str
    handle: Optional[str] = None
    url: str
    followers_count: Optional[str] = None
    verification_status: Optional[str] = None
    
    @validator('platform')
    def validate_platform(cls, v):
        valid_platforms = {
            'instagram', 'facebook', 'twitter', 'tiktok', 'youtube', 
            'linkedin', 'pinterest', 'snapchat', 'discord', 'twitch'
        }
        if v.lower() not in valid_platforms:
            # Don't raise error, just normalize the platform name
            pass
        return v.lower()
    
    @validator('verification_status')
    def validate_verification(cls, v):
        if v and v.lower() not in ['verified', 'unverified', 'unknown']:
            return 'unknown'
        return v.lower() if v else None


class SocialMediaResponse(BaseModel):
    """Response model for social media."""
    id: int
    platform: str
    handle: Optional[str]
    url: str
    followers_count: Optional[str]
    verification_status: Optional[str]
    
    # Computed fields
    platform_display_name: Optional[str] = None
    follower_count_numeric: Optional[int] = None
    
    class Config:
        from_attributes = True
    
    @validator('platform_display_name', pre=True, always=True)
    def get_display_name(cls, v, values):
        """Get user-friendly platform name."""
        platform = values.get('platform', '').lower()
        display_names = {
            'instagram': 'Instagram',
            'facebook': 'Facebook', 
            'twitter': 'Twitter/X',
            'tiktok': 'TikTok',
            'youtube': 'YouTube',
            'linkedin': 'LinkedIn',
            'pinterest': 'Pinterest',
            'snapchat': 'Snapchat',
            'discord': 'Discord',
            'twitch': 'Twitch'
        }
        return display_names.get(platform, platform.title())
    
    @validator('follower_count_numeric', pre=True, always=True)
    def parse_follower_count(cls, v, values):
        """Parse follower count string to numeric value."""
        followers = values.get('followers_count', '')
        if not followers:
            return None
        
        # Remove common formatting
        clean = followers.lower().replace(',', '').replace(' ', '')
        
        try:
            # Handle K, M, B suffixes
            if 'k' in clean:
                return int(float(clean.replace('k', '')) * 1000)
            elif 'm' in clean:
                return int(float(clean.replace('m', '')) * 1000000)
            elif 'b' in clean:
                return int(float(clean.replace('b', '')) * 1000000000)
            else:
                # Try to parse as regular number
                return int(clean)
        except (ValueError, TypeError):
            return None
