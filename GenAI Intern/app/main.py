"""
Main FastAPI application for Shopify Store Insights-Fetcher.

This application provides comprehensive analysis of Shopify stores including:
- Product catalog extraction
- Policy analysis
- FAQ extraction
- Social media discovery
- Contact information
- Competitor analysis
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import logging
import time
from datetime import datetime

from app.config import settings
from app.database import create_tables, test_connection
from app.api.v1 import api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="A comprehensive FastAPI application for extracting insights from Shopify stores without using official APIs",
    version=settings.version,
    debug=settings.debug,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted host middleware for security
if not settings.debug:
    app.add_middleware(
        TrustedHostMiddleware, 
        allowed_hosts=["localhost", "127.0.0.1", "*.vercel.app"]
    )

# Static files and templates
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
    templates = Jinja2Templates(directory="templates")
    logger.info("Static files and templates configured")
except Exception as e:
    logger.warning(f"Static files or templates not available: {e}")
    templates = None

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests."""
    start_time = time.time()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url}")
    
    response = await call_next(request)
    
    # Log response
    process_time = time.time() - start_time
    logger.info(f"Response: {response.status_code} - {process_time:.4f}s")
    
    # Add process time header
    response.headers["X-Process-Time"] = str(process_time)
    
    return response


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info(f"Starting {settings.app_name} v{settings.version}")
    
    # Test database connection
    if test_connection():
        logger.info("Database connection successful")
        
        # Create tables if they don't exist
        try:
            create_tables()
            logger.info("Database tables verified/created")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
    else:
        logger.error("Database connection failed")
    
    logger.info("Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("Shutting down application")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """
    Serve the main application interface.
    """
    if templates:
        return templates.TemplateResponse("index.html", {"request": request})
    else:
        return HTMLResponse(content="""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Shopify Store Insights-Fetcher</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
                .container { max-width: 800px; margin: 0 auto; text-align: center; }
                .card { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); border-radius: 15px; padding: 30px; margin: 20px 0; }
                .api-link { display: inline-block; background: rgba(255,255,255,0.2); padding: 10px 20px; border-radius: 8px; text-decoration: none; color: white; margin: 10px; }
                .api-link:hover { background: rgba(255,255,255,0.3); }
                h1 { font-size: 2.5em; margin-bottom: 20px; }
                h2 { color: #f0f0f0; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="card">
                    <h1>🛍️ Shopify Store Insights-Fetcher</h1>
                    <p>A comprehensive FastAPI application for extracting insights from Shopify stores</p>
                </div>
                
                <div class="card">
                    <h2>🚀 Quick Start</h2>
                    <p>Use the API endpoints to analyze Shopify stores:</p>
                    <a href="/docs" class="api-link">📚 API Documentation</a>
                    <a href="/api/v1/health" class="api-link">❤️ Health Check</a>
                </div>
                
                <div class="card">
                    <h2>🔧 API Endpoints</h2>
                    <div style="text-align: left; max-width: 600px; margin: 0 auto;">
                        <p><strong>POST /api/v1/analyze/store</strong> - Analyze a Shopify store</p>
                        <p><strong>GET /api/v1/analyze/store/{id}</strong> - Get analysis results</p>
                        <p><strong>POST /api/v1/competitors/analyze</strong> - Analyze competitors</p>
                        <p><strong>GET /api/v1/health</strong> - Check system health</p>
                    </div>
                </div>
                
                <div class="card">
                    <h2>📊 Features</h2>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0;">
                        <div>✅ Product Catalog</div>
                        <div>✅ Hero Products</div>
                        <div>✅ Store Policies</div>
                        <div>✅ FAQ Extraction</div>
                        <div>✅ Social Media Links</div>
                        <div>✅ Contact Information</div>
                        <div>✅ Competitor Analysis</div>
                        <div>✅ LLM Insights</div>
                    </div>
                </div>
                
                <div class="card">
                    <p><small>Version: 1.0.0 | Built with FastAPI & ❤️</small></p>
                </div>
            </div>
        </body>
        </html>
        """)


@app.get("/favicon.ico")
async def favicon():
    """Return a simple favicon response."""
    return HTMLResponse(content="", status_code=204)


# Custom exception handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Handle 404 errors."""
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head><title>404 - Page Not Found</title></head>
        <body style="font-family: Arial; text-align: center; margin-top: 100px;">
            <h1>404 - Page Not Found</h1>
            <p>The requested resource was not found.</p>
            <a href="/">← Go back to home</a>
        </body>
        </html>
        """,
        status_code=404
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {exc}")
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head><title>500 - Internal Server Error</title></head>
        <body style="font-family: Arial; text-align: center; margin-top: 100px;">
            <h1>500 - Internal Server Error</h1>
            <p>Something went wrong on our end.</p>
            <a href="/">← Go back to home</a>
        </body>
        </html>
        """,
        status_code=500
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
