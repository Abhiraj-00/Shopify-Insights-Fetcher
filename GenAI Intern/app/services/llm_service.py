import json
import logging
from typing import Dict, Any, List, Optional
from groq import AsyncGroq
from app.config import settings
from app.models import StoreAnalysis, Competitor

logger = logging.getLogger(__name__)


class LLMService:
    """Service for LLM-powered data processing and analysis."""
    
    def __init__(self):
        self.client = AsyncGroq(api_key=settings.groq_api_key)
        self.model = settings.groq_model
        self.max_tokens = settings.max_tokens
        self.temperature = settings.temperature
    
    async def extract_policy_key_points(self, policy_content: str, policy_type: str) -> str:
        """
        Extract key points from policy content using LLM.
        
        Args:
            policy_content: Full policy text
            policy_type: Type of policy (privacy, return, etc.)
            
        Returns:
            str: JSON string of key points
        """
        if not policy_content or len(policy_content) < 100:
            return json.dumps([])
        
        try:
            prompt = f"""
            Analyze the following {policy_type} policy and extract the most important key points.
            Return the result as a JSON array of strings, each representing a key point.
            Focus on actionable information that customers would want to know.
            
            Policy Content:
            {policy_content[:3000]}  # Limit content length
            
            Return only the JSON array, no additional text.
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            result = response.choices[0].message.content.strip()
            
            # Validate JSON
            try:
                key_points = json.loads(result)
                if isinstance(key_points, list):
                    return json.dumps(key_points[:10])  # Limit to 10 key points
            except json.JSONDecodeError:
                pass
            
            return json.dumps([])
            
        except Exception as e:
            logger.error(f"Failed to extract policy key points: {e}")
            return json.dumps([])
    
    async def categorize_faq(self, question: str, answer: str) -> str:
        """
        Categorize FAQ using LLM.
        
        Args:
            question: FAQ question
            answer: FAQ answer
            
        Returns:
            str: Category name
        """
        try:
            prompt = f"""
            Categorize the following FAQ into one of these categories:
            - shipping
            - payment
            - returns
            - refunds
            - products
            - orders
            - account
            - technical
            - general
            
            Question: {question}
            Answer: {answer[:500]}
            
            Return only the category name, nothing else.
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.1
            )
            
            category = response.choices[0].message.content.strip().lower()
            
            # Validate category
            valid_categories = {
                'shipping', 'payment', 'returns', 'refunds', 'products',
                'orders', 'account', 'technical', 'general'
            }
            
            return category if category in valid_categories else 'general'
            
        except Exception as e:
            logger.error(f"Failed to categorize FAQ: {e}")
            return 'general'
    
    async def generate_brand_insights(self, analysis: StoreAnalysis) -> Dict[str, Any]:
        """
        Generate comprehensive brand insights using LLM.
        
        Args:
            analysis: Store analysis object
            
        Returns:
            Dict[str, Any]: Brand insights
        """
        try:
            # Prepare data for analysis
            products_summary = []
            if analysis.products:
                for product in analysis.products[:10]:  # Limit to first 10 products
                    products_summary.append({
                        'title': product.title,
                        'type': product.product_type,
                        'price': product.price,
                        'vendor': product.vendor
                    })
            
            social_summary = []
            if analysis.social_media:
                for social in analysis.social_media:
                    social_summary.append({
                        'platform': social.platform,
                        'handle': social.handle,
                        'followers': social.followers_count
                    })
            
            prompt = f"""
            Analyze the following e-commerce store data and provide comprehensive brand insights.
            
            Store Information:
            - Store Name: {analysis.store_name}
            - Brand Name: {analysis.brand_name}
            - Website: {analysis.website_url}
            - Brand Description: {analysis.brand_description}
            - Total Products: {analysis.total_products}
            
            Sample Products: {json.dumps(products_summary, indent=2)}
            
            Social Media: {json.dumps(social_summary, indent=2)}
            
            Provide insights in the following JSON format:
            {{
                "brand_positioning": "Brief description of how the brand positions itself",
                "target_audience": "Description of the target customer demographic",
                "product_strategy": "Analysis of product mix and strategy",
                "pricing_strategy": "Analysis of pricing approach",
                "competitive_advantages": ["List", "of", "advantages"],
                "growth_opportunities": ["List", "of", "opportunities"],
                "brand_strengths": ["List", "of", "strengths"],
                "potential_improvements": ["List", "of", "improvements"],
                "market_segment": "Primary market segment",
                "brand_personality": "Description of brand personality",
                "overall_score": 85
            }}
            
            Return only the JSON, no additional text.
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            result = response.choices[0].message.content.strip()
            
            try:
                insights = json.loads(result)
                return insights
            except json.JSONDecodeError:
                logger.warning("Failed to parse LLM insights response as JSON")
                return self._get_default_insights()
            
        except Exception as e:
            logger.error(f"Failed to generate brand insights: {e}")
            return self._get_default_insights()
    
    async def analyze_competitor_vs_store(
        self,
        store_analysis: StoreAnalysis,
        competitor: Competitor
    ) -> Dict[str, Any]:
        """
        Analyze competitor against main store using LLM.
        
        Args:
            store_analysis: Main store analysis
            competitor: Competitor to analyze
            
        Returns:
            Dict[str, Any]: Competitive analysis
        """
        try:
            prompt = f"""
            Compare these two e-commerce stores and provide competitive analysis.
            
            Main Store:
            - Name: {store_analysis.store_name}
            - URL: {store_analysis.website_url}
            - Products: {store_analysis.total_products}
            - Brand: {store_analysis.brand_name}
            
            Competitor:
            - Name: {competitor.competitor_name}
            - URL: {competitor.competitor_url}
            - Products: {competitor.product_count or 'Unknown'}
            - Industry: {competitor.industry}
            
            Provide analysis in this JSON format:
            {{
                "similarity_score": 0.75,
                "threat_level": "medium",
                "unique_selling_points": "What makes the competitor unique",
                "advantages": "Competitor's main advantages",
                "weaknesses": "Competitor's main weaknesses",
                "differentiation_opportunities": ["List", "of", "opportunities"],
                "competitive_positioning": "How they position against each other"
            }}
            
            Similarity score should be 0-1 (1 = very similar).
            Threat level should be "low", "medium", or "high".
            
            Return only the JSON, no additional text.
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            result = response.choices[0].message.content.strip()
            
            try:
                analysis = json.loads(result)
                
                # Validate and sanitize the response
                analysis['similarity_score'] = max(0, min(1, analysis.get('similarity_score', 0.5)))
                if analysis.get('threat_level') not in ['low', 'medium', 'high']:
                    analysis['threat_level'] = 'medium'
                
                return analysis
            except json.JSONDecodeError:
                logger.warning("Failed to parse competitor analysis response as JSON")
                return self._get_default_competitor_analysis()
            
        except Exception as e:
            logger.error(f"Failed to analyze competitor: {e}")
            return self._get_default_competitor_analysis()
    
    async def structure_scraped_data(self, raw_data: Dict[str, Any], data_type: str) -> Dict[str, Any]:
        """
        Structure unorganized scraped data using LLM.
        
        Args:
            raw_data: Raw scraped data
            data_type: Type of data (contact, social, etc.)
            
        Returns:
            Dict[str, Any]: Structured data
        """
        try:
            prompt = f"""
            Structure the following {data_type} data into a clean, organized format.
            
            Raw Data:
            {json.dumps(raw_data, indent=2)[:2000]}
            
            Please organize this data into a clean structure appropriate for {data_type} information.
            Remove duplicates, standardize formats, and return as JSON.
            
            Return only the JSON, no additional text.
            """
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.max_tokens,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip()
            
            try:
                structured_data = json.loads(result)
                return structured_data
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse structured {data_type} data as JSON")
                return raw_data
            
        except Exception as e:
            logger.error(f"Failed to structure {data_type} data: {e}")
            return raw_data
    
    def _get_default_insights(self) -> Dict[str, Any]:
        """Get default insights when LLM fails."""
        return {
            "brand_positioning": "Analysis not available",
            "target_audience": "General consumers",
            "product_strategy": "Multi-product approach",
            "pricing_strategy": "Competitive pricing",
            "competitive_advantages": ["Online presence"],
            "growth_opportunities": ["Social media expansion"],
            "brand_strengths": ["Product variety"],
            "potential_improvements": ["Brand messaging"],
            "market_segment": "E-commerce",
            "brand_personality": "Professional",
            "overall_score": 70
        }
    
    def _get_default_competitor_analysis(self) -> Dict[str, Any]:
        """Get default competitor analysis when LLM fails."""
        return {
            "similarity_score": 0.5,
            "threat_level": "medium",
            "unique_selling_points": "Analysis not available",
            "advantages": "Established market presence",
            "weaknesses": "Limited analysis data",
            "differentiation_opportunities": ["Product innovation"],
            "competitive_positioning": "Direct competitor"
        }
