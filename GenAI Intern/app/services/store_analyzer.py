import asyncio
import json
import logging
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from app.models import StoreAnalysis, Product, SocialMedia, ContactInfo, Policy, FAQ
from app.schemas import StoreAnalysisCreate, StoreAnalysisUpdate
from app.scrapers import ShopifyScraper
from app.services.llm_service import LLMService
from app.services.data_processor import DataProcessorService

logger = logging.getLogger(__name__)


class StoreAnalyzerService:
    """Service for analyzing Shopify stores."""
    
    def __init__(self, db: Session):
        self.db = db
        self.scraper = ShopifyScraper()
        self.llm_service = LLMService()
        self.data_processor = DataProcessorService()
    
    async def analyze_store(self, website_url: str, deep_analysis: bool = True) -> StoreAnalysis:
        """
        Analyze a Shopify store and extract insights.
        
        Args:
            website_url: The store URL to analyze
            deep_analysis: Whether to perform deep content analysis
            
        Returns:
            StoreAnalysis: The completed analysis
        """
        logger.info(f"Starting analysis for store: {website_url}")
        
        # Create initial analysis record
        analysis_data = StoreAnalysisCreate(
            website_url=website_url,
            analysis_status="pending"
        )
        
        analysis = StoreAnalysis(**analysis_data.dict())
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        
        try:
            # Step 1: Basic store detection and validation
            await self._validate_shopify_store(analysis)
            
            # Step 2: Scrape basic store information
            store_data = await self.scraper.scrape_store_info(website_url)
            await self._update_basic_info(analysis, store_data)
            
            # Step 3: Extract products catalog
            products_data = await self.scraper.scrape_products(website_url)
            await self._process_products(analysis, products_data)
            
            # Step 4: Extract hero products from homepage
            hero_products = await self.scraper.scrape_hero_products(website_url)
            await self._process_hero_products(analysis, hero_products)
            
            # Step 5: Extract policies
            policies_data = await self.scraper.scrape_policies(website_url)
            await self._process_policies(analysis, policies_data)
            
            # Step 6: Extract FAQs
            faqs_data = await self.scraper.scrape_faqs(website_url)
            await self._process_faqs(analysis, faqs_data)
            
            # Step 7: Extract social media links
            social_data = await self.scraper.scrape_social_media(website_url)
            await self._process_social_media(analysis, social_data)
            
            # Step 8: Extract contact information
            contact_data = await self.scraper.scrape_contact_info(website_url)
            await self._process_contact_info(analysis, contact_data)
            
            # Step 9: Deep analysis with LLM (if enabled)
            if deep_analysis:
                await self._perform_deep_analysis(analysis)
            
            # Step 10: Update analysis status
            await self._finalize_analysis(analysis)
            
            logger.info(f"Analysis completed for store: {website_url}")
            return analysis
            
        except Exception as e:
            logger.error(f"Analysis failed for {website_url}: {str(e)}")
            analysis.analysis_status = "failed"
            analysis.error_message = str(e)
            self.db.commit()
            raise
    
    async def _validate_shopify_store(self, analysis: StoreAnalysis) -> None:
        """Validate if the URL is a Shopify store."""
        try:
            is_shopify = await self.scraper.is_shopify_store(analysis.website_url)
            analysis.is_shopify_store = is_shopify
            
            if is_shopify:
                theme_info = await self.scraper.get_shopify_theme(analysis.website_url)
                analysis.shopify_theme = theme_info.get('theme_name')
            
            self.db.commit()
        except Exception as e:
            logger.warning(f"Failed to validate Shopify store: {e}")
    
    async def _update_basic_info(self, analysis: StoreAnalysis, store_data: Dict[str, Any]) -> None:
        """Update basic store information."""
        update_data = StoreAnalysisUpdate(
            store_name=store_data.get('store_name'),
            brand_name=store_data.get('brand_name'),
            brand_description=store_data.get('brand_description'),
            about_section=store_data.get('about_section'),
            currency=store_data.get('currency'),
            country=store_data.get('country'),
            order_tracking_url=store_data.get('order_tracking_url'),
            contact_us_url=store_data.get('contact_us_url'),
            blog_url=store_data.get('blog_url'),
            raw_data=store_data
        )
        
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(analysis, key, value)
        
        self.db.commit()
    
    async def _process_products(self, analysis: StoreAnalysis, products_data: List[Dict[str, Any]]) -> None:
        """Process and store product catalog."""
        for product_data in products_data:
            try:
                product = Product(
                    store_analysis_id=analysis.id,
                    product_id=product_data.get('id'),
                    handle=product_data.get('handle'),
                    title=product_data.get('title'),
                    description=product_data.get('body_html'),
                    vendor=product_data.get('vendor'),
                    product_type=product_data.get('product_type'),
                    tags=product_data.get('tags', []),
                    price=self._get_product_price(product_data),
                    compare_at_price=self._get_compare_price(product_data),
                    currency=analysis.currency,
                    available=product_data.get('available', True),
                    featured_image=self._get_featured_image(product_data),
                    images=self._get_product_images(product_data),
                    variants=self._get_product_variants(product_data),
                    options=self._get_product_options(product_data),
                    product_url=f"{analysis.website_url}/products/{product_data.get('handle')}"
                )
                
                self.db.add(product)
            except Exception as e:
                logger.warning(f"Failed to process product {product_data.get('title', 'Unknown')}: {e}")
        
        analysis.total_products = len(products_data)
        self.db.commit()
    
    async def _process_hero_products(self, analysis: StoreAnalysis, hero_products: List[Dict[str, Any]]) -> None:
        """Process hero products from homepage."""
        hero_count = 0
        
        for hero_product in hero_products:
            # Find matching product and mark as hero
            product = self.db.query(Product).filter(
                Product.store_analysis_id == analysis.id,
                Product.handle == hero_product.get('handle')
            ).first()
            
            if product:
                product.is_hero_product = True
                hero_count += 1
        
        analysis.hero_products_count = hero_count
        self.db.commit()
    
    async def _process_policies(self, analysis: StoreAnalysis, policies_data: List[Dict[str, Any]]) -> None:
        """Process store policies."""
        for policy_data in policies_data:
            try:
                # Use LLM to extract key points
                key_points = await self.llm_service.extract_policy_key_points(
                    policy_data.get('content', ''),
                    policy_data.get('policy_type', '')
                )
                
                policy = Policy(
                    store_analysis_id=analysis.id,
                    policy_type=policy_data.get('policy_type'),
                    title=policy_data.get('title'),
                    content=policy_data.get('content'),
                    url=policy_data.get('url'),
                    key_points=key_points,
                    last_updated=policy_data.get('last_updated')
                )
                
                self.db.add(policy)
            except Exception as e:
                logger.warning(f"Failed to process policy {policy_data.get('policy_type', 'Unknown')}: {e}")
        
        self.db.commit()
    
    async def _process_faqs(self, analysis: StoreAnalysis, faqs_data: List[Dict[str, Any]]) -> None:
        """Process FAQs."""
        for faq_data in faqs_data:
            try:
                # Use LLM to categorize FAQ
                category = await self.llm_service.categorize_faq(
                    faq_data.get('question', ''),
                    faq_data.get('answer', '')
                )
                
                faq = FAQ(
                    store_analysis_id=analysis.id,
                    question=faq_data.get('question'),
                    answer=faq_data.get('answer'),
                    category=category,
                    source_url=faq_data.get('source_url'),
                    source_section=faq_data.get('source_section'),
                    display_order=faq_data.get('display_order')
                )
                
                self.db.add(faq)
            except Exception as e:
                logger.warning(f"Failed to process FAQ: {e}")
        
        self.db.commit()
    
    async def _process_social_media(self, analysis: StoreAnalysis, social_data: List[Dict[str, Any]]) -> None:
        """Process social media links."""
        for social_item in social_data:
            try:
                social_media = SocialMedia(
                    store_analysis_id=analysis.id,
                    platform=social_item.get('platform'),
                    handle=social_item.get('handle'),
                    url=social_item.get('url'),
                    followers_count=social_item.get('followers_count'),
                    verification_status=social_item.get('verification_status')
                )
                
                self.db.add(social_media)
            except Exception as e:
                logger.warning(f"Failed to process social media {social_item.get('platform', 'Unknown')}: {e}")
        
        self.db.commit()
    
    async def _process_contact_info(self, analysis: StoreAnalysis, contact_data: List[Dict[str, Any]]) -> None:
        """Process contact information."""
        for contact_item in contact_data:
            try:
                contact_info = ContactInfo(
                    store_analysis_id=analysis.id,
                    contact_type=contact_item.get('contact_type'),
                    value=contact_item.get('value'),
                    label=contact_item.get('label'),
                    is_primary=contact_item.get('is_primary'),
                    availability=contact_item.get('availability'),
                    address_data=contact_item.get('address_data')
                )
                
                self.db.add(contact_info)
            except Exception as e:
                logger.warning(f"Failed to process contact info {contact_item.get('contact_type', 'Unknown')}: {e}")
        
        self.db.commit()
    
    async def _perform_deep_analysis(self, analysis: StoreAnalysis) -> None:
        """Perform deep analysis using LLM."""
        try:
            # Generate brand insights
            brand_insights = await self.llm_service.generate_brand_insights(analysis)
            
            # Update analysis with insights
            current_raw_data = analysis.raw_data or {}
            current_raw_data['llm_insights'] = brand_insights
            analysis.raw_data = current_raw_data
            
            self.db.commit()
        except Exception as e:
            logger.warning(f"Deep analysis failed: {e}")
    
    async def _finalize_analysis(self, analysis: StoreAnalysis) -> None:
        """Finalize the analysis."""
        analysis.analysis_status = "completed"
        self.db.commit()
    
    def _get_product_price(self, product_data: Dict[str, Any]) -> Optional[float]:
        """Extract product price from variants."""
        variants = product_data.get('variants', [])
        if variants:
            try:
                return float(variants[0].get('price', 0))
            except (ValueError, TypeError):
                pass
        return None
    
    def _get_compare_price(self, product_data: Dict[str, Any]) -> Optional[float]:
        """Extract compare at price from variants."""
        variants = product_data.get('variants', [])
        if variants:
            try:
                compare_price = variants[0].get('compare_at_price')
                return float(compare_price) if compare_price else None
            except (ValueError, TypeError):
                pass
        return None
    
    def _get_featured_image(self, product_data: Dict[str, Any]) -> Optional[str]:
        """Get featured image URL."""
        featured_image = product_data.get('featured_image')
        if featured_image:
            # If it's a dict with 'src' key, extract the URL
            if isinstance(featured_image, dict):
                return featured_image.get('src')
            # If it's already a URL string
            return str(featured_image)
        
        images = product_data.get('images', [])
        if images:
            # Extract URL from first image
            first_image = images[0]
            if isinstance(first_image, dict):
                return first_image.get('src')
            return str(first_image)
        return None
    
    def _get_product_images(self, product_data: Dict[str, Any]) -> List[str]:
        """Get all product image URLs."""
        images = product_data.get('images', [])
        image_urls = []
        for image in images:
            if isinstance(image, dict):
                url = image.get('src')
                if url:
                    image_urls.append(url)
            else:
                image_urls.append(str(image))
        return image_urls

    def _get_product_variants(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get product variants as JSON serializable data."""
        variants = product_data.get('variants', [])
        if not variants:
            return {}
        
        # Ensure variants data is JSON serializable
        serializable_variants = []
        for variant in variants:
            if isinstance(variant, dict):
                # Keep only essential variant data that's JSON serializable
                clean_variant = {
                    'id': variant.get('id'),
                    'title': variant.get('title'),
                    'price': variant.get('price'),
                    'sku': variant.get('sku'),
                    'available': variant.get('available', True),
                    'option1': variant.get('option1'),
                    'option2': variant.get('option2'),
                    'option3': variant.get('option3'),
                    'weight': variant.get('weight'),
                    'weight_unit': variant.get('weight_unit')
                }
                serializable_variants.append(clean_variant)
        
        return {'variants': serializable_variants}
    
    def _get_product_options(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get product options as JSON serializable data."""
        options = product_data.get('options', [])
        if not options:
            return {}
        
        # Ensure options data is JSON serializable
        serializable_options = []
        for option in options:
            if isinstance(option, dict):
                clean_option = {
                    'name': option.get('name'),
                    'position': option.get('position'),
                    'values': option.get('values', [])
                }
                serializable_options.append(clean_option)
        
        return {'options': serializable_options}
