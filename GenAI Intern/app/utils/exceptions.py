"""Custom exceptions for the application."""


class ShopifyInsightsException(Exception):
    """Base exception for the application."""
    pass


class StoreNotFoundError(ShopifyInsightsException):
    """Raised when a store URL is not found or not accessible."""
    pass


class AnalysisError(ShopifyInsightsException):
    """Raised when store analysis fails."""
    pass


class CompetitorAnalysisError(ShopifyInsightsException):
    """Raised when competitor analysis fails."""
    pass


class LLMServiceError(ShopifyInsightsException):
    """Raised when LLM service encounters an error."""
    pass


class ScrapingError(ShopifyInsightsException):
    """Raised when web scraping fails."""
    pass


class DatabaseError(ShopifyInsightsException):
    """Raised when database operations fail."""
    pass


class ValidationError(ShopifyInsightsException):
    """Raised when data validation fails."""
    pass
