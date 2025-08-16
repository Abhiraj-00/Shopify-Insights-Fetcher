"""API v1 routes."""

from fastapi import APIRouter
from .endpoints import store_analysis, competitor_analysis, health

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(store_analysis.router, prefix="/analyze", tags=["store-analysis"])
api_router.include_router(competitor_analysis.router, prefix="/competitors", tags=["competitor-analysis"])
