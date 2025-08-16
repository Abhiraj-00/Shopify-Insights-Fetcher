import asyncio
import logging
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models import StoreAnalysis, Competitor
from app.schemas import CompetitorCreate
from app.services.llm_service import LLMService
from app.scrapers import CompetitorScraper, ShopifyScraper

logger = logging.getLogger(__name__)


class CompetitorAnalyzerService:
    """Service for analyzing competitors of Shopify stores."""
    
    def __init__(self, db: Session):
        self.db = db
        self.competitor_scraper = CompetitorScraper()
        self.shopify_scraper = ShopifyScraper()
        self.llm_service = LLMService()
    
    async def analyze_competitors(
        self,
        store_analysis: StoreAnalysis,
        max_competitors: int = 5,
        analysis_depth: str = "basic"
    ) -> List[Competitor]:
        """
        Analyze competitors for a given store.
        
        Args:
            store_analysis: The main store analysis
            max_competitors: Maximum number of competitors to analyze
            analysis_depth: Depth of analysis (basic, detailed, comprehensive)
            
        Returns:
            List[Competitor]: List of analyzed competitors
        """
        logger.info(f"Starting competitor analysis for {store_analysis.website_url}")
        
        try:
            # Step 1: Discover competitors
            competitor_urls = await self._discover_competitors(store_analysis, max_competitors)
            
            # Step 2: Analyze each competitor
            competitors = []
            for url in competitor_urls:
                try:
                    competitor = await self._analyze_single_competitor(
                        store_analysis, url, analysis_depth
                    )
                    if competitor:
                        competitors.append(competitor)
                except Exception as e:
                    logger.warning(f"Failed to analyze competitor {url}: {e}")
                    continue
            
            logger.info(f"Completed competitor analysis. Found {len(competitors)} competitors")
            return competitors
            
        except Exception as e:
            logger.error(f"Competitor analysis failed: {e}")
            raise
    
    async def _discover_competitors(self, store_analysis: StoreAnalysis, max_competitors: int) -> List[str]:
        """
        Discover competitors using multiple methods.
        
        Args:
            store_analysis: The main store analysis
            max_competitors: Maximum number of competitors to find
            
        Returns:
            List[str]: List of competitor URLs
        """
        competitor_urls = set()
        
        # Method 1: Google search based on brand/industry
        try:
            search_competitors = await self.competitor_scraper.search_competitors_google(
                store_analysis.brand_name or store_analysis.store_name,
                store_analysis.website_url,
                max_results=max_competitors * 2
            )
            competitor_urls.update(search_competitors)
        except Exception as e:
            logger.warning(f"Google search for competitors failed: {e}")
        
        # Method 2: Similar stores based on products
        try:
            if store_analysis.products:
                product_keywords = [p.product_type for p in store_analysis.products[:5] if p.product_type]
                if product_keywords:
                    similar_stores = await self.competitor_scraper.find_similar_stores(
                        product_keywords,
                        store_analysis.website_url,
                        max_results=max_competitors
                    )
                    competitor_urls.update(similar_stores)
        except Exception as e:
            logger.warning(f"Similar stores search failed: {e}")
        
        # Method 3: Industry-based search
        try:
            if store_analysis.products:
                # Get industry from most common product type
                product_types = [p.product_type for p in store_analysis.products if p.product_type]
                if product_types:
                    most_common_type = max(set(product_types), key=product_types.count)
                    industry_competitors = await self.competitor_scraper.search_by_industry(
                        most_common_type,
                        store_analysis.website_url,
                        max_results=max_competitors
                    )
                    competitor_urls.update(industry_competitors)
        except Exception as e:
            logger.warning(f"Industry-based search failed: {e}")
        
        # Filter and validate URLs
        valid_competitors = []
        for url in competitor_urls:
            if len(valid_competitors) >= max_competitors:
                break
                
            # Basic URL validation
            if await self._is_valid_competitor_url(url, store_analysis.website_url):
                valid_competitors.append(url)
        
        return valid_competitors[:max_competitors]
    
    async def _analyze_single_competitor(
        self,
        store_analysis: StoreAnalysis,
        competitor_url: str,
        analysis_depth: str
    ) -> Optional[Competitor]:
        """
        Analyze a single competitor.
        
        Args:
            store_analysis: The main store analysis
            competitor_url: URL of the competitor
            analysis_depth: Depth of analysis
            
        Returns:
            Competitor: Analyzed competitor data
        """
        try:
            # Basic competitor information
            competitor_info = await self.competitor_scraper.scrape_competitor_info(competitor_url)
            
            # Create competitor record
            competitor_data = CompetitorCreate(
                competitor_name=competitor_info.get('name', 'Unknown'),
                competitor_url=competitor_url,
                industry=competitor_info.get('industry'),
                business_model=competitor_info.get('business_model'),
                target_market=competitor_info.get('target_market'),
                discovery_method='automated_search'
            )
            
            competitor = Competitor(
                store_analysis_id=store_analysis.id,
                **competitor_data.dict()
            )
            
            # Enhanced analysis based on depth
            if analysis_depth in ['detailed', 'comprehensive']:
                await self._perform_detailed_competitor_analysis(competitor, competitor_info)
            
            if analysis_depth == 'comprehensive':
                await self._perform_comprehensive_competitor_analysis(competitor, store_analysis)
            
            self.db.add(competitor)
            self.db.commit()
            self.db.refresh(competitor)
            
            return competitor
            
        except Exception as e:
            logger.error(f"Failed to analyze competitor {competitor_url}: {e}")
            return None
    
    async def _perform_detailed_competitor_analysis(
        self,
        competitor: Competitor,
        competitor_info: Dict[str, Any]
    ) -> None:
        """Perform detailed competitor analysis."""
        try:
            # Product analysis
            if competitor_info.get('products'):
                competitor.product_count = len(competitor_info['products'])
                
                # Analyze pricing
                prices = [p.get('price') for p in competitor_info['products'] if p.get('price')]
                if prices:
                    try:
                        numeric_prices = [float(p) for p in prices if isinstance(p, (int, float, str))]
                        if numeric_prices:
                            min_price = min(numeric_prices)
                            max_price = max(numeric_prices)
                            competitor.price_range = f"${min_price:.0f}-${max_price:.0f}"
                    except (ValueError, TypeError):
                        pass
            
            # Social media analysis
            social_data = competitor_info.get('social_media', {})
            if social_data:
                competitor.social_media_following = social_data
            
            # Traffic estimation (mock implementation)
            competitor.estimated_monthly_traffic = self._estimate_traffic(competitor_info)
            
        except Exception as e:
            logger.warning(f"Detailed analysis failed for {competitor.competitor_url}: {e}")
    
    async def _perform_comprehensive_competitor_analysis(
        self,
        competitor: Competitor,
        store_analysis: StoreAnalysis
    ) -> None:
        """Perform comprehensive competitor analysis using LLM."""
        try:
            # Generate competitive analysis using LLM
            competitive_insights = await self.llm_service.analyze_competitor_vs_store(
                store_analysis,
                competitor
            )
            
            competitor.unique_selling_points = competitive_insights.get('unique_selling_points')
            competitor.competitive_advantages = competitive_insights.get('advantages')
            competitor.weaknesses = competitive_insights.get('weaknesses')
            competitor.similarity_score = competitive_insights.get('similarity_score', 0.5)
            competitor.threat_level = competitive_insights.get('threat_level', 'medium')
            
        except Exception as e:
            logger.warning(f"Comprehensive analysis failed for {competitor.competitor_url}: {e}")
    
    async def _is_valid_competitor_url(self, url: str, main_store_url: str) -> bool:
        """
        Validate if a URL is a valid competitor.
        
        Args:
            url: URL to validate
            main_store_url: Main store URL to exclude
            
        Returns:
            bool: True if valid competitor
        """
        try:
            # Basic checks
            if not url or url == main_store_url:
                return False
            
            # Remove protocol and www for comparison
            clean_url = url.lower().replace('https://', '').replace('http://', '').replace('www.', '')
            clean_main = main_store_url.lower().replace('https://', '').replace('http://', '').replace('www.', '')
            
            if clean_url == clean_main:
                return False
            
            # Check if it's an e-commerce site (basic heuristics)
            if any(domain in clean_url for domain in ['amazon.com', 'ebay.com', 'alibaba.com', 'marketplace']):
                return False
            
            # Additional validation can be added here
            return True
            
        except Exception:
            return False
    
    def _estimate_traffic(self, competitor_info: Dict[str, Any]) -> str:
        """
        Estimate monthly traffic based on available indicators.
        
        Args:
            competitor_info: Competitor information
            
        Returns:
            str: Traffic estimation
        """
        # This is a simplified estimation based on available data
        # In a real implementation, you might use services like SimilarWeb API
        
        social_following = competitor_info.get('social_media', {})
        product_count = len(competitor_info.get('products', []))
        
        # Simple heuristic estimation
        total_social = 0
        for platform, count in social_following.items():
            if isinstance(count, (int, float)):
                total_social += count
        
        if total_social > 100000 or product_count > 100:
            return "50K-100K+"
        elif total_social > 10000 or product_count > 50:
            return "10K-50K"
        elif total_social > 1000 or product_count > 10:
            return "1K-10K"
        else:
            return "Under 1K"
