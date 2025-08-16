import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.models import StoreAnalysis, Product, SocialMedia, ContactInfo, Policy, FAQ

logger = logging.getLogger(__name__)


class DataProcessorService:
    """Service for processing and transforming data."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def process_product_data(self, raw_product: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process raw product data from Shopify API.
        
        Args:
            raw_product: Raw product data from Shopify
            
        Returns:
            Dict[str, Any]: Processed product data
        """
        try:
            processed = {
                'id': str(raw_product.get('id', '')),
                'handle': raw_product.get('handle', ''),
                'title': self._clean_text(raw_product.get('title', '')),
                'body_html': self._clean_html(raw_product.get('body_html', '')),
                'vendor': self._clean_text(raw_product.get('vendor', '')),
                'product_type': self._clean_text(raw_product.get('product_type', '')),
                'tags': self._process_tags(raw_product.get('tags', '')),
                'created_at': raw_product.get('created_at'),
                'updated_at': raw_product.get('updated_at'),
                'published_at': raw_product.get('published_at'),
                'available': raw_product.get('available', True),
                'variants': self._process_variants(raw_product.get('variants', [])),
                'options': raw_product.get('options', []),
                'images': self._process_images(raw_product.get('images', [])),
                'featured_image': raw_product.get('featured_image')
            }
            
            # Add computed fields
            processed['price_range'] = self._calculate_price_range(processed['variants'])
            processed['inventory_total'] = self._calculate_total_inventory(processed['variants'])
            
            return processed
            
        except Exception as e:
            logger.error(f"Failed to process product data: {e}")
            return raw_product
    
    def process_contact_data(self, raw_contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process and standardize contact information.
        
        Args:
            raw_contacts: Raw contact data
            
        Returns:
            List[Dict[str, Any]]: Processed contact data
        """
        processed_contacts = []
        
        for contact in raw_contacts:
            try:
                processed = {
                    'contact_type': self._normalize_contact_type(contact.get('type', '')),
                    'value': self._clean_contact_value(contact.get('value', '')),
                    'label': self._clean_text(contact.get('label', '')),
                    'is_primary': contact.get('is_primary', False),
                    'availability': self._clean_text(contact.get('availability', ''))
                }
                
                # Additional processing based on contact type
                if processed['contact_type'] == 'email':
                    processed['value'] = processed['value'].lower().strip()
                elif processed['contact_type'] == 'phone':
                    processed['value'] = self._format_phone_number(processed['value'])
                elif processed['contact_type'] == 'address':
                    processed['address_data'] = self._parse_address(contact.get('value', ''))
                
                if processed['value']:  # Only add if value exists
                    processed_contacts.append(processed)
                    
            except Exception as e:
                logger.warning(f"Failed to process contact: {e}")
                continue
        
        return processed_contacts
    
    def process_social_media_data(self, raw_social: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process social media data.
        
        Args:
            raw_social: Raw social media data
            
        Returns:
            List[Dict[str, Any]]: Processed social media data
        """
        processed_social = []
        
        for social in raw_social:
            try:
                url = social.get('url', '')
                platform = self._detect_platform(url)
                
                if platform and url:
                    processed = {
                        'platform': platform,
                        'url': url,
                        'handle': self._extract_handle(url, platform),
                        'followers_count': social.get('followers_count'),
                        'verification_status': social.get('verification_status', 'unknown')
                    }
                    
                    processed_social.append(processed)
                    
            except Exception as e:
                logger.warning(f"Failed to process social media: {e}")
                continue
        
        return processed_social
    
    def process_faq_data(self, raw_faqs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process FAQ data.
        
        Args:
            raw_faqs: Raw FAQ data
            
        Returns:
            List[Dict[str, Any]]: Processed FAQ data
        """
        processed_faqs = []
        
        for i, faq in enumerate(raw_faqs):
            try:
                question = self._clean_text(faq.get('question', ''))
                answer = self._clean_text(faq.get('answer', ''))
                
                if question and answer:
                    processed = {
                        'question': question,
                        'answer': answer,
                        'category': self._auto_categorize_faq(question, answer),
                        'source_url': faq.get('source_url'),
                        'source_section': faq.get('source_section'),
                        'display_order': faq.get('display_order', i + 1),
                        'is_featured': faq.get('is_featured', False)
                    }
                    
                    processed_faqs.append(processed)
                    
            except Exception as e:
                logger.warning(f"Failed to process FAQ: {e}")
                continue
        
        return processed_faqs
    
    def generate_analysis_summary(self, analysis: StoreAnalysis) -> Dict[str, Any]:
        """
        Generate a summary of the store analysis.
        
        Args:
            analysis: Store analysis object
            
        Returns:
            Dict[str, Any]: Analysis summary
        """
        try:
            summary = {
                'store_overview': {
                    'name': analysis.store_name,
                    'brand': analysis.brand_name,
                    'url': analysis.website_url,
                    'is_shopify': analysis.is_shopify_store,
                    'theme': analysis.shopify_theme,
                    'currency': analysis.currency,
                    'country': analysis.country
                },
                'product_metrics': {
                    'total_products': analysis.total_products,
                    'hero_products': analysis.hero_products_count,
                    'product_categories': self._get_product_categories(analysis.products),
                    'price_ranges': self._get_price_statistics(analysis.products),
                    'top_vendors': self._get_top_vendors(analysis.products)
                },
                'engagement_metrics': {
                    'social_platforms': len(analysis.social_media),
                    'contact_methods': len(analysis.contact_info),
                    'policy_count': len(analysis.policies),
                    'faq_count': len(analysis.faqs)
                },
                'competitive_landscape': {
                    'competitors_found': len(analysis.competitors),
                    'threat_levels': self._get_threat_distribution(analysis.competitors)
                },
                'completeness_score': self._calculate_completeness_score(analysis),
                'analysis_timestamp': datetime.utcnow().isoformat()
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Failed to generate analysis summary: {e}")
            return {}
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text data."""
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        cleaned = ' '.join(text.strip().split())
        return cleaned
    
    def _clean_html(self, html: str) -> str:
        """Clean HTML content and extract text."""
        if not html:
            return ""
        
        # Basic HTML tag removal (for simple cases)
        import re
        clean = re.sub(r'<[^>]+>', '', html)
        return self._clean_text(clean)
    
    def _process_tags(self, tags: str) -> List[str]:
        """Process product tags."""
        if not tags:
            return []
        
        if isinstance(tags, str):
            return [tag.strip() for tag in tags.split(',') if tag.strip()]
        elif isinstance(tags, list):
            return tags
        
        return []
    
    def _process_variants(self, variants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process product variants."""
        processed_variants = []
        
        for variant in variants:
            try:
                processed = {
                    'id': variant.get('id'),
                    'title': variant.get('title'),
                    'price': float(variant.get('price', 0)) if variant.get('price') else None,
                    'compare_at_price': float(variant.get('compare_at_price', 0)) if variant.get('compare_at_price') else None,
                    'sku': variant.get('sku'),
                    'inventory_quantity': variant.get('inventory_quantity', 0),
                    'available': variant.get('available', True),
                    'weight': variant.get('weight'),
                    'option1': variant.get('option1'),
                    'option2': variant.get('option2'),
                    'option3': variant.get('option3')
                }
                processed_variants.append(processed)
            except Exception as e:
                logger.warning(f"Failed to process variant: {e}")
                continue
        
        return processed_variants
    
    def _process_images(self, images: List[str]) -> List[str]:
        """Process product images."""
        if not images:
            return []
        
        # Filter and clean image URLs
        valid_images = []
        for img in images:
            if isinstance(img, str) and img.strip():
                # Ensure HTTPS
                clean_url = img.strip()
                if clean_url.startswith('//'):
                    clean_url = 'https:' + clean_url
                elif clean_url.startswith('http://'):
                    clean_url = clean_url.replace('http://', 'https://')
                
                valid_images.append(clean_url)
        
        return valid_images
    
    def _calculate_price_range(self, variants: List[Dict[str, Any]]) -> Optional[Dict[str, float]]:
        """Calculate price range from variants."""
        if not variants:
            return None
        
        prices = [v.get('price') for v in variants if v.get('price') is not None]
        if not prices:
            return None
        
        return {
            'min': min(prices),
            'max': max(prices),
            'avg': sum(prices) / len(prices)
        }
    
    def _calculate_total_inventory(self, variants: List[Dict[str, Any]]) -> int:
        """Calculate total inventory from variants."""
        if not variants:
            return 0
        
        total = 0
        for variant in variants:
            qty = variant.get('inventory_quantity', 0)
            if isinstance(qty, (int, float)) and qty > 0:
                total += int(qty)
        
        return total
    
    def _normalize_contact_type(self, contact_type: str) -> str:
        """Normalize contact type."""
        if not contact_type:
            return 'other'
        
        type_mapping = {
            'email': 'email',
            'e-mail': 'email',
            'mail': 'email',
            'phone': 'phone',
            'telephone': 'phone',
            'tel': 'phone',
            'mobile': 'phone',
            'address': 'address',
            'location': 'address',
            'chat': 'chat',
            'live chat': 'chat',
            'whatsapp': 'whatsapp',
            'telegram': 'telegram'
        }
        
        return type_mapping.get(contact_type.lower(), contact_type.lower())
    
    def _clean_contact_value(self, value: str) -> str:
        """Clean contact value."""
        if not value:
            return ""
        
        return value.strip()
    
    def _format_phone_number(self, phone: str) -> str:
        """Format phone number."""
        if not phone:
            return ""
        
        # Remove all non-digit characters
        digits = ''.join(filter(str.isdigit, phone))
        
        # Basic formatting for US numbers
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits.startswith('1'):
            return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
        
        return phone  # Return original if can't format
    
    def _parse_address(self, address: str) -> Dict[str, str]:
        """Parse address into components."""
        # Basic address parsing
        return {
            'full_address': address,
            'street': '',
            'city': '',
            'state': '',
            'country': '',
            'postal_code': ''
        }
    
    def _detect_platform(self, url: str) -> Optional[str]:
        """Detect social media platform from URL."""
        if not url:
            return None
        
        url_lower = url.lower()
        
        platform_mapping = {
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
        
        for domain, platform in platform_mapping.items():
            if domain in url_lower:
                return platform
        
        return None
    
    def _extract_handle(self, url: str, platform: str) -> Optional[str]:
        """Extract handle from social media URL."""
        if not url:
            return None
        
        # Simple extraction logic
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            path_parts = [p for p in parsed.path.split('/') if p]
            
            if path_parts:
                handle = path_parts[0]
                return f"@{handle}" if not handle.startswith('@') else handle
        except Exception:
            pass
        
        return None
    
    def _auto_categorize_faq(self, question: str, answer: str) -> str:
        """Auto-categorize FAQ based on content."""
        text = f"{question} {answer}".lower()
        
        if any(word in text for word in ['ship', 'delivery', 'dispatch', 'courier']):
            return 'shipping'
        elif any(word in text for word in ['payment', 'pay', 'card', 'billing', 'charge']):
            return 'payment'
        elif any(word in text for word in ['return', 'exchange', 'send back']):
            return 'returns'
        elif any(word in text for word in ['refund', 'money back', 'reimburse']):
            return 'refunds'
        elif any(word in text for word in ['product', 'item', 'quality', 'material']):
            return 'products'
        elif any(word in text for word in ['order', 'purchase', 'buy', 'checkout']):
            return 'orders'
        elif any(word in text for word in ['account', 'profile', 'login', 'password']):
            return 'account'
        elif any(word in text for word in ['technical', 'bug', 'error', 'problem', 'issue']):
            return 'technical'
        else:
            return 'general'
    
    def _get_product_categories(self, products: List[Product]) -> Dict[str, int]:
        """Get product category distribution."""
        if not products:
            return {}
        
        categories = {}
        for product in products:
            category = product.product_type or 'Uncategorized'
            categories[category] = categories.get(category, 0) + 1
        
        return dict(sorted(categories.items(), key=lambda x: x[1], reverse=True))
    
    def _get_price_statistics(self, products: List[Product]) -> Dict[str, Any]:
        """Get price statistics."""
        if not products:
            return {}
        
        prices = [p.price for p in products if p.price is not None]
        if not prices:
            return {}
        
        return {
            'min': min(prices),
            'max': max(prices),
            'avg': sum(prices) / len(prices),
            'median': sorted(prices)[len(prices) // 2],
            'count': len(prices)
        }
    
    def _get_top_vendors(self, products: List[Product]) -> List[Dict[str, Any]]:
        """Get top product vendors."""
        if not products:
            return []
        
        vendors = {}
        for product in products:
            vendor = product.vendor or 'Unknown'
            vendors[vendor] = vendors.get(vendor, 0) + 1
        
        sorted_vendors = sorted(vendors.items(), key=lambda x: x[1], reverse=True)
        return [{'name': vendor, 'count': count} for vendor, count in sorted_vendors[:5]]
    
    def _get_threat_distribution(self, competitors: List[object]) -> Dict[str, int]:
        """Get threat level distribution among competitors."""
        if not competitors:
            return {}
        
        threats = {}
        for competitor in competitors:
            threat = getattr(competitor, 'threat_level', 'unknown')
            threats[threat] = threats.get(threat, 0) + 1
        
        return threats
    
    def _calculate_completeness_score(self, analysis: StoreAnalysis) -> int:
        """Calculate analysis completeness score (0-100)."""
        score = 0
        max_score = 100
        
        # Basic info (20 points)
        if analysis.store_name:
            score += 5
        if analysis.brand_name:
            score += 5
        if analysis.brand_description:
            score += 5
        if analysis.is_shopify_store:
            score += 5
        
        # Products (30 points)
        if analysis.total_products > 0:
            score += 15
        if analysis.hero_products_count > 0:
            score += 15
        
        # Contact & Social (20 points)
        if analysis.contact_info:
            score += 10
        if analysis.social_media:
            score += 10
        
        # Policies & FAQs (20 points)
        if analysis.policies:
            score += 10
        if analysis.faqs:
            score += 10
        
        # Competitors (10 points)
        if analysis.competitors:
            score += 10
        
        return min(score, max_score)
