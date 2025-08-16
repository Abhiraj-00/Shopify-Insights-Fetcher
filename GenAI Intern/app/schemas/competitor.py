from pydantic import BaseModel, HttpUrl, validator, Field
from typing import Optional, Dict, Any, List


class CompetitorAnalysisRequest(BaseModel):
    """Request model for competitor analysis."""
    website_url: HttpUrl = Field(..., description="The main store URL to find competitors for")
    max_competitors: int = Field(default=5, ge=1, le=10, description="Maximum number of competitors to analyze")
    analysis_depth: str = Field(default="basic", description="Analysis depth: basic, detailed, comprehensive")
    
    @validator('analysis_depth')
    def validate_depth(cls, v):
        valid_depths = ['basic', 'detailed', 'comprehensive']
        if v.lower() not in valid_depths:
            raise ValueError(f'Analysis depth must be one of: {valid_depths}')
        return v.lower()


class CompetitorCreate(BaseModel):
    """Model for creating competitors."""
    competitor_name: str
    competitor_url: str
    industry: Optional[str] = None
    business_model: Optional[str] = None
    target_market: Optional[str] = None
    estimated_monthly_traffic: Optional[str] = None
    social_media_following: Optional[Dict[str, Any]] = None
    product_count: Optional[int] = None
    price_range: Optional[str] = None
    unique_selling_points: Optional[str] = None
    competitive_advantages: Optional[str] = None
    weaknesses: Optional[str] = None
    similarity_score: Optional[float] = None
    threat_level: Optional[str] = None
    discovery_method: Optional[str] = None
    discovery_keywords: Optional[List[str]] = None
    
    @validator('similarity_score')
    def validate_similarity_score(cls, v):
        if v is not None and (v < 0 or v > 1):
            raise ValueError('Similarity score must be between 0 and 1')
        return v
    
    @validator('threat_level')
    def validate_threat_level(cls, v):
        if v is None:
            return None
        if v and v.lower() not in ['high', 'medium', 'low']:
            return 'medium'  # Default fallback
        return v.lower() if v else None


class CompetitorResponse(BaseModel):
    """Response model for competitors."""
    id: int
    competitor_name: str
    competitor_url: str
    industry: Optional[str]
    business_model: Optional[str]
    target_market: Optional[str]
    estimated_monthly_traffic: Optional[str]
    social_media_following: Optional[Dict[str, Any]]
    product_count: Optional[int]
    price_range: Optional[str]
    unique_selling_points: Optional[str]
    competitive_advantages: Optional[str]
    weaknesses: Optional[str]
    similarity_score: Optional[float]
    threat_level: Optional[str]
    discovery_method: Optional[str]
    discovery_keywords: Optional[List[str]]
    
    # Computed fields
    threat_level_display: Optional[str] = None
    similarity_percentage: Optional[int] = None
    total_social_following: Optional[int] = None
    
    class Config:
        from_attributes = True
    
    @validator('threat_level_display', pre=True, always=True)
    def get_threat_display(cls, v, values):
        """Get user-friendly threat level."""
        threat_level = values.get('threat_level')
        threat = threat_level.lower() if threat_level and isinstance(threat_level, str) else ''
        display_names = {
            'high': 'High Threat',
            'medium': 'Medium Threat', 
            'low': 'Low Threat'
        }
        return display_names.get(threat, 'Unknown')
    
    @validator('similarity_percentage', pre=True, always=True)
    def get_similarity_percentage(cls, v, values):
        """Convert similarity score to percentage."""
        score = values.get('similarity_score')
        return int(score * 100) if score is not None else None
    
    @validator('total_social_following', pre=True, always=True)
    def calculate_total_following(cls, v, values):
        """Calculate total social media following."""
        social_data = values.get('social_media_following', {})
        if not social_data:
            return None
        
        total = 0
        for platform, count in social_data.items():
            if isinstance(count, (int, float)):
                total += int(count)
            elif isinstance(count, str):
                # Try to parse string counts like "10K", "1.5M"
                try:
                    clean = count.lower().replace(',', '').replace(' ', '')
                    if 'k' in clean:
                        total += int(float(clean.replace('k', '')) * 1000)
                    elif 'm' in clean:
                        total += int(float(clean.replace('m', '')) * 1000000)
                    elif 'b' in clean:
                        total += int(float(clean.replace('b', '')) * 1000000000)
                    else:
                        total += int(clean)
                except (ValueError, TypeError):
                    continue
        
        return total if total > 0 else None
