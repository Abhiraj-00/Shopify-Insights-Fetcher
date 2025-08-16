"""Pydantic schemas for request/response models."""

from .store_analysis import (
    StoreAnalysisRequest, 
    StoreAnalysisResponse, 
    StoreAnalysisCreate,
    StoreAnalysisUpdate,
    StoreAnalysisSummary
)
from .product import ProductResponse, ProductCreate
from .social_media import SocialMediaResponse, SocialMediaCreate
from .contact_info import ContactInfoResponse, ContactInfoCreate
from .policy import PolicyResponse, PolicyCreate
from .faq import FAQResponse, FAQCreate
from .competitor import CompetitorResponse, CompetitorCreate, CompetitorAnalysisRequest
from .common import HealthResponse, ErrorResponse, SuccessResponse

__all__ = [
    "StoreAnalysisRequest",
    "StoreAnalysisResponse", 
    "StoreAnalysisCreate",
    "StoreAnalysisUpdate",
    "StoreAnalysisSummary",
    "ProductResponse",
    "ProductCreate",
    "SocialMediaResponse",
    "SocialMediaCreate",
    "ContactInfoResponse", 
    "ContactInfoCreate",
    "PolicyResponse",
    "PolicyCreate",
    "FAQResponse",
    "FAQCreate",
    "CompetitorResponse",
    "CompetitorCreate",
    "CompetitorAnalysisRequest",
    "HealthResponse",
    "ErrorResponse",
    "SuccessResponse"
]
