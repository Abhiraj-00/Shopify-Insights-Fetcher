from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # App settings
    app_name: str = "Shopify Store Insights-Fetcher"
    version: str = "1.0.0"
    debug: bool = True
    secret_key: str = "your-super-secret-key-change-this-in-production"
    
    # Database settings
    database_url: str = "mysql://root:password@localhost:3306/shopify_insights"
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = "password"
    db_name: str = "shopify_insights"
    
    # CORS settings
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Groq API settings
    groq_api_key: str = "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"
    groq_model: str = "llama3-8b-8192"
    max_tokens: int = 2048
    temperature: float = 0.1
    
    # Scraping settings
    request_timeout: int = 30
    max_retries: int = 3
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
