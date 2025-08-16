from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import logging
from datetime import datetime

from app.database import get_db
from app.models import StoreAnalysis
from app.schemas import (
    StoreAnalysisRequest,
    StoreAnalysisResponse,
    StoreAnalysisSummary,
    ErrorResponse,
    SuccessResponse
)
from app.services import StoreAnalyzerService, CompetitorAnalyzerService
from app.utils.exceptions import StoreNotFoundError, AnalysisError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=StoreAnalysisResponse, status_code=201)
async def analyze_store(
    request: StoreAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Analyze a Shopify store and extract insights.
    
    This endpoint accepts a Shopify store URL and performs comprehensive analysis
    including product catalog, policies, FAQs, social media, and contact information.
    """
    try:
        logger.info(f"Starting analysis for store: {request.website_url}")
        
        # Check if analysis already exists and is recent
        existing_analysis = db.query(StoreAnalysis).filter(
            StoreAnalysis.website_url == str(request.website_url)
        ).first()
        
        if existing_analysis and existing_analysis.analysis_status == "completed":
            logger.info(f"Returning existing analysis for {request.website_url}")
            return _build_analysis_response(existing_analysis, db)
        
        # Initialize analyzer service
        analyzer = StoreAnalyzerService(db)
        
        # Start analysis (this is async but will complete in background)
        analysis = await analyzer.analyze_store(
            website_url=str(request.website_url),
            deep_analysis=request.deep_analysis
        )
        
        # If competitor analysis is requested, add it as background task
        if request.include_competitors:
            background_tasks.add_task(
                _analyze_competitors_background,
                analysis.id,
                db
            )
        
        # Return the analysis response
        return _build_analysis_response(analysis, db)
        
    except StoreNotFoundError:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "Store Not Found",
                "message": "The provided URL does not appear to be a valid website",
                "status_code": 404,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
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
        logger.error(f"Unexpected error during store analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "An unexpected error occurred during analysis",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get("/store/{store_id}", response_model=StoreAnalysisResponse)
async def get_store_analysis(
    store_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific store analysis by ID.
    
    Returns the complete analysis including all extracted data.
    """
    try:
        analysis = db.query(StoreAnalysis).filter(StoreAnalysis.id == store_id).first()
        
        if not analysis:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Analysis Not Found",
                    "message": f"No analysis found with ID {store_id}",
                    "status_code": 404,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        return _build_analysis_response(analysis, db)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving analysis {store_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to retrieve analysis",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.get("/stores", response_model=List[StoreAnalysisSummary])
async def list_store_analyses(
    skip: int = 0,
    limit: int = 10,
    status: str = None,
    db: Session = Depends(get_db)
):
    """
    List all store analyses with pagination.
    
    Query parameters:
    - skip: Number of records to skip (for pagination)
    - limit: Maximum number of records to return
    - status: Filter by analysis status (pending, completed, failed)
    """
    try:
        query = db.query(StoreAnalysis)
        
        if status:
            query = query.filter(StoreAnalysis.analysis_status == status)
        
        analyses = query.offset(skip).limit(limit).all()
        
        return [
            StoreAnalysisSummary(
                id=analysis.id,
                website_url=analysis.website_url,
                store_name=analysis.store_name,
                brand_name=analysis.brand_name,
                total_products=analysis.total_products,
                hero_products_count=analysis.hero_products_count,
                analysis_status=analysis.analysis_status,
                created_at=analysis.created_at
            )
            for analysis in analyses
        ]
        
    except Exception as e:
        logger.error(f"Error listing store analyses: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to retrieve store analyses",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@router.delete("/store/{store_id}", response_model=SuccessResponse)
async def delete_store_analysis(
    store_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a store analysis and all related data.
    """
    try:
        analysis = db.query(StoreAnalysis).filter(StoreAnalysis.id == store_id).first()
        
        if not analysis:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Analysis Not Found",
                    "message": f"No analysis found with ID {store_id}",
                    "status_code": 404,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        db.delete(analysis)
        db.commit()
        
        return SuccessResponse(
            success=True,
            message=f"Store analysis {store_id} deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting analysis {store_id}: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to delete analysis",
                "status_code": 500,
                "timestamp": datetime.utcnow().isoformat()
            }
        )


async def _analyze_competitors_background(analysis_id: int, db: Session):
    """Background task to analyze competitors."""
    try:
        analysis = db.query(StoreAnalysis).filter(StoreAnalysis.id == analysis_id).first()
        if not analysis:
            logger.error(f"Analysis {analysis_id} not found for competitor analysis")
            return
        
        competitor_analyzer = CompetitorAnalyzerService(db)
        await competitor_analyzer.analyze_competitors(
            store_analysis=analysis,
            max_competitors=5,
            analysis_depth="detailed"
        )
        
        logger.info(f"Completed competitor analysis for store {analysis_id}")
        
    except Exception as e:
        logger.error(f"Background competitor analysis failed for {analysis_id}: {e}")


def _build_analysis_response(analysis: StoreAnalysis, db: Session) -> StoreAnalysisResponse:
    """Build complete analysis response."""
    from app.schemas import (
        ProductResponse, SocialMediaResponse, ContactInfoResponse,
        PolicyResponse, FAQResponse, CompetitorResponse
    )
    from app.services.data_processor import DataProcessorService
    
    # Get related data
    products = [ProductResponse.model_validate(p) for p in analysis.products]
    hero_products = [ProductResponse.model_validate(p) for p in analysis.products if p.is_hero_product]
    social_media = [SocialMediaResponse.model_validate(s) for s in analysis.social_media]
    contact_info = [ContactInfoResponse.model_validate(c) for c in analysis.contact_info]
    policies = [PolicyResponse.model_validate(p) for p in analysis.policies]
    faqs = [FAQResponse.model_validate(f) for f in analysis.faqs]
    competitors = [CompetitorResponse.model_validate(c) for c in analysis.competitors]
    
    # Generate insights
    data_processor = DataProcessorService()
    insights = data_processor.generate_analysis_summary(analysis)
    
    return StoreAnalysisResponse(
        id=analysis.id,
        website_url=analysis.website_url,
        store_name=analysis.store_name,
        brand_name=analysis.brand_name,
        brand_description=analysis.brand_description,
        about_section=analysis.about_section,
        order_tracking_url=analysis.order_tracking_url,
        contact_us_url=analysis.contact_us_url,
        blog_url=analysis.blog_url,
        is_shopify_store=analysis.is_shopify_store,
        shopify_theme=analysis.shopify_theme,
        currency=analysis.currency,
        country=analysis.country,
        total_products=analysis.total_products,
        hero_products_count=analysis.hero_products_count,
        analysis_status=analysis.analysis_status,
        error_message=analysis.error_message,
        created_at=analysis.created_at,
        updated_at=analysis.updated_at,
        products=products,
        hero_products=hero_products,
        social_media=social_media,
        contact_info=contact_info,
        policies=policies,
        faqs=faqs,
        competitors=competitors,
        insights=insights
    )
