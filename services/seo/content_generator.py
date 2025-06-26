"""
SEO Content Generator - Single Responsibility: AI-powered SEO content creation
Handles communication with Gemini AI for generating SEO-optimized product content
"""
import json
import logging
from typing import Dict, Any, Optional
import google.generativeai as genai
from config import Config

logger = logging.getLogger(__name__)

class SEOContentGenerator:
    """
    Generates SEO-optimized content using Gemini AI
    Single Responsibility: AI content generation only
    """
    
    def __init__(self):
        """Initialize content generator with Gemini AI"""
        self.config = Config()
        if REDACTED_SECRET:
            genai.configure(api_key=REDACTED_SECRET)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            logger.info("SEO content generator initialized with Gemini AI")
        else:
            self.model = None
            REDACTED_SECRET"SEO content generator initialized without Gemini AI (no API key)")
    
    def generate_seo_content(self, product_type: str, original_prompt: str, 
                           context: str, keywords: Dict[str, Any]) -> REDACTED_SECRET:
        """
        Generate SEO content using Gemini AI
        
        Args:
            product_type: Type of product for optimization
            original_prompt: Original user prompt
            context: Additional context for generation
            keywords: Keyword strategy from analyzer
            
        Returns:
            Raw JSON response text or None if generation fails
        """
        if not self.model:
            REDACTED_SECRET"Cannot generate SEO content - no Gemini AI model available")
            return None
        
        try:
            # Build comprehensive prompt for Gemini
            seo_prompt = self._build_seo_prompt(product_type, original_prompt, context, keywords)
            
            logger.info(f"Generating SEO content for {product_type}")
            
            # Generate content with Gemini
            response = self.model.generate_content(
                seo_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.9,
                    max_output_tokens=2048
                )
            )
            
            if response and response.text:
                logger.info(f"Generated {len(response.text)} characters of SEO content")
                return response.text
            else:
                REDACTED_SECRET"Empty response from Gemini AI")
                return None
                
        except Exception as e:
            logger.error(f"Error generating SEO content with Gemini: {e}")
            return None
    
    def _build_seo_prompt(self, product_type: str, original_prompt: str, 
                         context: str, keywords: Dict[str, Any]) -> str:
        """Build comprehensive SEO prompt for Gemini AI"""
        
        # Extract top keywords for inclusion
        top_keywords = []
        for category in ['primary_keywords', 'commercial_keywords', 'long_tail_keywords']:
            if category in keywords:
                top_keywords.extend(keywords[category][:3])
        
        keyword_list = ', '.join(top_keywords[:10])
        
        prompt = f"""
You are an expert SEO copywriter specializing in e-commerce product optimization.

Create SEO-optimized product content for a {product_type} with the following specifications:

PRODUCT CONTEXT:
- Product Type: {product_type}
- Original Design Prompt: "{original_prompt}"
- Target Keywords: {keyword_list}
- Additional Context: {context}

REQUIREMENTS:
1. Create a compelling, SEO-optimized product title (60-70 characters)
2. Write a concise product summary (150-160 characters for meta description)
3. Generate detailed product description with HTML formatting
4. Include relevant meta keywords (8-12 keywords)
5. Create product tags for categorization
6. Write descriptive alt text for accessibility
7. Generate SEO-friendly URL slug

SEO BEST PRACTICES TO FOLLOW:
- Natural keyword integration (avoid keyword stuffing)
- Focus on user intent and benefits
- Include emotional triggers and value propositions
- Use structured data markup in descriptions
- Optimize for voice search with natural language
- Include commercial and informational keywords

TONE AND STYLE:
- Professional yet engaging
- Focus on quality and craftsmanship
- Highlight unique selling points
- Appeal to target customer emotions
- Use power words for conversion

OUTPUT FORMAT (JSON):
{{
    "title": "SEO-optimized product title",
    "short_description": "Meta description optimized for search results",
    "long_description": "HTML-formatted detailed product description with benefits and features",
    "meta_keywords": ["keyword1", "keyword2", "keyword3"],
    "product_tags": [{{"name": "Tag Name"}}, {{"name": "Another Tag"}}],
    "alt_text": "Descriptive alt text for accessibility",
    "seo_slug": "seo-friendly-url-slug"
}}

Generate optimized content that converts visitors into customers while ranking well in search engines.
"""
        
        return prompt
    
    def validate_ai_availability(self) -> bool:
        """Check if AI content generation is available"""
        return self.model is not None
    
    def get_generation_status(self) -> Dict[str, Any]:
        """Get status information about content generation capabilities"""
        return {
            "gemini_available": self.model is not None,
            "api_key_configured": bool(REDACTED_SECRET),
            "model_name": "gemini-2.0-flash-exp" if self.model else None
        }