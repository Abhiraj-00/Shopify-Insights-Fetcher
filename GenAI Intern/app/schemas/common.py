from pydantic import BaseModel
from typing import Optional, Any, Dict


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = "healthy"
    message: str = "Service is running"
    version: str = "1.0.0"
    timestamp: str
    database_status: Optional[str] = None
    groq_api_status: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    message: str
    status_code: int
    details: Optional[Dict[str, Any]] = None
    timestamp: str


class SuccessResponse(BaseModel):
    """Generic success response model."""
    success: bool = True
    message: str
    data: Optional[Any] = None


class PaginationResponse(BaseModel):
    """Pagination metadata model."""
    page: int
    size: int
    total: int
    pages: int
    has_next: bool
    has_prev: bool
