"""Data validation utilities."""

import re
from urllib.parse import urlparse
from typing import Optional
import aiohttp
import asyncio


def validate_url(url: str) -> bool:
    """
    Validate if a string is a valid URL.
    
    Args:
        url: URL string to validate
        
    Returns:
        bool: True if valid URL
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def validate_email(email: str) -> bool:
    """
    Validate email address format.
    
    Args:
        email: Email string to validate
        
    Returns:
        bool: True if valid email
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format.
    
    Args:
        phone: Phone string to validate
        
    Returns:
        bool: True if valid phone number
    """
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    # Check if it has minimum valid length
    return len(digits) >= 7


async def validate_shopify_store(url: str) -> bool:
    """
    Validate if a URL is a Shopify store.
    
    Args:
        url: URL to validate
        
    Returns:
        bool: True if it's a Shopify store
    """
    try:
        # Basic URL validation first
        if not validate_url(url):
            return False
        
        # Check for products.json endpoint
        products_url = url.rstrip('/') + '/products.json'
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(products_url, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        return 'products' in data
            except Exception:
                pass
        
        # Check page content for Shopify indicators
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        content = await response.text()
                        shopify_indicators = [
                            'shopify',
                            'cdn.shopify.com',
                            'Shopify.theme',
                            'shopify-features'
                        ]
                        
                        content_lower = content.lower()
                        return any(indicator.lower() in content_lower for indicator in shopify_indicators)
            except Exception:
                pass
        
        return False
        
    except Exception:
        return False


def validate_price(price: str) -> Optional[float]:
    """
    Validate and parse price string.
    
    Args:
        price: Price string to validate
        
    Returns:
        float: Parsed price or None if invalid
    """
    try:
        # Remove currency symbols and clean
        clean_price = re.sub(r'[^\d.,]', '', price)
        
        # Handle different decimal separators
        if ',' in clean_price and '.' in clean_price:
            # Assume comma is thousands separator
            clean_price = clean_price.replace(',', '')
        elif ',' in clean_price:
            # Could be decimal separator in some locales
            parts = clean_price.split(',')
            if len(parts) == 2 and len(parts[1]) <= 2:
                clean_price = clean_price.replace(',', '.')
        
        parsed_price = float(clean_price)
        return parsed_price if parsed_price >= 0 else None
        
    except (ValueError, TypeError):
        return None


def validate_json_structure(data: dict, required_fields: list) -> bool:
    """
    Validate JSON structure has required fields.
    
    Args:
        data: Dictionary to validate
        required_fields: List of required field names
        
    Returns:
        bool: True if all required fields present
    """
    try:
        for field in required_fields:
            if field not in data:
                return False
        return True
    except Exception:
        return False


def validate_social_media_url(url: str, platform: str) -> bool:
    """
    Validate social media URL for specific platform.
    
    Args:
        url: URL to validate
        platform: Social media platform name
        
    Returns:
        bool: True if valid for platform
    """
    if not validate_url(url):
        return False
    
    platform_domains = {
        'instagram': ['instagram.com'],
        'facebook': ['facebook.com', 'fb.com'],
        'twitter': ['twitter.com', 'x.com'],
        'tiktok': ['tiktok.com'],
        'youtube': ['youtube.com', 'youtu.be'],
        'linkedin': ['linkedin.com'],
        'pinterest': ['pinterest.com'],
        'snapchat': ['snapchat.com'],
        'discord': ['discord.com', 'discord.gg'],
        'twitch': ['twitch.tv']
    }
    
    valid_domains = platform_domains.get(platform.lower(), [])
    if not valid_domains:
        return True  # Unknown platform, assume valid
    
    url_lower = url.lower()
    return any(domain in url_lower for domain in valid_domains)


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename
    """
    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '', filename)
    
    # Remove extra spaces and dots
    sanitized = re.sub(r'\.+', '.', sanitized)
    sanitized = re.sub(r'\s+', ' ', sanitized).strip()
    
    # Ensure it's not empty
    if not sanitized:
        sanitized = 'untitled'
    
    return sanitized


def validate_competitor_data(competitor_data: dict) -> bool:
    """
    Validate competitor data structure.
    
    Args:
        competitor_data: Competitor data to validate
        
    Returns:
        bool: True if valid
    """
    required_fields = ['competitor_name', 'competitor_url']
    
    if not validate_json_structure(competitor_data, required_fields):
        return False
    
    # Validate URL
    if not validate_url(competitor_data['competitor_url']):
        return False
    
    # Validate name is not empty
    if not competitor_data['competitor_name'].strip():
        return False
    
    return True
