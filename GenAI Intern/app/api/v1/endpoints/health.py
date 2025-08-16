from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging
from datetime import datetime

from app.database import get_db, test_connection
from app.schemas import HealthResponse
from app.config import settings
from app.services import LLMService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns the health status of the application and its dependencies.
    """
    try:
        # Test database connection
        db_status = "healthy" if test_connection() else "unhealthy"
        
        # Test Groq API connection
        groq_status = await _test_groq_connection()
        
        # Determine overall status
        overall_status = "healthy" if db_status == "healthy" and groq_status == "healthy" else "unhealthy"
        
        return HealthResponse(
            status=overall_status,
            message="Service is running properly" if overall_status == "healthy" else "Service has issues",
            version=settings.app_name + " " + "1.0.0",
            timestamp=datetime.utcnow().isoformat(),
            database_status=db_status,
            groq_api_status=groq_status
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            message=f"Health check failed: {str(e)}",
            version=settings.app_name + " " + "1.0.0",
            timestamp=datetime.utcnow().isoformat(),
            database_status="unknown",
            groq_api_status="unknown"
        )


@router.get("/detailed", response_model=dict)
async def detailed_health_check(db: Session = Depends(get_db)):
    """
    Detailed health check with comprehensive system information.
    """
    try:
        health_info = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "environment": "development" if settings.debug else "production",
            "components": {}
        }
        
        # Database health
        try:
            db.execute("SELECT 1")
            health_info["components"]["database"] = {
                "status": "healthy",
                "url": settings.database_url.split("@")[1] if "@" in settings.database_url else "hidden",
                "message": "Database connection successful"
            }
        except Exception as e:
            health_info["components"]["database"] = {
                "status": "unhealthy",
                "message": f"Database error: {str(e)}"
            }
            health_info["status"] = "unhealthy"
        
        # Groq API health
        groq_status = await _test_groq_connection()
        health_info["components"]["groq_api"] = {
            "status": groq_status,
            "model": settings.groq_model,
            "message": "Groq API connection successful" if groq_status == "healthy" else "Groq API unavailable"
        }
        
        if groq_status != "healthy":
            health_info["status"] = "unhealthy"
        
        # System resources (basic info)
        import psutil
        import os
        
        health_info["components"]["system"] = {
            "status": "healthy",
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "process_id": os.getpid()
        }
        
        # Application configuration
        health_info["components"]["configuration"] = {
            "status": "healthy",
            "debug_mode": settings.debug,
            "request_timeout": settings.request_timeout,
            "max_retries": settings.max_retries
        }
        
        return health_info
        
    except Exception as e:
        logger.error(f"Detailed health check failed: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e),
            "message": "Detailed health check failed"
        }


async def _test_groq_connection() -> str:
    """Test Groq API connection."""
    try:
        llm_service = LLMService()
        
        # Simple test query
        from groq import AsyncGroq
        client = AsyncGroq(api_key=settings.groq_api_key)
        
        response = await client.chat.completions.create(
            model=settings.groq_model,
            messages=[{"role": "user", "content": "test"}],
            max_tokens=5,
            temperature=0.1
        )
        
        if response and response.choices:
            return "healthy"
        else:
            return "unhealthy"
            
    except Exception as e:
        logger.warning(f"Groq API test failed: {e}")
        return "unhealthy"


@router.get("/metrics")
async def get_metrics(db: Session = Depends(get_db)):
    """
    Get application metrics and statistics.
    """
    try:
        from app.models import StoreAnalysis, Product, Competitor
        
        # Database statistics
        total_analyses = db.query(StoreAnalysis).count()
        completed_analyses = db.query(StoreAnalysis).filter(
            StoreAnalysis.analysis_status == "completed"
        ).count()
        failed_analyses = db.query(StoreAnalysis).filter(
            StoreAnalysis.analysis_status == "failed"
        ).count()
        
        total_products = db.query(Product).count()
        total_competitors = db.query(Competitor).count()
        
        # Recent activity (last 24 hours)
        from datetime import timedelta
        recent_cutoff = datetime.utcnow() - timedelta(hours=24)
        recent_analyses = db.query(StoreAnalysis).filter(
            StoreAnalysis.created_at >= recent_cutoff
        ).count()
        
        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "database_stats": {
                "total_store_analyses": total_analyses,
                "completed_analyses": completed_analyses,
                "failed_analyses": failed_analyses,
                "success_rate": f"{(completed_analyses / total_analyses * 100):.1f}%" if total_analyses > 0 else "N/A",
                "total_products": total_products,
                "total_competitors": total_competitors
            },
            "recent_activity": {
                "analyses_last_24h": recent_analyses
            },
            "system_info": {
                "uptime": "Available in detailed health check",
                "version": "1.0.0"
            }
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        return {
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
            "message": "Failed to retrieve metrics"
        }
