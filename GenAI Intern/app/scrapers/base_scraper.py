import asyncio
import aiohttp
import logging
from typing import Dict, Any, List, Optional
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from app.config import settings

logger = logging.getLogger(__name__)


class BaseScraper:
    """Base scraper class with common functionality."""
    
    def __init__(self):
        self.session = None
        self.timeout = aiohttp.ClientTimeout(total=settings.request_timeout)
        self.headers = {
            'User-Agent': settings.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession(
            timeout=self.timeout,
            headers=self.headers,
            connector=aiohttp.TCPConnector(ssl=False)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def get_page(self, url: str, retries: int = None) -> Optional[str]:
        """
        Get page content with retries.
        
        Args:
            url: URL to fetch
            retries: Number of retries (defaults to settings.max_retries)
            
        Returns:
            str: Page content or None if failed
        """
        if retries is None:
            retries = settings.max_retries
        
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=self.timeout,
                headers=self.headers,
                connector=aiohttp.TCPConnector(ssl=False)
            )
        
        for attempt in range(retries + 1):
            try:
                async with self.session.get(url) as response:
                    if response.status == 200:
                        content = await response.text()
                        logger.debug(f"Successfully fetched {url}")
                        return content
                    elif response.status == 404:
                        logger.warning(f"Page not found: {url}")
                        return None
                    else:
                        logger.warning(f"HTTP {response.status} for {url}")
                        
            except asyncio.TimeoutError:
                logger.warning(f"Timeout fetching {url}, attempt {attempt + 1}/{retries + 1}")
            except Exception as e:
                logger.warning(f"Error fetching {url}: {e}, attempt {attempt + 1}/{retries + 1}")
            
            if attempt < retries:
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        logger.error(f"Failed to fetch {url} after {retries + 1} attempts")
        return None
    
    async def get_json(self, url: str, retries: int = None) -> Optional[Dict[str, Any]]:
        """
        Get JSON data from URL.
        
        Args:
            url: URL to fetch
            retries: Number of retries
            
        Returns:
            Dict[str, Any]: JSON data or None if failed
        """
        if retries is None:
            retries = settings.max_retries
        
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=self.timeout,
                headers=self.headers,
                connector=aiohttp.TCPConnector(ssl=False)
            )
        
        for attempt in range(retries + 1):
            try:
                async with self.session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.debug(f"Successfully fetched JSON from {url}")
                        return data
                    elif response.status == 404:
                        logger.warning(f"JSON endpoint not found: {url}")
                        return None
                    else:
                        logger.warning(f"HTTP {response.status} for {url}")
                        
            except asyncio.TimeoutError:
                logger.warning(f"Timeout fetching JSON {url}, attempt {attempt + 1}/{retries + 1}")
            except Exception as e:
                logger.warning(f"Error fetching JSON {url}: {e}, attempt {attempt + 1}/{retries + 1}")
            
            if attempt < retries:
                await asyncio.sleep(2 ** attempt)
        
        logger.error(f"Failed to fetch JSON {url} after {retries + 1} attempts")
        return None
    
    def parse_html(self, content: str) -> BeautifulSoup:
        """
        Parse HTML content with BeautifulSoup.
        
        Args:
            content: HTML content
            
        Returns:
            BeautifulSoup: Parsed HTML
        """
        return BeautifulSoup(content, 'html.parser')
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Raw text
            
        Returns:
            str: Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        cleaned = ' '.join(text.strip().split())
        return cleaned
    
    def extract_links(self, soup: BeautifulSoup, base_url: str, link_text_contains: List[str] = None) -> List[Dict[str, str]]:
        """
        Extract links from soup.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for relative links
            link_text_contains: Filter links containing these texts
            
        Returns:
            List[Dict[str, str]]: List of links with text and href
        """
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            text = self.clean_text(link.get_text())
            
            if href:
                # Convert relative URLs to absolute
                absolute_url = urljoin(base_url, href)
                
                # Filter by text if specified
                if link_text_contains:
                    if not any(keyword.lower() in text.lower() for keyword in link_text_contains):
                        continue
                
                links.append({
                    'text': text,
                    'href': absolute_url,
                    'relative_href': href
                })
        
        return links
    
    def extract_emails(self, text: str) -> List[str]:
        """
        Extract email addresses from text.
        
        Args:
            text: Text to search
            
        Returns:
            List[str]: Found email addresses
        """
        import re
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        
        # Clean and deduplicate
        clean_emails = []
        for email in emails:
            email = email.lower().strip()
            if email not in clean_emails and self._is_valid_email(email):
                clean_emails.append(email)
        
        return clean_emails
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """
        Extract phone numbers from text.
        
        Args:
            text: Text to search
            
        Returns:
            List[str]: Found phone numbers
        """
        import re
        
        # Common phone number patterns
        patterns = [
            r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # US format
            r'\+?([0-9]{1,3})[-.\s]?([0-9]{3,4})[-.\s]?([0-9]{3,4})[-.\s]?([0-9]{3,4})',  # International
            r'\b[0-9]{3}[-.]?[0-9]{3}[-.]?[0-9]{4}\b',  # Simple format
        ]
        
        phones = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    phone = ''.join(match)
                else:
                    phone = match
                
                # Clean phone number
                clean_phone = re.sub(r'[^\d+]', '', phone)
                if len(clean_phone) >= 10:  # Minimum valid phone length
                    phones.append(phone)
        
        return list(set(phones))  # Remove duplicates
    
    def extract_social_links(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """
        Extract social media links from soup.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List[Dict[str, str]]: Social media links
        """
        social_platforms = {
            'instagram.com': 'instagram',
            'facebook.com': 'facebook',
            'twitter.com': 'twitter',
            'x.com': 'twitter',
            'tiktok.com': 'tiktok',
            'youtube.com': 'youtube',
            'linkedin.com': 'linkedin',
            'pinterest.com': 'pinterest',
            'snapchat.com': 'snapchat',
            'discord.com': 'discord',
            'twitch.tv': 'twitch'
        }
        
        social_links = []
        
        # Find all links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '').lower()
            
            for domain, platform in social_platforms.items():
                if domain in href:
                    social_links.append({
                        'platform': platform,
                        'url': link.get('href'),
                        'text': self.clean_text(link.get_text())
                    })
                    break
        
        # Also check for social media patterns in text
        page_text = soup.get_text()
        for domain, platform in social_platforms.items():
            if domain in page_text.lower():
                # Try to extract the full URL
                import re
                pattern = rf'https?://(?:www\.)?{re.escape(domain)}/[^\s<>"{{}}|\\^`\[\]]*'
                matches = re.findall(pattern, page_text, re.IGNORECASE)
                for match in matches:
                    social_links.append({
                        'platform': platform,
                        'url': match,
                        'text': ''
                    })
        
        # Remove duplicates
        seen = set()
        unique_links = []
        for link in social_links:
            url = link['url']
            if url not in seen:
                seen.add(url)
                unique_links.append(link)
        
        return unique_links
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email address."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def get_domain(self, url: str) -> str:
        """
        Get domain from URL.
        
        Args:
            url: URL to parse
            
        Returns:
            str: Domain name
        """
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except Exception:
            return ""
    
    def is_same_domain(self, url1: str, url2: str) -> bool:
        """
        Check if two URLs are from the same domain.
        
        Args:
            url1: First URL
            url2: Second URL
            
        Returns:
            bool: True if same domain
        """
        return self.get_domain(url1) == self.get_domain(url2)
