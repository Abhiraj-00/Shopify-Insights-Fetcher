from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import logging
from datetime import datetime

from app.database import get_db
from app.models import StoreAnalysis, Competitor
from app.schemas import (
    CompetitorAnalysisRequest,
    CompetitorResponse,
    StoreAnalysisResponse,
    ErrorResponse,
    SuccessResponse
)
from app.services import CompetitorAnalyzerService
from app.utils.exceptions import AnalysisError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=List[CompetitorResponse], status_code=201)
async def analyze_competitors(
    request: CompetitorAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Analyze competitors for a given store.
    
    This endpoint finds and analyzes competitors for the provided store URL.
    The analysis includes business information, product comparison, and competitive positioning.
    """
    try:
        logger.info(f"Starting competitor analysis for: {request.website_url}")
        
        # Find or create store analysis
        store_analysis = db.query(StoreAnalysis).filter(
            StoreAnalysis.website_url == str(request.website_url)
        ).first()
        
        if not store_analysis:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Store Not Found",
                    "message": "Please analyze the main store first before analyzing competitors",
                    "status_code": 404,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        # Initialize competitor analyzer
        competitor_analyzer = CompetitorAnalyzerService(db)
        
        # Perform competitor analysis
        competitors = await competitor_analyzer.analyze_competitors(
            store_analysis=store_analysis,
            max_competitors=request.max_competitors,
            analysis_depth=request.analysis_depth
        )
        
        # Convert to response format
        competitor_responses = [
            CompetitorResponse.from_orm(competitor) for competitor in competitors
        ]
        
        logger.info(f"Completed competitor analysis. Found {len(competitors)} competitors")
        return competitor_responses
        
    except HTTPException:
        raise
    except AnalysisError as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Analysis Error",
                "message": str(e),
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    except Exception as e:
        logger.error(f"Unexpected error during competitor analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "An unexpected error occurred during competitor analysis",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get("/store/{store_id}", response_model=List[CompetitorResponse])
async def get_store_competitors(
    store_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all competitors for a specific store analysis.
    """
    try:
        # Verify store exists
        store_analysis = db.query(StoreAnalysis).filter(StoreAnalysis.id == store_id).first()
        
        if not store_analysis:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Store Not Found",
                    "message": f"No store analysis found with ID {store_id}",
                    "status_code": 404,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        # Get competitors
        competitors = db.query(Competitor).filter(
            Competitor.store_analysis_id == store_id
        ).all()
        
        return [CompetitorResponse.from_orm(competitor) for competitor in competitors]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving competitors for store {store_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to retrieve competitors",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get("/{competitor_id}", response_model=CompetitorResponse)
async def get_competitor(
    competitor_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific competitor.
    """
    try:
        competitor = db.query(Competitor).filter(Competitor.id == competitor_id).first()
        
        if not competitor:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Competitor Not Found",
                    "message": f"No competitor found with ID {competitor_id}",
                    "status_code": 404,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        return CompetitorResponse.from_orm(competitor)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving competitor {competitor_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to retrieve competitor",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.delete("/{competitor_id}", response_model=SuccessResponse)
async def delete_competitor(
    competitor_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a specific competitor analysis.
    """
    try:
        competitor = db.query(Competitor).filter(Competitor.id == competitor_id).first()
        
        if not competitor:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Competitor Not Found",
                    "message": f"No competitor found with ID {competitor_id}",
                    "status_code": 404,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        db.delete(competitor)
        db.commit()
        
        return SuccessResponse(
            success=True,
            message=f"Competitor {competitor_id} deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting competitor {competitor_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to delete competitor",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get("/search/{query}", response_model=List[CompetitorResponse])
async def search_competitors(
    query: str,
    max_results: int = 10,
    db: Session = Depends(get_db)
):
    """
    Search for competitors by name or industry.
    """
    try:
        competitors = db.query(Competitor).filter(
            Competitor.competitor_name.ilike(f"%{query}%") |
            Competitor.industry.ilike(f"%{query}%")
        ).limit(max_results).all()
        
        return [CompetitorResponse.from_orm(competitor) for competitor in competitors]
        
    except Exception as e:
        logger.error(f"Error searching competitors: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to search competitors",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
