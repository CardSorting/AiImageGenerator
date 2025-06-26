"""
SEO Optimization Service - Advanced SEO content generation using Gemini AI
Implements industry-standard SEO strategies for product titles, descriptions, and tags
"""
import json
import logging
import asyncio
from typing import Dict, Any, List, Optional, Tuple
from google import genai
from google.genai import types
import os

logger = logging.getLogger(__name__)

class SEOOptimizationService:
    """
    Advanced SEO optimization service using Gemini AI
    Generates SEO-optimized content following industry best practices
    """
    
    def __init__(self, gemini_api_key: REDACTED_SECRET = None):
        """Initialize SEO optimization service with Gemini AI"""
        api_key = gemini_api_key or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Gemini API key is required for SEO optimization")
        
        self.client = genai.Client(api_key=api_key)
        logger.info("SEO optimization service initialized with Gemini AI")
    
    async def optimize_product_seo(self, 
                                   product_type: str,
                                   original_prompt: str,
                                   enhanced_metadata: Optional[Dict[str, Any]] = None,
                                   price: str = "0.00") -> Dict[str, Any]:
        """
        Generate comprehensive SEO-optimized content for a product
        
        Args:
            product_type: Type of product (playmat, shirt, mug, etc.)
            original_prompt: Original image generation prompt
            enhanced_metadata: Enhanced metadata from image analysis
            price: Product price for SEO context
            
        Returns:
            Dictionary with SEO-optimized title, description, tags, and keywords
        """
        try:
            # Generate SEO content using Gemini AI
            seo_content = await self._generate_seo_content(
                product_type, original_prompt, enhanced_metadata, price
            )
            
            # Extract and validate SEO components
            optimized_content = {
                "title": seo_content.get("title", f"Custom {product_type.title()}"),
                "short_description": seo_content.get("short_description", ""),
                "long_description": seo_content.get("long_description", ""),
                "meta_keywords": seo_content.get("meta_keywords", []),
                "product_tags": seo_content.get("product_tags", []),
                "alt_text": seo_content.get("alt_text", ""),
                "seo_slug": seo_content.get("seo_slug", ""),
                "schema_markup": seo_content.get("schema_markup", {}),
                "category_keywords": seo_content.get("category_keywords", [])
            }
            
            logger.info(f"Generated SEO content for {product_type}: {optimized_content['title']}")
            return optimized_content
            
        except Exception as e:
            logger.error(f"Failed to optimize SEO for {product_type}: {e}")
            return self._generate_fallback_seo(product_type, original_prompt)
    
    async def _generate_seo_content(self, 
                                    product_type: str,
                                    original_prompt: str,
                                    enhanced_metadata: Optional[Dict[str, Any]],
                                    price: str) -> Dict[str, Any]:
        """Generate SEO content using Gemini AI with advanced prompt engineering"""
        
        # Build context for SEO optimization
        context = self._build_seo_context(product_type, original_prompt, enhanced_metadata, price)
        
        system_prompt = """You are an expert SEO specialist and e-commerce content creator with deep knowledge of:
- Advanced SEO strategies and search engine algorithms
- E-commerce product optimization best practices
- Consumer psychology and buying behavior
- Keyword research and semantic SEO
- Schema markup and technical SEO
- Conversion rate optimization

Generate highly optimized product content that maximizes search visibility, click-through rates, and conversions.
Focus on:
1. Long-tail keywords with commercial intent
2. Emotional triggers and benefit-focused copy
3. Search volume optimization while maintaining readability
4. Local and niche market targeting
5. Competitive differentiation

Respond with valid JSON only."""

        user_prompt = f"""Create comprehensive SEO-optimized content for this product:

PRODUCT CONTEXT:
{context}

REQUIREMENTS:
1. TITLE (50-60 characters): Include primary keyword, benefit, and differentiator
2. SHORT_DESCRIPTION (150-160 characters): Meta description optimized for CTR
3. LONG_DESCRIPTION (300-500 words): Detailed, keyword-rich HTML content with benefits
4. META_KEYWORDS: 10-15 high-value keywords including long-tail variations
5. PRODUCT_TAGS: 8-12 WooCommerce tags for filtering and discovery
6. ALT_TEXT: Descriptive, keyword-rich image alt text
7. SEO_SLUG: URL-friendly slug with primary keywords
8. SCHEMA_MARKUP: Product schema data for rich snippets
9. CATEGORY_KEYWORDS: Semantic keywords for category optimization

Use advanced SEO strategies:
- Target high-value, low-competition keywords
- Include LSI (Latent Semantic Indexing) keywords
- Optimize for voice search queries
- Include location-based keywords where relevant
- Focus on buyer intent keywords
- Use power words and emotional triggers
- Implement E-A-T (Expertise, Authoritativeness, Trustworthiness) signals

Return ONLY valid JSON with these exact keys:
{{
  "title": "SEO-optimized product title",
  "short_description": "Meta description for search results",
  "long_description": "Detailed HTML product description",
  "meta_keywords": ["keyword1", "keyword2", ...],
  "product_tags": ["tag1", "tag2", ...],
  "alt_text": "Descriptive alt text for images",
  "seo_slug": "url-friendly-slug",
  "schema_markup": {{"@type": "Product", "name": "...", "description": "..."}},
  "category_keywords": ["category_keyword1", "category_keyword2", ...]
}}"""

        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-pro",
                contents=[
                    types.Content(role="user", parts=[types.Part(text=user_prompt)])
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    temperature=0.7,
                    max_output_tokens=2048
                )
            )
            
            if response and response.text:
                # Try to parse JSON with robust error handling
                try:
                    return json.loads(response.text)
                except json.JSONDecodeError as e:
                    REDACTED_SECRETf"Gemini returned malformed JSON: {e}")
                    logger.info("Using fallback SEO content instead")
                    return self._get_fallback_seo_content(product_type, original_prompt)
            else:
                REDACTED_SECRET"Empty response from Gemini AI, using fallback")
                return self._get_fallback_seo_content(product_type, original_prompt)
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}")
            # Return fallback instead of crashing
            return self._get_fallback_seo_content(product_type, original_prompt)
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise
    
    def _build_seo_context(self, 
                          product_type: str,
                          original_prompt: str,
                          enhanced_metadata: Optional[Dict[str, Any]],
                          price: str) -> str:
        """Build comprehensive context for SEO optimization"""
        
        context_parts = [
            f"Product Type: {product_type.title()}",
            f"Price: ${price}",
            f"Original Design Concept: {original_prompt}"
        ]
        
        if enhanced_metadata:
            if enhanced_metadata.get('detected_style'):
                context_parts.append(f"Art Style: {enhanced_metadata['detected_style']}")
            
            if enhanced_metadata.get('dominant_colors'):
                colors = ', '.join(enhanced_metadata['dominant_colors'])
                context_parts.append(f"Dominant Colors: {colors}")
            
            if enhanced_metadata.get('mood'):
                context_parts.append(f"Mood/Atmosphere: {enhanced_metadata['mood']}")
            
            if enhanced_metadata.get('seo_alt_text'):
                context_parts.append(f"Visual Elements: {enhanced_metadata['seo_alt_text']}")
        
        # Add product-specific context
        product_contexts = {
            "playmat": "Gaming accessory for tabletop games, card games, board games. Target: gamers, collectors, hobbyists.",
            "atc": "Artist Trading Card, collectible art card. Target: collectors, artists, trading card enthusiasts.",
            "shirt": "Custom printed t-shirt, wearable art. Target: fashion enthusiasts, art lovers, gift buyers.",
            "hoodie": "Custom printed hoodie, comfortable apparel. Target: streetwear fans, art enthusiasts, casual wear.",
            "phone_case": "Custom phone protection with art design. Target: phone users, tech accessories, personalization.",
            "mug": "Custom ceramic mug with art design. Target: coffee lovers, office workers, gift market.",
            "notebook": "Custom printed notebook, stationery. Target: students, professionals, journal writers.",
            "pinback_button": "Custom pin badge, collectible accessory. Target: collectors, fans, event merchandise."
        }
        
        if product_type in product_contexts:
            context_parts.append(f"Market Context: {product_contexts[product_type]}")
        
        return "\n".join(context_parts)
    
    def _fix_malformed_json(self, json_text: str) -> str:
        """Attempt to fix common JSON malformation issues"""
        try:
            # Fix unescaped quotes in strings
            import re
            
            # Find the long_description field and properly escape its content
            pattern = r'"long_description":\s*"([^"]*(?:\\.[^"]*)*)"'
            
            def escape_content(match):
                content = match.group(1)
                # Properly escape quotes and newlines
                content = content.replace('\\', '\\\\')
                content = content.replace('"', '\\"')
                content = content.replace('\n', '\\n')
                content = content.replace('\r', '\\r')
                content = content.replace('\t', '\\t')
                return f'"long_description": "{content}"'
            
            # Try to fix the JSON
            fixed = re.sub(pattern, escape_content, json_text, flags=re.DOTALL)
            return fixed
            
        except Exception as e:
            REDACTED_SECRETf"Failed to fix malformed JSON: {e}")
            return json_text
    
    def _get_fallback_seo_content(self, product_type: str, original_prompt: str) -> Dict[str, Any]:
        """Generate fallback SEO content when Gemini parsing fails"""
        
        # Product-specific fallback content
        fallback_templates = {
            "playmat": {
                "title": f"Custom Gaming Playmat - {original_prompt[:30]}",
                "short_description": "Premium custom gaming playmat with high-quality rubber base and smooth cloth surface for optimal gaming experience.",
                "long_description": f"<h3>Premium Custom Gaming Playmat</h3><p>Experience superior gaming with our custom playmat featuring original artwork inspired by '{original_prompt}'. Built with professional-grade materials including a non-slip rubber base and smooth cloth surface.</p>",
                "meta_keywords": ["gaming playmat", "custom playmat", "tabletop gaming", "card game mat", "rubber base playmat"],
                "product_tags": [{"name": "Gaming Playmat"}, {"name": "Custom Art"}, {"name": "High Quality"}],
                "alt_text": f"Custom gaming playmat design featuring {original_prompt}",
                "seo_slug": f"custom-gaming-playmat-{original_prompt.lower().replace(' ', '-')[:30]}"
            },
            "atc": {
                "title": f"Artist Trading Card - {original_prompt[:35]}",
                "short_description": "Premium artist trading card featuring original custom artwork. Perfect for collectors and trading card enthusiasts.",
                "long_description": f"<h3>Premium Artist Trading Card</h3><p>Collectible artist trading card with original artwork inspired by '{original_prompt}'. High-quality print on premium cardstock.</p>",
                "meta_keywords": ["artist trading card", "ATC", "collectible card", "custom art card"],
                "product_tags": [{"name": "Artist Trading Card"}, {"name": "Collectible"}, {"name": "Custom Art"}],
                "alt_text": f"Artist trading card featuring {original_prompt}",
                "seo_slug": f"artist-trading-card-{original_prompt.lower().replace(' ', '-')[:30]}"
            }
        }
        
        # Get template for product type or use playmat as default
        template = fallback_templates.get(product_type, fallback_templates["playmat"])
        
        logger.info(f"Using fallback SEO content for {product_type}")
        return template
    
    def _generate_fallback_seo(self, product_type: str, original_prompt: str) -> Dict[str, Any]:
        """Generate basic SEO content as fallback when AI fails"""
        
        product_name = product_type.replace('_', ' ').title()
        truncated_prompt = original_prompt[:30] + "..." if len(original_prompt) > 30 else original_prompt
        
        return {
            "title": f"Custom {product_name} - Unique Design Art",
            "short_description": f"Premium custom {product_name.lower()} with unique artistic design. High-quality materials and vibrant colors.",
            "long_description": f"<p>Transform your style with this custom {product_name.lower()} featuring an exclusive artistic design. Crafted with premium materials for lasting quality and vibrant colors that won't fade.</p>",
            "meta_keywords": [
                f"custom {product_name.lower()}",
                f"{product_name.lower()} design",
                "unique art",
                "custom print",
                "personalized gift"
            ],
            "product_tags": [
                {"name": "Custom"},
                {"name": "Art"},
                {"name": "Design"},
                {"name": "Unique"}
            ],
            "alt_text": f"Custom {product_name.lower()} with artistic design",
            "seo_slug": f"custom-{product_type.replace('_', '-')}-art-design",
            "schema_markup": {
                "@type": "Product",
                "name": f"Custom {product_name}",
                "description": f"Custom {product_name.lower()} with unique artistic design"
            },
            "category_keywords": [f"{product_name.lower()}", "custom", "art", "design"]
        }
    
    def get_seo_recommendations(self, product_type: str) -> Dict[str, List[str]]:
        """Get SEO recommendations for specific product types"""
        
        recommendations = {
            "playmat": {
                "primary_keywords": ["gaming playmat", "custom playmat", "tabletop gaming mat"],
                "long_tail_keywords": ["custom gaming playmat design", "personalized tabletop playmat", "mtg playmat custom art"],
                "competitor_keywords": ["ultra pro playmat", "gaming mat custom", "tcg playmat"],
                "local_keywords": ["gaming playmat near me", "custom playmat printing"]
            },
            "shirt": {
                "primary_keywords": ["custom t-shirt", "printed shirt", "art shirt"],
                "long_tail_keywords": ["custom graphic t-shirt design", "personalized art shirt", "unique printed tee"],
                "competitor_keywords": ["custom ink shirt", "design your shirt", "art clothing"],
                "local_keywords": ["custom shirt printing", "local t-shirt printing"]
            },
            "mug": {
                "primary_keywords": ["custom mug", "personalized mug", "art mug"],
                "long_tail_keywords": ["custom printed coffee mug", "personalized ceramic mug design", "unique art coffee cup"],
                "competitor_keywords": ["shutterfly mug", "vistaprint mug", "custom mug printing"],
                "local_keywords": ["custom mug near me", "local mug printing"]
            }
        }
        
        return recommendations.get(product_type, {
            "primary_keywords": [f"custom {product_type}", f"personalized {product_type}"],
            "long_tail_keywords": [f"custom {product_type} design", f"unique {product_type} art"],
            "competitor_keywords": [f"{product_type} printing", f"custom {product_type} online"],
            "local_keywords": [f"custom {product_type} near me"]
        })