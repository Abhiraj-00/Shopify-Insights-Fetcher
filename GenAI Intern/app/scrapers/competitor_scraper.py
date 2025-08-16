import asyncio
import logging
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, quote_plus
from bs4 import BeautifulSoup
from app.scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class CompetitorScraper(BaseScraper):
    """Scraper for finding and analyzing competitors."""
    
    async def search_competitors_google(
        self,
        brand_name: str,
        main_store_url: str,
        max_results: int = 10
    ) -> List[str]:
        """
        Search for competitors using Google search.
        
        Args:
            brand_name: Brand name to search for competitors
            main_store_url: Main store URL to exclude from results
            max_results: Maximum number of results
            
        Returns:
            List[str]: List of competitor URLs
        """
        try:
            competitors = []
            
            # Search queries for finding competitors
            search_queries = [
                f'"{brand_name}" competitors',
                f'"{brand_name}" similar brands',
                f'"{brand_name}" alternatives',
                f'brands like "{brand_name}"'
            ]
            
            for query in search_queries:
                if len(competitors) >= max_results:
                    break
                
                # Note: In a production environment, you would use Google Custom Search API
                # For now, we'll use a mock implementation
                query_results = await self._mock_google_search(query, brand_name, main_store_url)
                competitors.extend(query_results)
            
            # Remove duplicates and limit results
            unique_competitors = list(set(competitors))
            return unique_competitors[:max_results]
            
        except Exception as e:
            logger.error(f"Failed to search competitors for {brand_name}: {e}")
            return []
    
    async def find_similar_stores(
        self,
        product_keywords: List[str],
        main_store_url: str,
        max_results: int = 5
    ) -> List[str]:
        """
        Find similar stores based on product keywords.
        
        Args:
            product_keywords: List of product keywords
            main_store_url: Main store URL to exclude
            max_results: Maximum number of results
            
        Returns:
            List[str]: List of similar store URLs
        """
        try:
            similar_stores = []
            
            for keyword in product_keywords[:3]:  # Limit to first 3 keywords
                if len(similar_stores) >= max_results:
                    break
                
                # Search for stores selling similar products
                keyword_results = await self._search_stores_by_keyword(keyword, main_store_url)
                similar_stores.extend(keyword_results)
            
            # Remove duplicates and limit results
            unique_stores = list(set(similar_stores))
            return unique_stores[:max_results]
            
        except Exception as e:
            logger.error(f"Failed to find similar stores: {e}")
            return []
    
    async def search_by_industry(
        self,
        industry: str,
        main_store_url: str,
        max_results: int = 5
    ) -> List[str]:
        """
        Search for competitors by industry.
        
        Args:
            industry: Industry/product type
            main_store_url: Main store URL to exclude
            max_results: Maximum number of results
            
        Returns:
            List[str]: List of competitor URLs
        """
        try:
            # Industry-specific search
            industry_queries = [
                f'best {industry} brands online',
                f'top {industry} stores',
                f'{industry} online retailers',
                f'buy {industry} online'
            ]
            
            competitors = []
            for query in industry_queries:
                if len(competitors) >= max_results:
                    break
                
                query_results = await self._mock_google_search(query, industry, main_store_url)
                competitors.extend(query_results)
            
            unique_competitors = list(set(competitors))
            return unique_competitors[:max_results]
            
        except Exception as e:
            logger.error(f"Failed to search by industry {industry}: {e}")
            return []
    
    async def scrape_competitor_info(self, competitor_url: str) -> Dict[str, Any]:
        """
        Scrape basic information about a competitor.
        
        Args:
            competitor_url: Competitor URL to analyze
            
        Returns:
            Dict[str, Any]: Competitor information
        """
        try:
            content = await self.get_page(competitor_url)
            if not content:
                return {}
            
            soup = self.parse_html(content)
            competitor_info = {}
            
            # Extract basic information
            competitor_info['name'] = self._extract_brand_name(soup, competitor_url)
            competitor_info['description'] = self._extract_description(soup)
            competitor_info['industry'] = self._detect_industry(soup)
            competitor_info['business_model'] = self._detect_business_model(soup)
            
            # Extract products if available (for Shopify stores)
            if await self._is_shopify_store(competitor_url):
                competitor_info['products'] = await self._scrape_competitor_products(competitor_url)
            else:
                competitor_info['products'] = self._extract_products_from_page(soup, competitor_url)
            
            # Extract social media
            competitor_info['social_media'] = self._extract_social_following(soup)
            
            # Extract contact information
            competitor_info['contact_info'] = self._extract_basic_contact(soup)
            
            return competitor_info
            
        except Exception as e:
            logger.error(f"Failed to scrape competitor info from {competitor_url}: {e}")
            return {}
    
    async def _mock_google_search(
        self,
        query: str,
        brand_name: str,
        exclude_url: str
    ) -> List[str]:
        """
        Mock Google search implementation.
        In production, use Google Custom Search API.
        """
        # This is a simplified mock implementation
        # In a real application, you would use Google Custom Search API or similar
        
        mock_results = []
        
        # Some example competitor domains for demonstration
        # In production, these would come from actual search results
        sample_domains = [
            'example-competitor1.com',
            'example-competitor2.com',
            'sample-brand.com',
            'demo-store.com',
            'test-competitor.com'
        ]
        
        # Filter out the main store domain
        exclude_domain = self.get_domain(exclude_url)
        
        for domain in sample_domains:
            if domain != exclude_domain:
                mock_results.append(f'https://{domain}')
        
        return mock_results[:3]  # Return top 3 results
    
    async def _search_stores_by_keyword(self, keyword: str, exclude_url: str) -> List[str]:
        """Search for stores by product keyword."""
        # Mock implementation - in production, use actual search APIs
        return await self._mock_google_search(f'{keyword} online store', keyword, exclude_url)
    
    async def _is_shopify_store(self, url: str) -> bool:
        """Check if competitor is a Shopify store."""
        try:
            # Check for products.json endpoint
            products_url = urljoin(url, '/products.json')
            data = await self.get_json(products_url)
            return bool(data and 'products' in data)
        except Exception:
            return False
    
    async def _scrape_competitor_products(self, url: str) -> List[Dict[str, Any]]:
        """Scrape products from competitor Shopify store."""
        try:
            products_url = urljoin(url, '/products.json?limit=50')
            data = await self.get_json(products_url)
            
            if data and 'products' in data:
                return data['products']
            
            return []
            
        except Exception as e:
            logger.warning(f"Failed to scrape products from {url}: {e}")
            return []
    
    def _extract_products_from_page(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, Any]]:
        """Extract product information from non-Shopify pages."""
        products = []
        
        # Look for product-like elements
        product_selectors = [
            '.product',
            '.item',
            '[class*="product"]',
            '[data-product]'
        ]
        
        for selector in product_selectors:
            product_elements = soup.select(selector)
            
            for element in product_elements[:10]:  # Limit to 10 products
                try:
                    product_info = {}
                    
                    # Extract title
                    title_elem = element.find(['h1', 'h2', 'h3', 'h4', '.title', '.name'])
                    if title_elem:
                        product_info['title'] = self.clean_text(title_elem.get_text())
                    
                    # Extract price
                    price_elem = element.find(['.price', '.cost', '[class*="price"]'])
                    if price_elem:
                        price_text = price_elem.get_text()
                        price = self._extract_price_from_text(price_text)
                        if price:
                            product_info['price'] = price
                    
                    # Extract image
                    img_elem = element.find('img')
                    if img_elem:
                        src = img_elem.get('src') or img_elem.get('data-src')
                        if src:
                            product_info['image'] = urljoin(base_url, src)
                    
                    if product_info.get('title'):
                        products.append(product_info)
                        
                except Exception:
                    continue
        
        return products
    
    def _extract_brand_name(self, soup: BeautifulSoup, url: str) -> str:
        """Extract brand name from page."""
        # Try multiple methods to get brand name
        
        # Method 1: Title tag
        title = soup.find('title')
        if title:
            title_text = title.get_text()
            # Remove common suffixes
            for suffix in [' - Online Store', ' | Official Site', ' Store', ' Shop']:
                if suffix in title_text:
                    return title_text.split(suffix)[0].strip()
            
            # Use first part of title
            parts = title_text.split(' - ')
            if parts:
                return parts[0].strip()
        
        # Method 2: Logo alt text
        logo = soup.find('img', {'alt': True})
        if logo and 'logo' in logo.get('alt', '').lower():
            return logo.get('alt')
        
        # Method 3: Header text
        header = soup.find(['h1', '.logo', '.brand', '.site-title'])
        if header:
            return self.clean_text(header.get_text())
        
        # Method 4: Use domain name
        domain = self.get_domain(url)
        if domain:
            return domain.replace('www.', '').replace('.com', '').replace('.', ' ').title()
        
        return 'Unknown Brand'
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract brand description."""
        # Check meta description
        meta_desc = soup.find('meta', {'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '')
        
        # Check first paragraph
        first_p = soup.find('p')
        if first_p:
            text = self.clean_text(first_p.get_text())
            if len(text) > 50:  # Minimum description length
                return text
        
        return ''
    
    def _detect_industry(self, soup: BeautifulSoup) -> str:
        """Detect industry based on page content."""
        page_text = soup.get_text().lower()
        
        # Industry keywords mapping
        industry_keywords = {
            'fashion': ['clothing', 'fashion', 'apparel', 'dress', 'shirt', 'pants'],
            'beauty': ['beauty', 'cosmetics', 'makeup', 'skincare', 'fragrance'],
            'electronics': ['electronics', 'gadgets', 'phone', 'computer', 'tech'],
            'home': ['home', 'furniture', 'decor', 'kitchen', 'bedroom'],
            'jewelry': ['jewelry', 'rings', 'necklace', 'earrings', 'watches'],
            'sports': ['sports', 'fitness', 'athletic', 'workout', 'exercise'],
            'food': ['food', 'gourmet', 'snacks', 'organic', 'nutrition']
        }
        
        for industry, keywords in industry_keywords.items():
            if any(keyword in page_text for keyword in keywords):
                return industry
        
        return 'general'
    
    def _detect_business_model(self, soup: BeautifulSoup) -> str:
        """Detect business model."""
        page_text = soup.get_text().lower()
        
        if 'wholesale' in page_text or 'bulk' in page_text:
            return 'wholesale'
        elif 'subscription' in page_text or 'monthly' in page_text:
            return 'subscription'
        elif 'marketplace' in page_text or 'vendors' in page_text:
            return 'marketplace'
        else:
            return 'retail'
    
    def _extract_social_following(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract social media following information."""
        social_data = {}
        
        # Look for social media links
        social_links = self.extract_social_links(soup)
        
        for link in social_links:
            platform = link.get('platform')
            url = link.get('url')
            
            if platform and url:
                # In a real implementation, you might use APIs to get follower counts
                # For now, we'll just store the URL
                social_data[platform] = url
        
        return social_data
    
    def _extract_basic_contact(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract basic contact information."""
        contact_info = {
            'emails': [],
            'phones': []
        }
        
        page_text = soup.get_text()
        
        # Extract emails and phones
        contact_info['emails'] = self.extract_emails(page_text)
        contact_info['phones'] = self.extract_phone_numbers(page_text)
        
        return contact_info
    
    def _extract_price_from_text(self, text: str) -> Optional[float]:
        """Extract price from text string."""
        import re
        
        # Remove currency symbols and clean text
        clean_text = re.sub(r'[^\d.,]', '', text)
        
        try:
            # Try to extract numeric value
            price_match = re.search(r'(\d+(?:[.,]\d{2})?)', clean_text)
            if price_match:
                price_str = price_match.group(1).replace(',', '.')
                return float(price_str)
        except (ValueError, AttributeError):
            pass
        
        return None
