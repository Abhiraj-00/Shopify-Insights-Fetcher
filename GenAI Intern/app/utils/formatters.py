"""Data formatting utilities."""

import re
from typing import Optional, Union
from decimal import Decimal


def format_currency(amount: Union[float, int, str], currency: str = "USD") -> str:
    """
    Format amount as currency.
    
    Args:
        amount: Amount to format
        currency: Currency code (USD, EUR, etc.)
        
    Returns:
        str: Formatted currency string
    """
    try:
        if isinstance(amount, str):
            amount = float(amount)
        
        currency_symbols = {
            'USD': '$',
            'EUR': '€',
            'GBP': '£',
            'INR': '₹',
            'CAD': 'C$',
            'AUD': 'A$',
            'JPY': '¥'
        }
        
        symbol = currency_symbols.get(currency, currency)
        
        if currency == 'JPY':
            # Japanese Yen doesn't use decimal places
            return f"{symbol}{amount:,.0f}"
        else:
            return f"{symbol}{amount:,.2f}"
            
    except (ValueError, TypeError):
        return str(amount)


def format_number(number: Union[int, float, str], decimal_places: int = 0) -> str:
    """
    Format number with thousands separators.
    
    Args:
        number: Number to format
        decimal_places: Number of decimal places
        
    Returns:
        str: Formatted number string
    """
    try:
        if isinstance(number, str):
            number = float(number)
        
        if decimal_places == 0:
            return f"{number:,.0f}"
        else:
            return f"{number:,.{decimal_places}f}"
            
    except (ValueError, TypeError):
        return str(number)


def format_percentage(value: Union[float, int], decimal_places: int = 1) -> str:
    """
    Format value as percentage.
    
    Args:
        value: Value to format (0.75 becomes 75%)
        decimal_places: Number of decimal places
        
    Returns:
        str: Formatted percentage string
    """
    try:
        percentage = float(value) * 100
        return f"{percentage:.{decimal_places}f}%"
    except (ValueError, TypeError):
        return str(value)


def clean_text(text: str) -> str:
    """
    Clean and normalize text.
    
    Args:
        text: Text to clean
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    cleaned = ' '.join(text.strip().split())
    
    # Remove control characters
    cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)
    
    return cleaned


def clean_html(html: str) -> str:
    """
    Clean HTML content and extract text.
    
    Args:
        html: HTML content
        
    Returns:
        str: Plain text content
    """
    if not html:
        return ""
    
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', html)
    
    # Decode HTML entities
    import html as html_module
    clean = html_module.unescape(clean)
    
    # Clean up whitespace
    return clean_text(clean)


def format_phone_number(phone: str, country_code: str = "US") -> str:
    """
    Format phone number based on country.
    
    Args:
        phone: Phone number to format
        country_code: Country code for formatting
        
    Returns:
        str: Formatted phone number
    """
    if not phone:
        return ""
    
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    if country_code == "US":
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits.startswith('1'):
            return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    elif country_code == "IN":
        if len(digits) == 10:
            return f"+91 {digits[:5]} {digits[5:]}"
    
    # Fallback to original format
    return phone


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        str: Human readable size (e.g., "1.5 MB")
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"


def format_social_handle(handle: str, platform: str) -> str:
    """
    Format social media handle consistently.
    
    Args:
        handle: Handle to format
        platform: Platform name
        
    Returns:
        str: Formatted handle
    """
    if not handle:
        return ""
    
    # Remove @ if present
    clean_handle = handle.lstrip('@')
    
    # Add @ back for most platforms
    if platform.lower() in ['instagram', 'twitter', 'tiktok']:
        return f"@{clean_handle}"
    else:
        return clean_handle


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to specified length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        str: Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def format_url(url: str) -> str:
    """
    Format URL consistently.
    
    Args:
        url: URL to format
        
    Returns:
        str: Formatted URL
    """
    if not url:
        return ""
    
    # Ensure protocol
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    # Remove trailing slash
    return url.rstrip('/')


def extract_domain(url: str) -> str:
    """
    Extract domain from URL.
    
    Args:
        url: URL to extract domain from
        
    Returns:
        str: Domain name
    """
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Remove www prefix
        if domain.startswith('www.'):
            domain = domain[4:]
        
        return domain
    except Exception:
        return ""


def format_list_display(items: list, max_items: int = 3, separator: str = ", ") -> str:
    """
    Format list for display with truncation.
    
    Args:
        items: List of items to format
        max_items: Maximum items to show
        separator: Separator between items
        
    Returns:
        str: Formatted list string
    """
    if not items:
        return ""
    
    if len(items) <= max_items:
        return separator.join(str(item) for item in items)
    else:
        visible_items = items[:max_items]
        remaining = len(items) - max_items
        formatted = separator.join(str(item) for item in visible_items)
        return f"{formatted} and {remaining} more"


def normalize_text_for_comparison(text: str) -> str:
    """
    Normalize text for comparison operations.
    
    Args:
        text: Text to normalize
        
    Returns:
        str: Normalized text
    """
    if not text:
        return ""
    
    # Convert to lowercase
    normalized = text.lower()
    
    # Remove punctuation and special characters
    normalized = re.sub(r'[^\w\s]', '', normalized)
    
    # Remove extra whitespace
    normalized = ' '.join(normalized.split())
    
    return normalized
