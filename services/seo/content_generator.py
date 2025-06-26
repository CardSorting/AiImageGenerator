"""
SEO Content Generator - Single Responsibility: AI-powered SEO content creation
Handles communication with Gemini AI for generating SEO-optimized product content
"""
import json
import logging
from typing import Dict, Any, Optional
import os
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class SEOContentGenerator:
    """
    Generates SEO-optimized content using Gemini 2.5 Pro
    Single Responsibility: AI content generation only
    """
    
    def __init__(self):
        """Initialize content generator with Gemini AI"""
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            self.client = genai.Client(api_key=api_key)
            self.available = True
            logger.info("SEO content generator initialized with Gemini 2.5 Pro")
        else:
            self.client = None
            self.available = False
            REDACTED_SECRET"SEO content generator initialized without Gemini AI (no API key)")
    
    def generate_seo_content(self, product_type: str, original_prompt: str, 
                           context: str, keywords: Dict[str, Any]) -> REDACTED_SECRET:
        """
        Generate SEO content using Gemini 2.5 Pro
        
        Args:
            product_type: Type of product for optimization
            original_prompt: Original user prompt
            context: Additional context for generation
            keywords: Keyword strategy from analyzer
            
        Returns:
            JSON string with SEO content or None if generation fails
        """
        if not self.client:
            REDACTED_SECRET"Cannot generate SEO content - no Gemini AI client available")
            return None
        
        try:
            # Build comprehensive prompt for Gemini
            seo_prompt = self._build_seo_prompt(product_type, original_prompt, context, keywords)
            
            logger.info(f"Generating SEO content with Gemini 2.5 Pro for {product_type}")
            
            # Generate content with Gemini 2.5 Pro
            response = self.client.models.generate_content(
                model="gemini-2.5-pro",
                contents=seo_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    system_instruction="You are an expert SEO copywriter specializing in e-commerce product optimization. Generate high-quality, SEO-optimized product content that converts visitors into customers while ranking well in search engines."
                )
            )
            
            if response and response.text:
                logger.info(f"Generated {len(response.text)} characters of SEO content with Gemini 2.5 Pro")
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
        
        prompt = f"""Create SEO-optimized product content for a {product_type} with the following specifications:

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

Generate optimized content that converts visitors into customers while ranking well in search engines."""
        
        return prompt
    
    def _generate_template_content(self, product_type: str, original_prompt: str, 
                                 keywords: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SEO content using template-based approach"""
        
        # Extract key theme from prompt
        theme = self._extract_theme(original_prompt)
        
        # Get top keywords
        top_keywords = []
        for category in ['primary_keywords', 'commercial_keywords', 'long_tail_keywords']:
            if category in keywords:
                top_keywords.extend(keywords[category][:3])
        
        # Generate optimized content
        title = f"Custom {product_type.replace('_', ' ').title()} - {theme}"
        if len(title) > 70:
            title = f"Custom {product_type.replace('_', ' ').title()}"
        
        short_description = f"Premium {product_type.replace('_', ' ')} featuring {theme.lower()}. High-quality materials and professional craftsmanship."
        if len(short_description) > 160:
            short_description = f"High-quality custom {product_type.replace('_', ' ')} with premium materials and professional design."
        
        long_description = f"""<h3>Premium Custom {product_type.replace('_', ' ').title()}</h3>
<p>Experience exceptional quality with our custom {product_type.replace('_', ' ')} featuring {theme.lower()}. 
Crafted with premium materials and attention to detail for lasting durability and satisfaction.</p>
<ul>
<li>High-quality materials and construction</li>
<li>Professional-grade printing and finishing</li>
<li>Unique custom design based on your vision</li>
<li>Made to order with careful quality control</li>
</ul>"""
        
        # Generate product tags
        product_tags = [
            {"name": f"Custom {product_type.replace('_', ' ').title()}"},
            {"name": "High Quality"},
            {"name": "Made to Order"}
        ]
        
        # Add theme-based tags
        theme_words = theme.split()
        for word in theme_words[:2]:
            if len(word) > 3:
                product_tags.append({"name": word.title()})
        
        return {
            "title": title,
            "short_description": short_description,
            "long_description": long_description,
            "meta_keywords": top_keywords[:10] if top_keywords else [f"custom {product_type}", "high quality"],
            "product_tags": product_tags[:6],
            "alt_text": f"Custom {product_type.replace('_', ' ')} featuring {theme.lower()}",
            "seo_slug": f"custom-{product_type.replace('_', '-')}-{theme.lower().replace(' ', '-')}"[:50]
        }
    
    def _extract_theme(self, prompt: str) -> str:
        """Extract main theme from user prompt"""
        # Simple theme extraction
        words = [word.strip(".,!?") for word in prompt.split() if len(word) > 3]
        if words:
            if len(words) == 1:
                return f"{words[0]} themed"
            else:
                return f"{' '.join(words[:2])} design"
        return "unique artistic"
    
    def validate_ai_availability(self) -> bool:
        """Check if AI content generation is available"""
        return self.available
    
    def get_generation_status(self) -> Dict[str, Any]:
        """Get status information about content generation capabilities"""
        return {
            "gemini_available": self.client is not None,
            "api_key_configured": bool(os.environ.get("GEMINI_API_KEY")),
            "model_name": "gemini-2.5-pro" if self.client else None,
            "available": self.available
        }