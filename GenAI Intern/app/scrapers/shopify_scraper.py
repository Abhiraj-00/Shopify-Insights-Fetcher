import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from app.scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class ShopifyScraper(BaseScraper):
    """Specialized scraper for Shopify stores."""
    
    async def is_shopify_store(self, url: str) -> bool:
        """
        Check if a URL is a Shopify store.
        
        Args:
            url: URL to check
            
        Returns:
            bool: True if it's a Shopify store
        """
        try:
            # Method 1: Check for Shopify-specific endpoints
            products_url = urljoin(url, '/products.json')
            products_data = await self.get_json(products_url)
            
            if products_data and 'products' in products_data:
                return True
            
            # Method 2: Check page source for Shopify indicators
            content = await self.get_page(url)
            if content:
                soup = self.parse_html(content)
                
                # Check for Shopify indicators
                shopify_indicators = [
                    'shopify',
                    'cdn.shopify.com',
                    'Shopify.theme',
                    'Shopify.shop',
                    'shopify-features'
                ]
                
                page_text = content.lower()
                for indicator in shopify_indicators:
                    if indicator.lower() in page_text:
                        return True
                
                # Check meta tags
                meta_generator = soup.find('meta', {'name': 'generator'})
                if meta_generator and 'shopify' in meta_generator.get('content', '').lower():
                    return True
            
            return False
            
        except Exception as e:
            logger.warning(f"Failed to check if {url} is Shopify store: {e}")
            return False
    
    async def get_shopify_theme(self, url: str) -> Dict[str, Any]:
        """
        Get Shopify theme information.
        
        Args:
            url: Store URL
            
        Returns:
            Dict[str, Any]: Theme information
        """
        try:
            content = await self.get_page(url)
            if not content:
                return {}
            
            soup = self.parse_html(content)
            theme_info = {}
            
            # Look for theme information in various places
            
            # Check for theme name in CSS links
            css_links = soup.find_all('link', {'rel': 'stylesheet'})
            for link in css_links:
                href = link.get('href', '')
                if 'assets/theme' in href or 'themes/' in href:
                    # Try to extract theme name from URL
                    parts = href.split('/')
                    for part in parts:
                        if 'theme' in part.lower():
                            theme_info['theme_name'] = part
                            break
            
            # Check JavaScript for theme information
            scripts = soup.find_all('script')
            for script in scripts:
                script_content = script.string or ''
                if 'Shopify.theme' in script_content:
                    # Try to extract theme info from JS
                    import re
                    theme_match = re.search(r'Shopify\.theme\s*=\s*{([^}]*)}', script_content)
                    if theme_match:
                        try:
                            # Basic parsing of theme object
                            theme_data = theme_match.group(1)
                            if 'name' in theme_data:
                                name_match = re.search(r'"name"\s*:\s*"([^"]*)"', theme_data)
                                if name_match:
                                    theme_info['theme_name'] = name_match.group(1)
                        except Exception:
                            pass
            
            return theme_info
            
        except Exception as e:
            logger.warning(f"Failed to get theme info for {url}: {e}")
            return {}
    
    async def scrape_products(self, url: str, limit: int = None) -> List[Dict[str, Any]]:
        """
        Scrape product catalog from Shopify store.
        
        Args:
            url: Store URL
            limit: Maximum number of products to fetch
            
        Returns:
            List[Dict[str, Any]]: Product data
        """
        try:
            products = []
            page = 1
            per_page = 250  # Shopify limit
            
            while True:
                # Fetch products page
                products_url = urljoin(url, f'/products.json?limit={per_page}&page={page}')
                data = await self.get_json(products_url)
                
                if not data or 'products' not in data or not data['products']:
                    break
                
                page_products = data['products']
                products.extend(page_products)
                
                logger.info(f"Fetched {len(page_products)} products from page {page}")
                
                # Check if we've reached the limit
                if limit and len(products) >= limit:
                    products = products[:limit]
                    break
                
                # If we got less than per_page products, we're done
                if len(page_products) < per_page:
                    break
                
                page += 1
                
                # Add a small delay to be respectful
                await asyncio.sleep(0.5)
            
            logger.info(f"Total products fetched: {len(products)}")
            return products
            
        except Exception as e:
            logger.error(f"Failed to scrape products from {url}: {e}")
            return []
    
    async def scrape_hero_products(self, url: str) -> List[Dict[str, Any]]:
        """
        Scrape hero/featured products from homepage.
        
        Args:
            url: Store URL
            
        Returns:
            List[Dict[str, Any]]: Hero product data
        """
        try:
            content = await self.get_page(url)
            if not content:
                return []
            
            soup = self.parse_html(content)
            hero_products = []
            
            # Look for product links on homepage
            product_selectors = [
                'a[href*="/products/"]',
                '.product-item a',
                '.featured-product a',
                '.product-card a',
                '.hero-product a'
            ]
            
            product_links = set()
            for selector in product_selectors:
                links = soup.select(selector)
                for link in links:
                    href = link.get('href')
                    if href and '/products/' in href:
                        product_links.add(href)
            
            # Extract product handles from links
            for link in product_links:
                try:
                    # Extract product handle from URL
                    parts = link.split('/products/')
                    if len(parts) > 1:
                        handle = parts[1].split('?')[0].split('#')[0]
                        if handle:
                            hero_products.append({'handle': handle, 'url': urljoin(url, link)})
                except Exception:
                    continue
            
            logger.info(f"Found {len(hero_products)} hero products")
            return hero_products
            
        except Exception as e:
            logger.error(f"Failed to scrape hero products from {url}: {e}")
            return []
    
    async def scrape_store_info(self, url: str) -> Dict[str, Any]:
        """
        Scrape basic store information.
        
        Args:
            url: Store URL
            
        Returns:
            Dict[str, Any]: Store information
        """
        try:
            content = await self.get_page(url)
            if not content:
                return {}
            
            soup = self.parse_html(content)
            store_info = {}
            
            # Extract title
            title_tag = soup.find('title')
            if title_tag:
                store_info['store_name'] = self.clean_text(title_tag.get_text())
            
            # Extract meta description
            meta_desc = soup.find('meta', {'name': 'description'})
            if meta_desc:
                store_info['brand_description'] = meta_desc.get('content', '')
            
            # Look for about section
            about_selectors = [
                '.about',
                '.about-us',
                '.brand-story',
                '.our-story',
                '[class*="about"]',
                '[class*="story"]'
            ]
            
            for selector in about_selectors:
                about_section = soup.select_one(selector)
                if about_section:
                    store_info['about_section'] = self.clean_text(about_section.get_text())
                    break
            
            # Look for important links
            links = self.extract_links(soup, url)
            
            for link in links:
                text = link['text'].lower()
                href = link['href']
                
                if 'track' in text and 'order' in text:
                    store_info['order_tracking_url'] = href
                elif 'contact' in text:
                    store_info['contact_us_url'] = href
                elif 'blog' in text:
                    store_info['blog_url'] = href
            
            # Try to detect currency and country
            page_text = content.lower()
            
            # Currency detection
            currency_indicators = {
                '$': 'USD',
                '€': 'EUR',
                '£': 'GBP',
                '₹': 'INR',
                'cad': 'CAD',
                'aud': 'AUD'
            }
            
            for indicator, currency in currency_indicators.items():
                if indicator in page_text:
                    store_info['currency'] = currency
                    break
            
            return store_info
            
        except Exception as e:
            logger.error(f"Failed to scrape store info from {url}: {e}")
            return {}
    
    async def scrape_policies(self, url: str) -> List[Dict[str, Any]]:
        """
        Scrape store policies.
        
        Args:
            url: Store URL
            
        Returns:
            List[Dict[str, Any]]: Policy data
        """
        try:
            policies = []
            
            # Common policy page paths
            policy_paths = {
                'privacy': ['/pages/privacy-policy', '/privacy-policy', '/privacy'],
                'return': ['/pages/return-policy', '/return-policy', '/returns'],
                'refund': ['/pages/refund-policy', '/refund-policy', '/refunds'],
                'shipping': ['/pages/shipping-policy', '/shipping-policy', '/shipping'],
                'terms': ['/pages/terms-of-service', '/terms-of-service', '/terms']
            }
            
            for policy_type, paths in policy_paths.items():
                for path in paths:
                    policy_url = urljoin(url, path)
                    content = await self.get_page(policy_url)
                    
                    if content:
                        soup = self.parse_html(content)
                        
                        # Extract policy content
                        title = soup.find('title')
                        title_text = title.get_text() if title else policy_type.title() + ' Policy'
                        
                        # Look for main content
                        content_selectors = [
                            '.policy-content',
                            '.page-content',
                            '.main-content',
                            'main',
                            '.content',
                            'article'
                        ]
                        
                        policy_content = ''
                        for selector in content_selectors:
                            content_elem = soup.select_one(selector)
                            if content_elem:
                                policy_content = self.clean_text(content_elem.get_text())
                                break
                        
                        if not policy_content:
                            # Fallback to body content
                            body = soup.find('body')
                            if body:
                                policy_content = self.clean_text(body.get_text())
                        
                        if policy_content and len(policy_content) > 100:  # Minimum content length
                            policies.append({
                                'policy_type': policy_type,
                                'title': self.clean_text(title_text),
                                'content': policy_content,
                                'url': policy_url
                            })
                            logger.info(f"Found {policy_type} policy")
                            break  # Found policy, move to next type
            
            return policies
            
        except Exception as e:
            logger.error(f"Failed to scrape policies from {url}: {e}")
            return []
    
    async def scrape_faqs(self, url: str) -> List[Dict[str, Any]]:
        """
        Scrape FAQs from the store.
        
        Args:
            url: Store URL
            
        Returns:
            List[Dict[str, Any]]: FAQ data
        """
        try:
            faqs = []
            
            # Common FAQ page paths
            faq_paths = [
                '/pages/faq',
                '/pages/frequently-asked-questions',
                '/faq',
                '/help',
                '/support'
            ]
            
            for path in faq_paths:
                faq_url = urljoin(url, path)
                content = await self.get_page(faq_url)
                
                if content:
                    soup = self.parse_html(content)
                    page_faqs = self._extract_faqs_from_page(soup, faq_url)
                    faqs.extend(page_faqs)
                    
                    if page_faqs:
                        logger.info(f"Found {len(page_faqs)} FAQs on {path}")
                        break  # Found FAQs, don't check other paths
            
            # Also check homepage for FAQ sections
            if not faqs:
                content = await self.get_page(url)
                if content:
                    soup = self.parse_html(content)
                    homepage_faqs = self._extract_faqs_from_page(soup, url)
                    faqs.extend(homepage_faqs)
            
            return faqs
            
        except Exception as e:
            logger.error(f"Failed to scrape FAQs from {url}: {e}")
            return []
    
    def _extract_faqs_from_page(self, soup: BeautifulSoup, source_url: str) -> List[Dict[str, Any]]:
        """Extract FAQs from a parsed page."""
        faqs = []
        
        # Method 1: Look for structured FAQ sections
        faq_selectors = [
            '.faq-item',
            '.faq-question',
            '.accordion-item',
            '.qa-item',
            '[class*="faq"]',
            '[class*="question"]'
        ]
        
        for selector in faq_selectors:
            faq_items = soup.select(selector)
            for item in faq_items:
                question = self._extract_question(item)
                answer = self._extract_answer(item)
                
                if question and answer:
                    faqs.append({
                        'question': question,
                        'answer': answer,
                        'source_url': source_url,
                        'source_section': 'FAQ Page'
                    })
        
        # Method 2: Look for heading + paragraph patterns
        if not faqs:
            headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            
            for heading in headings:
                heading_text = self.clean_text(heading.get_text())
                
                # Check if heading looks like a question
                if self._is_question(heading_text):
                    # Look for answer in next siblings
                    answer_text = ''
                    next_elem = heading.find_next_sibling()
                    
                    while next_elem and next_elem.name in ['p', 'div', 'span']:
                        answer_text += ' ' + self.clean_text(next_elem.get_text())
                        next_elem = next_elem.find_next_sibling()
                        
                        # Stop if we hit another heading
                        if next_elem and next_elem.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                            break
                    
                    if answer_text.strip():
                        faqs.append({
                            'question': heading_text,
                            'answer': answer_text.strip(),
                            'source_url': source_url,
                            'source_section': 'FAQ Section'
                        })
        
        return faqs
    
    def _extract_question(self, item) -> str:
        """Extract question from FAQ item."""
        question_selectors = [
            '.question',
            '.faq-question',
            '.accordion-title',
            'h3', 'h4', 'h5', 'h6',
            '[class*="question"]',
            '[class*="title"]'
        ]
        
        for selector in question_selectors:
            question_elem = item.select_one(selector)
            if question_elem:
                text = self.clean_text(question_elem.get_text())
                if text:
                    return text
        
        return ''
    
    def _extract_answer(self, item) -> str:
        """Extract answer from FAQ item."""
        answer_selectors = [
            '.answer',
            '.faq-answer',
            '.accordion-content',
            'p',
            '[class*="answer"]',
            '[class*="content"]'
        ]
        
        for selector in answer_selectors:
            answer_elem = item.select_one(selector)
            if answer_elem:
                text = self.clean_text(answer_elem.get_text())
                if text and len(text) > 10:  # Minimum answer length
                    return text
        
        return ''
    
    def _is_question(self, text: str) -> bool:
        """Check if text looks like a question."""
        if not text:
            return False
        
        text = text.strip()
        
        # Check for question marks
        if text.endswith('?'):
            return True
        
        # Check for question words
        question_words = ['what', 'when', 'where', 'why', 'how', 'who', 'which', 'do', 'does', 'can', 'will', 'is', 'are']
        first_word = text.split()[0].lower() if text.split() else ''
        
        return first_word in question_words
    
    async def scrape_social_media(self, url: str) -> List[Dict[str, Any]]:
        """
        Scrape social media links.
        
        Args:
            url: Store URL
            
        Returns:
            List[Dict[str, Any]]: Social media data
        """
        try:
            content = await self.get_page(url)
            if not content:
                return []
            
            soup = self.parse_html(content)
            social_links = self.extract_social_links(soup)
            
            # Process and clean social media data
            processed_social = []
            for link in social_links:
                try:
                    social_data = {
                        'platform': link['platform'],
                        'url': link['url'],
                        'handle': self._extract_social_handle(link['url'], link['platform'])
                    }
                    processed_social.append(social_data)
                except Exception as e:
                    logger.warning(f"Failed to process social link {link.get('url', '')}: {e}")
                    continue
            
            logger.info(f"Found {len(processed_social)} social media links")
            return processed_social
            
        except Exception as e:
            logger.error(f"Failed to scrape social media from {url}: {e}")
            return []
    
    def _extract_social_handle(self, url: str, platform: str) -> Optional[str]:
        """Extract social media handle from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            path_parts = [p for p in parsed.path.split('/') if p]
            
            if path_parts:
                handle = path_parts[0]
                # Remove common path prefixes
                if handle.lower() in ['user', 'profile', 'channel', 'page']:
                    handle = path_parts[1] if len(path_parts) > 1 else handle
                
                return f"@{handle}" if not handle.startswith('@') else handle
        except Exception:
            pass
        
        return None
    
    async def scrape_contact_info(self, url: str) -> List[Dict[str, Any]]:
        """
        Scrape contact information.
        
        Args:
            url: Store URL
            
        Returns:
            List[Dict[str, Any]]: Contact information data
        """
        try:
            contact_info = []
            
            # Check multiple pages for contact info
            contact_pages = [
                url,  # Homepage
                urljoin(url, '/pages/contact'),
                urljoin(url, '/contact'),
                urljoin(url, '/pages/about'),
                urljoin(url, '/about')
            ]
            
            for page_url in contact_pages:
                content = await self.get_page(page_url)
                if content:
                    soup = self.parse_html(content)
                    page_contacts = self._extract_contact_from_page(soup)
                    contact_info.extend(page_contacts)
            
            # Remove duplicates
            unique_contacts = []
            seen_values = set()
            
            for contact in contact_info:
                value = contact.get('value', '').lower().strip()
                if value and value not in seen_values:
                    seen_values.add(value)
                    unique_contacts.append(contact)
            
            logger.info(f"Found {len(unique_contacts)} unique contact methods")
            return unique_contacts
            
        except Exception as e:
            logger.error(f"Failed to scrape contact info from {url}: {e}")
            return []
    
    def _extract_contact_from_page(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract contact information from a page."""
        contacts = []
        
        # Get page text
        page_text = soup.get_text()
        
        # Extract emails
        emails = self.extract_emails(page_text)
        for email in emails:
            contacts.append({
                'contact_type': 'email',
                'value': email,
                'label': 'Email'
            })
        
        # Extract phone numbers
        phones = self.extract_phone_numbers(page_text)
        for phone in phones:
            contacts.append({
                'contact_type': 'phone',
                'value': phone,
                'label': 'Phone'
            })
        
        # Look for structured contact information
        contact_selectors = [
            '.contact-info',
            '.contact-details',
            '.footer-contact',
            '[class*="contact"]'
        ]
        
        for selector in contact_selectors:
            contact_sections = soup.select(selector)
            for section in contact_sections:
                section_text = section.get_text()
                
                # Extract emails and phones from this section
                section_emails = self.extract_emails(section_text)
                section_phones = self.extract_phone_numbers(section_text)
                
                for email in section_emails:
                    contacts.append({
                        'contact_type': 'email',
                        'value': email,
                        'label': 'Customer Service'
                    })
                
                for phone in section_phones:
                    contacts.append({
                        'contact_type': 'phone',
                        'value': phone,
                        'label': 'Customer Service'
                    })
        
        return contacts
