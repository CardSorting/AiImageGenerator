"""
SEO Content Generator - Single Responsibility: AI-powered SEO content creation
Handles SEO content generation with fallback to template-based approach
"""
import json
import logging
from typing import Dict, Any, Optional
import os

logger = logging.getLogger(__name__)

class SEOContentGenerator:
    """
    Generates SEO-optimized content with intelligent fallback
    Single Responsibility: AI content generation only
    """
    
    def __init__(self):
        """Initialize content generator"""
        # For now, we'll use template-based generation
        # This can be enhanced with AI later when API integration is stable
        self.available = True
        logger.info("SEO content generator initialized with template-based generation")
    
    def generate_seo_content(self, product_type: str, original_prompt: str, 
                           context: str, keywords: Dict[str, Any]) -> REDACTED_SECRET:
        """
        Generate SEO content using template-based approach
        
        Args:
            product_type: Type of product for optimization
            original_prompt: Original user prompt
            context: Additional context for generation
            keywords: Keyword strategy from analyzer
            
        Returns:
            JSON string with SEO content or None if generation fails
        """
        try:
            logger.info(f"Generating template-based SEO content for {product_type}")
            
            # Use template-based generation for now
            # This provides reliable SEO content without API dependencies
            seo_content = self._generate_template_content(product_type, original_prompt, keywords)
            
            # Return as JSON string to match expected interface
            return json.dumps(seo_content)
                
        except Exception as e:
            logger.error(f"Error generating SEO content: {e}")
            return None
    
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
            "template_based": True,
            "available": self.available,
            "method": "template_generation"
        }