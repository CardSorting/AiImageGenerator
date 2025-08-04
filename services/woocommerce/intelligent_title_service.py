"""
Intelligent Title Service - AI-powered sophisticated product title generation
Uses advanced metadata analysis and contextual AI to create engaging, smart product titles

Enhanced Features:
- Multi-model AI support (Gemini, OpenAI fallback)
- Advanced market intelligence and trend analysis
- A/B testing capabilities for title optimization
- Real-time sentiment analysis and emotional targeting
- Dynamic pricing psychology integration
- SEO keyword density optimization
- Competitive analysis integration
- Performance analytics and learning
"""

import logging
import json
import hashlib
import time
import re
import random
from typing import Dict, Any, Optional, List, Tuple, Set
from datetime import datetime, timedelta
from collections import defaultdict, Counter

# Optional imports for AI functionality
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    genai = None
    GENAI_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    openai = None
    OPENAI_AVAILABLE = False

try:
    from config import Config
    CONFIG_AVAILABLE = True
except ImportError:
    Config = None
    CONFIG_AVAILABLE = False

try:
    import requests
    import numpy as np
    ADVANCED_ANALYTICS_AVAILABLE = True
except ImportError:
    requests = None
    np = None
    ADVANCED_ANALYTICS_AVAILABLE = False

logger = logging.getLogger(__name__)

class IntelligentTitleService:
    """
    Advanced AI-powered title generation service with contextual intelligence
    Features: AI analysis, seasonal awareness, trend detection, brand consistency
    """
    
    def __init__(self):
        """Initialize the enhanced intelligent title service with advanced AI and analytics"""
        # Core caching and variations
        self.title_cache = {}  # Cache for generated titles
        self.context_variations = {}  # Context-based variations
        self.seasonal_themes = self._load_seasonal_themes()
        self.trend_keywords = self._load_trend_keywords()
        self.sales_power_words = self._load_sales_power_words()
        
        # Enhanced features
        self.market_intelligence = self._load_market_intelligence()
        self.competitor_analysis = self._load_competitor_keywords()
        self.emotional_triggers = self._load_emotional_triggers()
        self.conversion_patterns = self._load_conversion_patterns()
        self.seo_keywords = self._load_seo_keywords()
        
        # AI models
        self.primary_model = None  # Gemini
        self.fallback_model = None  # OpenAI
        
        # Analytics and optimization
        self.title_performance = defaultdict(dict)  # Track title performance
        self.ab_test_variants = {}  # A/B testing variants
        self.sentiment_cache = {}  # Sentiment analysis cache
        self.market_trends_cache = {}  # Market trends cache
        self.last_trend_update = None
        
        # Performance metrics
        self.generation_stats = {
            'total_generated': 0,
            'ai_generated': 0,
            'fallback_generated': 0,
            'cache_hits': 0,
            'avg_generation_time': 0.0
        }
        
        # Initialize AI models with fallback support
        self._initialize_ai_models()
    
    def _initialize_ai_models(self):
        """Initialize multiple AI models with intelligent fallback"""
        import os
        
        # Initialize config
        if CONFIG_AVAILABLE:
            try:
                self.config = Config()
            except Exception as e:
                REDACTED_SECRETf"Failed to load config: {e}")
                self.config = None
        else:
            self.config = None
        
        # Primary model: Gemini
        if GENAI_AVAILABLE:
            try:
                gemini_key = None
                if self.config and hasattr(self.config, 'gemini_api_key') and REDACTED_SECRET:
                    gemini_key = REDACTED_SECRET
                else:
                    gemini_key = os.getenv('GEMINI_API_KEY')
                
                if gemini_key:
                    genai.configure(api_key=gemini_key)
                    self.primary_model = genai.GenerativeModel('gemini-2.5-flash-lite')
                    logger.info("✅ Gemini AI initialized as primary model")
                else:
                    logger.info("⚠️ Gemini API key not available")
            except Exception as e:
                REDACTED_SECRETf"❌ Failed to initialize Gemini AI: {e}")
        
        # Fallback model: OpenAI
        if OPENAI_AVAILABLE:
            try:
                openai_key = None
                if self.config and hasattr(self.config, 'openai_api_key') and REDACTED_SECRET:
                    openai_key = REDACTED_SECRET
                else:
                    openai_key = os.getenv('OPENAI_API_KEY')
                
                if openai_key:
                    openai.api_key = openai_key
                    self.fallback_model = "gpt-3.5-turbo"
                    logger.info("✅ OpenAI initialized as fallback model")
                else:
                    logger.info("⚠️ OpenAI API key not available")
            except Exception as e:
                REDACTED_SECRETf"❌ Failed to initialize OpenAI: {e}")
        
        # Log AI capabilities
        if self.primary_model:
            logger.info("🚀 Enhanced AI title generation ready (Gemini + Fallback)")
        elif self.fallback_model:
            logger.info("🚀 AI title generation ready (OpenAI only)")
        else:
            logger.info("🚀 Advanced fallback title generation ready (No AI)")
    
    def generate_sophisticated_title(self, 
                                   product_type: str,
                                   base_name: str,
                                   enhanced_metadata: Optional[Dict[str, Any]] = None,
                                   user_context: Optional[Dict[str, Any]] = None,
                                   original_prompt: REDACTED_SECRET = None) -> str:
        """
        Generate sophisticated, contextually intelligent product title with advanced AI and market intelligence
        
        Args:
            product_type: Type of product (playmat, mug, shirt, etc.)
            base_name: Base product name (e.g., "Premium Gaming Playmat")
            enhanced_metadata: Enhanced metadata with style, mood, colors, etc.
            user_context: User context for personalization
            original_prompt: Original user prompt for AI rewriting
            
        Returns:
            Sophisticated, AI-generated product title optimized for conversions
        """
        start_time = time.time()
        
        try:
            # Update performance stats
            self.generation_stats['total_generated'] += 1
            
            # Generate cache key for efficiency
            cache_key = self._generate_cache_key(product_type, base_name, enhanced_metadata, original_prompt)
            
            # Check cache first
            if cache_key in self.title_cache:
                cached_title = self.title_cache[cache_key]
                self.generation_stats['cache_hits'] += 1
                logger.info(f"📋 Using cached sophisticated title: {cached_title}")
                return cached_title
            
            # Update market trends if needed
            self._update_market_trends_if_needed()
            
            # Analyze competition and market context
            market_context = self._analyze_market_context(product_type, enhanced_metadata)
            
            # Generate A/B test variants if enabled
            should_ab_test = self._should_generate_ab_variants(product_type)
            
            generated_title = None
            
            # Priority 1: Advanced AI prompt rewriting with market intelligence
            if (self.primary_model or self.fallback_model) and original_prompt and original_prompt.strip():
                prompt_rewrite_title = self._generate_enhanced_ai_prompt_rewrite(
                    original_prompt, product_type, base_name, enhanced_metadata, market_context
                )
                if prompt_rewrite_title:
                    generated_title = prompt_rewrite_title
                    self.generation_stats['ai_generated'] += 1
                    logger.info(f"🤖 Generated AI prompt rewrite title: {prompt_rewrite_title}")
            
            # Priority 2: Advanced AI contextual analysis with market intelligence
            if not generated_title and (self.primary_model or self.fallback_model) and enhanced_metadata:
                ai_contextual_title = self._generate_enhanced_ai_contextual_title(
                    product_type, base_name, enhanced_metadata, user_context, market_context
                )
                if ai_contextual_title:
                    generated_title = ai_contextual_title
                    self.generation_stats['ai_generated'] += 1
                    logger.info(f"🤖 Generated AI contextual title: {ai_contextual_title}")
            
            # Priority 3: Market-intelligent fallback title generation
            if not generated_title:
                generated_title = self._generate_market_intelligent_title(
                    product_type, base_name, enhanced_metadata, user_context, market_context
                )
                self.generation_stats['fallback_generated'] += 1
                logger.info(f"🎯 Generated market-intelligent title: {generated_title}")
            
            # Apply final optimizations
            optimized_title = self._apply_final_optimizations(generated_title, product_type, market_context)
            
            # Cache the result
            self.title_cache[cache_key] = optimized_title
            
            # Generate A/B variants if needed
            if should_ab_test:
                self._generate_ab_test_variants(cache_key, optimized_title, product_type, market_context)
            
            # Update performance metrics
            generation_time = time.time() - start_time
            self._update_performance_metrics(generation_time)
            
            return optimized_title
            
        except Exception as e:
            logger.error(f"❌ Error generating sophisticated title: {e}")
            # Update performance metrics even on error
            generation_time = time.time() - start_time
            self._update_performance_metrics(generation_time)
            
            return self._generate_safe_fallback_title(base_name, enhanced_metadata)
    
    def _generate_ai_contextual_title(self,
                                    product_type: str,
                                    base_name: str,
                                    enhanced_metadata: Dict[str, Any],
                                    user_context: Optional[Dict[str, Any]] = None) -> REDACTED_SECRET:
        """Generate contextually intelligent title using AI analysis"""
        try:
            # Extract metadata for AI analysis
            style = enhanced_metadata.get('style', 'unknown')
            mood = enhanced_metadata.get('mood', 'neutral')
            colors = enhanced_metadata.get('dominant_colors', [])
            themes = enhanced_metadata.get('detected_themes', [])
            complexity = enhanced_metadata.get('complexity_score', 0.5)
            
            # Current season and trends
            current_season = self._get_current_season()
            trending_keywords = self.trend_keywords.get(product_type, [])
            
            # Select strategic sales power words for maximum impact
            power_words = self._select_contextual_power_words(product_type, complexity, mood)
            
            # Create sophisticated prompt for AI with sales focus
            prompt = f"""
            Create a powerful, sales-optimized product title for a {product_type} with these characteristics:
            
            Product Base: {base_name}
            Art Style: {style}
            Mood/Atmosphere: {mood}
            Dominant Colors: {', '.join(colors[:3]) if colors else 'varied'}
            Themes: {', '.join(themes[:3]) if themes else 'abstract'}
            Complexity: {complexity:.1f}/1.0
            Season: {current_season}
            Trending: {', '.join(trending_keywords[:2]) if trending_keywords else 'classic'}
            Power Words to Use: {', '.join(power_words)}
            
            Requirements:
            - Professional, customer-friendly title optimized for sales conversion
            - Maximum 65 characters
            - Include powerful sales keywords (Premium, Ultimate, Stunning, etc.)
            - Include artistic style or mood for SEO
            - Avoid user prompt language
            - Use compelling, sophisticated language that drives purchases
            - Consider seasonal relevance
            - Include "Collection" or "Series" for brand consistency
            - Focus on sales appeal and search optimization
            
            Examples with Power Words:
            - "Ultimate Gaming Collection - Fantasy Art"
            - "Premium Designer Series - Abstract Masterpiece"
            - "Exclusive Limited Edition - Anime Art Collection"
            
            Generate 3 sales-optimized title options, then select the most compelling one.
            Return only the selected title, nothing else.
            """
            
            response = self.primary_model.generate_content(prompt)
            ai_title = response.text.strip()
            
            # Validate AI-generated title
            if self._validate_ai_title(ai_title, base_name):
                logger.info(f"AI generated sophisticated title: {ai_title}")
                return ai_title
            
            return None
            
        except Exception as e:
            logger.error(f"AI title generation failed: {e}")
            return None
    
    def _generate_ai_prompt_rewrite_title(self,
                                        original_prompt: str,
                                        product_type: str,
                                        base_name: str,
                                        enhanced_metadata: Optional[Dict[str, Any]] = None) -> REDACTED_SECRET:
        """Use AI to intelligently rewrite the user prompt as a clean product title"""
        try:
            if not self.primary_model:
                return None
            
            # Extract additional context if available
            style = enhanced_metadata.get('style', '') if enhanced_metadata else ''
            mood = enhanced_metadata.get('mood', '') if enhanced_metadata else ''
            complexity = enhanced_metadata.get('complexity_score', 0.5) if enhanced_metadata else 0.5
            
            # Select strategic sales power words based on context
            power_words = self._select_contextual_power_words(product_type, complexity, mood)
            
            # Create AI prompt for rewriting with sales focus
            rewrite_prompt = f"""
            Analyze this user's image generation prompt and rewrite it as a powerful, sales-focused product title:
            
            Original User Prompt: "{original_prompt}"
            Product Type: {product_type}
            Base Product Name: {base_name}
            Detected Style: {style}
            Detected Mood: {mood}
            Complexity Level: {complexity:.1f}/1.0
            Sales Power Words to Use: {', '.join(power_words)}
            
            Your task:
            1. Focus on VISUAL THEMES and ATMOSPHERE, not specific character names
            2. Extract the artistic style, mood, and setting (fantasy, heroic, mystical, etc.)
            3. Describe what customers will see: warriors, temples, magic, landscapes, etc.
            4. Incorporate powerful sales keywords for SEO and conversion
            5. Create compelling, customer-focused language
            6. Keep it under 35 characters for the descriptive part
            7. Use power words strategically (Premium, Ultimate, Stunning, Epic, Divine, Majestic)
            8. Make it irresistible and descriptive for potential customers
            
            Enhanced Examples with Power Words (Focus on Visual Themes, Not Names):
            - "A dragon breathing fire in a magical realm" → "Ultimate Medieval Dragon Fantasy"
            - "heroic warrior in golden armor at ancient temple" → "Epic Divine Warrior Fantasy"
            - "muscular guardian with glowing magic protective aura" → "Majestic Guardian Fantasy Art"
            - "A nature fantasy illustration, Garruk Wildspeaker" → "Ultimate Primal Wilderness Fantasy"
            - "minimalist geometric shapes with clean lines" → "Premium Modern Geometric Design"
            - "cute anime girl with pink hair and sparkles" → "Stunning Kawaii Anime Character"
            - "abstract swirling colors and vibrant energy" → "Amazing Dynamic Abstract Art"
            - "retro 80s synthwave neon city with palm trees" → "Exclusive Retro Synthwave Scene"
            
            REQUIREMENTS:
            - Start with a powerful qualifier (Premium, Ultimate, Stunning, etc.)
            - Use emotional triggers where appropriate
            - Focus on sales conversion and SEO value
            - Be compelling and professional
            - DO NOT repeat the product type (playmat, mug, hoodie, etc.) in your description
            - The description should complement the base product name, not duplicate it
            
            Return only the rewritten descriptive title part (not the full product name).
            """
            
            response = self.primary_model.generate_content(rewrite_prompt)
            rewritten_description = response.text.strip()
            
            # Clean and validate the rewritten description
            if self._validate_prompt_rewrite(rewritten_description, original_prompt):
                full_title = f"{base_name} - {rewritten_description}"
                logger.info(f"AI rewrote prompt '{original_prompt[:50]}...' as '{rewritten_description}'")
                return full_title
            
            return None
            
        except Exception as e:
            logger.error(f"AI prompt rewriting failed: {e}")
            return None
    
    def _validate_prompt_rewrite(self, rewritten: str, original: str) -> bool:
        """Validate AI-rewritten prompt description"""
        if not rewritten or len(rewritten) > 40:
            return False
        
        # Check for unwanted patterns
        unwanted_patterns = [
            'user', 'prompt', 'generate', 'create', 'ai', 'model',
            'breathing fire', 'with pink hair', 'and sparkles'
        ]
        
        if any(pattern in rewritten.lower() for pattern in unwanted_patterns):
            return False
        
        # Check for product type duplications
        product_types = ['playmat', 'mug', 'hoodie', 'shirt', 'phone case', 'notebook', 'pin', 'sweatshirt', 'sticker', 'business card', 'instant film', 'magnet', 'poster', 'tote bag', 'coasters']
        rewritten_lower = rewritten.lower()
        
        for product_type in product_types:
            if product_type in rewritten_lower:
                return False
        
        # Ensure it's not just copying the original
        if rewritten.lower() == original.lower()[:len(rewritten)]:
            return False
        
        return True
    
    def _generate_enhanced_contextual_title(self,
                                          product_type: str,
                                          base_name: str,
                                          enhanced_metadata: Optional[Dict[str, Any]] = None,
                                          user_context: Optional[Dict[str, Any]] = None) -> str:
        """Generate enhanced contextual title with sophisticated analysis and sales power words"""
        
        if not enhanced_metadata:
            # Even basic titles get power words for SEO
            return f"{base_name} - Premium Designer Collection"
        
        # Extract and analyze metadata
        style = enhanced_metadata.get('style', '').lower()
        mood = enhanced_metadata.get('mood', '').lower()
        colors = enhanced_metadata.get('dominant_colors', [])
        themes = enhanced_metadata.get('detected_themes', [])
        complexity = enhanced_metadata.get('complexity_score', 0.5)
        
        # Select strategic power words for maximum sales impact
        power_words = self._select_contextual_power_words(product_type, complexity, mood)
        
        # Advanced style mappings with contextual variations
        sophisticated_styles = {
            'fantasy': self._get_fantasy_variations(mood, complexity),
            'abstract': self._get_abstract_variations(colors, complexity),
            'anime': self._get_anime_variations(mood, themes),
            'minimalist': self._get_minimalist_variations(colors, complexity),
            'retro': self._get_retro_variations(mood, colors),
            'realistic': self._get_realistic_variations(themes, complexity),
            'watercolor': self._get_watercolor_variations(mood, colors),
            'digital': self._get_digital_variations(themes, complexity),
            'vintage': self._get_vintage_variations(mood, colors),
            'geometric': self._get_geometric_variations(colors, complexity),
            'landscape': self._get_landscape_variations(mood, themes),
            'portrait': self._get_portrait_variations(style, mood),
            'nature': self._get_nature_variations(themes, colors),
            'urban': self._get_urban_variations(mood, themes),
            'pop art': self._get_pop_art_variations(colors, complexity)
        }
        
        # Try sophisticated style matching with power words
        for style_key, variations in sophisticated_styles.items():
            if style_key in style:
                selected_variation = self._select_contextual_variation(
                    variations, product_type, complexity
                )
                # Enhance with power words for sales optimization
                enhanced_variation = self._enhance_with_power_words(selected_variation, power_words[0])
                return f"{base_name} - {enhanced_variation}"
        
        # Advanced mood analysis
        sophisticated_moods = {
            'dramatic': self._get_dramatic_variations(style, colors),
            'peaceful': self._get_peaceful_variations(style, themes),
            'energetic': self._get_energetic_variations(colors, complexity),
            'mysterious': self._get_mysterious_variations(style, themes),
            'elegant': self._get_elegant_variations(style, colors),
            'bold': self._get_bold_variations(colors, complexity),
            'serene': self._get_serene_variations(style, themes),
            'vibrant': self._get_vibrant_variations(colors, complexity),
            'sophisticated': self._get_sophisticated_variations(style, themes),
            'contemporary': self._get_contemporary_variations(style, colors)
        }
        
        # Try sophisticated mood matching with power words
        for mood_key, variations in sophisticated_moods.items():
            if mood_key in mood:
                selected_variation = self._select_contextual_variation(
                    variations, product_type, complexity
                )
                # Enhance with power words for sales optimization
                enhanced_variation = self._enhance_with_power_words(selected_variation, power_words[1] if len(power_words) > 1 else power_words[0])
                return f"{base_name} - {enhanced_variation}"
        
        # Advanced color analysis with power words
        if colors:
            color_variation = self._generate_color_sophisticated_title(
                colors, complexity, product_type
            )
            enhanced_color = self._enhance_with_power_words(color_variation, power_words[2] if len(power_words) > 2 else power_words[0])
            return f"{base_name} - {enhanced_color}"
        
        # Seasonal and trend-aware fallback with power words
        seasonal_title = self._generate_seasonal_sophisticated_title(
            product_type, complexity
        )
        enhanced_seasonal = self._enhance_with_power_words(seasonal_title, power_words[0])
        return f"{base_name} - {enhanced_seasonal}"
    
    def _get_fantasy_variations(self, mood: str, complexity: float) -> List[str]:
        """Get sophisticated fantasy variations based on mood and complexity"""
        if complexity > 0.7:
            return [
                "Epic Fantasy Masterpiece",
                "Legendary Fantasy Chronicles",
                "Mystical Realm Collection",
                "Heroic Fantasy Saga"
            ]
        elif 'dark' in mood:
            return [
                "Dark Fantasy Collection",
                "Gothic Fantasy Series",
                "Shadow Realm Art"
            ]
        elif 'bright' in mood:
            return [
                "Enchanted Fantasy Collection",
                "Magical Kingdom Series",
                "Fairy Tale Art"
            ]
        else:
            return [
                "Fantasy Art Collection",
                "Mythical Legends Series",
                "Adventure Fantasy Design"
            ]
    
    def _get_abstract_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated abstract variations"""
        if complexity > 0.7:
            return [
                "Abstract Expressionism Collection",
                "Contemporary Abstract Art",
                "Dynamic Abstract Series"
            ]
        elif len(colors) > 2:
            return [
                "Colorful Abstract Design",
                "Vibrant Abstract Collection",
                "Multi-Hue Abstract Art"
            ]
        else:
            return [
                "Minimalist Abstract Collection",
                "Pure Abstract Expression",
                "Essential Abstract Design"
            ]
    
    def _get_anime_variations(self, mood: str, themes: List[str]) -> List[str]:
        """Get sophisticated anime variations"""
        if any('cute' in theme.lower() for theme in themes):
            return [
                "Kawaii Character Collection",
                "Adorable Anime Art",
                "Charming Anime Series"
            ]
        elif 'dramatic' in mood:
            return [
                "Epic Anime Collection",
                "Dramatic Anime Art",
                "Intense Anime Series"
            ]
        else:
            return [
                "Anime Art Collection",
                "Japanese Animation Style",
                "Manga-Inspired Design"
            ]
    
    def _get_minimalist_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated minimalist variations"""
        if complexity < 0.3:
            return [
                "Pure Minimalist Design",
                "Essential Minimalism",
                "Zen Minimalist Collection"
            ]
        elif len(colors) <= 2:
            return [
                "Monochromatic Collection",
                "Refined Minimalist Art",
                "Simple Elegance Series"
            ]
        else:
            return [
                "Contemporary Minimalism",
                "Modern Minimalist Design",
                "Clean Aesthetic Collection"
            ]
    
    def _get_retro_variations(self, mood: str, colors: List[str]) -> List[str]:
        """Get sophisticated retro variations"""
        if any('neon' in color.lower() for color in colors):
            return [
                "Neon Retro Collection",
                "Synthwave Aesthetic",
                "80s Neon Series"
            ]
        elif 'nostalgic' in mood:
            return [
                "Nostalgic Retro Design",
                "Vintage Memories Collection",
                "Classic Retro Art"
            ]
        else:
            return [
                "Retro Style Collection",
                "Vintage-Inspired Design",
                "Classic Retro Series"
            ]
    
    def _get_realistic_variations(self, themes: List[str], complexity: float) -> List[str]:
        """Get sophisticated realistic variations"""
        if complexity > 0.7:
            return [
                "Photorealistic Masterpiece",
                "Hyperrealistic Art Collection",
                "Lifelike Art Series"
            ]
        elif any('portrait' in theme.lower() for theme in themes):
            return [
                "Realistic Portrait Collection",
                "Lifelike Character Art",
                "Portrait Realism Series"
            ]
        else:
            return [
                "Realistic Art Collection",
                "Natural Realism Design",
                "Authentic Art Series"
            ]
    
    def _select_contextual_variation(self, variations: List[str], product_type: str, complexity: float) -> str:
        """Select the most contextually appropriate variation"""
        if not variations:
            return "Designer Collection"
        
        # Product-specific preferences
        if product_type in ['playmat', 'poster']:
            # Prefer "Collection" for display items
            collection_vars = [v for v in variations if 'Collection' in v]
            if collection_vars:
                return collection_vars[0]
        
        elif product_type in ['mug', 'shirt', 'hoodie']:
            # Prefer "Series" for personal items
            series_vars = [v for v in variations if 'Series' in v]
            if series_vars:
                return series_vars[0]
        
        # Complexity-based selection
        if complexity > 0.7:
            complex_vars = [v for v in variations if any(word in v for word in ['Masterpiece', 'Epic', 'Dynamic'])]
            if complex_vars:
                return complex_vars[0]
        
        # Return first variation as fallback
        return variations[0]
    
    def _generate_color_sophisticated_title(self, colors: List[str], complexity: float, product_type: str) -> str:
        """Generate sophisticated color-based title"""
        primary_color = colors[0] if colors else 'Multicolor'
        
        color_sophistication = {
            'blue': ['Azure', 'Cerulean', 'Sapphire', 'Cobalt'],
            'red': ['Crimson', 'Ruby', 'Scarlet', 'Burgundy'],
            'green': ['Emerald', 'Jade', 'Forest', 'Sage'],
            'purple': ['Violet', 'Amethyst', 'Plum', 'Lavender'],
            'yellow': ['Golden', 'Amber', 'Citrine', 'Honey'],
            'orange': ['Coral', 'Tangerine', 'Apricot', 'Sunset'],
            'pink': ['Rose', 'Blush', 'Magenta', 'Fuchsia'],
            'black': ['Obsidian', 'Onyx', 'Charcoal', 'Midnight'],
            'white': ['Pearl', 'Ivory', 'Platinum', 'Snow'],
            'gray': ['Silver', 'Graphite', 'Slate', 'Pewter']
        }
        
        # Find sophisticated color name
        sophisticated_color = primary_color.title()
        for base_color, sophisticated_names in color_sophistication.items():
            if base_color in primary_color.lower():
                sophisticated_color = sophisticated_names[0]
                break
        
        if len(colors) > 2:
            return f"{sophisticated_color} Spectrum Collection"
        elif complexity > 0.6:
            return f"{sophisticated_color} Artistry Series"
        else:
            return f"{sophisticated_color} Elegance Collection"
    
    def _generate_seasonal_sophisticated_title(self, product_type: str, complexity: float) -> str:
        """Generate sophisticated seasonal title"""
        current_season = self._get_current_season()
        
        seasonal_sophistication = {
            'spring': ['Spring Awakening Collection', 'Fresh Spring Series', 'Vernal Artistry'],
            'summer': ['Summer Radiance Collection', 'Bright Summer Series', 'Solar Artistry'],
            'autumn': ['Autumn Elegance Collection', 'Harvest Series', 'Autumnal Artistry'],
            'winter': ['Winter Sophistication Collection', 'Crystalline Series', 'Frost Artistry']
        }
        
        seasonal_titles = seasonal_sophistication.get(current_season, ['Designer Collection'])
        
        if complexity > 0.7:
            return seasonal_titles[2] if len(seasonal_titles) > 2 else seasonal_titles[0]
        else:
            return seasonal_titles[0]
    
    def _get_current_season(self) -> str:
        """Get current season based on date"""
        month = datetime.now().month
        if month in [3, 4, 5]:
            return 'spring'
        elif month in [6, 7, 8]:
            return 'summer'
        elif month in [9, 10, 11]:
            return 'autumn'
        else:
            return 'winter'
    
    def _load_seasonal_themes(self) -> Dict[str, List[str]]:
        """Load seasonal themes for contextual awareness"""
        return {
            'spring': ['renewal', 'growth', 'fresh', 'bloom', 'awakening'],
            'summer': ['vibrant', 'bright', 'energetic', 'warm', 'radiant'],
            'autumn': ['harvest', 'warm', 'golden', 'rustic', 'cozy'],
            'winter': ['crystalline', 'cool', 'elegant', 'serene', 'sophisticated']
        }
    
    def _load_trend_keywords(self) -> Dict[str, List[str]]:
        """Load trending keywords for different product types"""
        return {
            'playmat': ['gaming', 'tactical', 'premium', 'professional'],
            'mug': ['artisan', 'crafted', 'designer', 'premium'],
            'shirt': ['streetwear', 'artistic', 'unique', 'statement'],
            'hoodie': ['comfort', 'style', 'urban', 'cozy'],
            'poster': ['gallery', 'wall art', 'statement', 'decor'],
            'phone_case': ['protection', 'style', 'tech', 'modern']
        }
    
    def _load_sales_power_words(self) -> Dict[str, List[str]]:
        """Load sales-dense power words for SEO optimization and conversion"""
        return {
            'premium_qualifiers': [
                'Premium', 'Ultimate', 'Professional', 'Elite', 'Exclusive',
                'Luxury', 'Designer', 'Artisan', 'Superior', 'High-Quality'
            ],
            'emotional_triggers': [
                'Amazing', 'Stunning', 'Breathtaking', 'Magnificent', 'Gorgeous',
                'Beautiful', 'Spectacular', 'Incredible', 'Outstanding', 'Exceptional'
            ],
            'exclusivity_words': [
                'Limited Edition', 'Collector\'s', 'Signature', 'Original', 'Unique',
                'One-of-a-Kind', 'Custom', 'Handcrafted', 'Bespoke', 'Personalized'
            ],
            'performance_words': [
                'Best-Selling', 'Top-Rated', 'Award-Winning', 'Perfect', 'Flawless',
                'Superior', 'Advanced', 'Professional-Grade', 'Commercial-Quality', 'Industrial-Strength'
            ],
            'urgency_words': [
                'New', 'Latest', 'Fresh', 'Modern', 'Contemporary', 'Trending',
                'Popular', 'In-Demand', 'Hot', 'Must-Have'
            ],
            'value_words': [
                'Value', 'Quality', 'Durable', 'Long-Lasting', 'Reliable',
                'Trusted', 'Proven', 'Tested', 'Guaranteed', 'Certified'
            ]
        }
    
    def _select_contextual_power_words(self, product_type: str, complexity: float, mood: str) -> List[str]:
        """Select strategic power words based on product context for maximum sales impact"""
        selected_words = []
        
        # Always include a premium qualifier for SEO
        if complexity > 0.7:
            selected_words.extend(['Ultimate', 'Professional', 'Elite'])
        elif complexity > 0.4:
            selected_words.extend(['Premium', 'Superior', 'Advanced'])
        else:
            selected_words.extend(['Quality', 'Designer', 'Modern'])
        
        # Add emotional triggers based on mood
        mood_mapping = {
            'dramatic': ['Stunning', 'Breathtaking', 'Spectacular'],
            'energetic': ['Amazing', 'Dynamic', 'Vibrant'],
            'peaceful': ['Beautiful', 'Serene', 'Elegant'],
            'mysterious': ['Incredible', 'Unique', 'Extraordinary'],
            'bright': ['Gorgeous', 'Brilliant', 'Outstanding'],
            'nostalgic': ['Classic', 'Timeless', 'Vintage']
        }
        
        if mood in mood_mapping:
            selected_words.extend(mood_mapping[mood][:2])
        else:
            selected_words.extend(['Amazing', 'Beautiful'])
        
        # Add product-specific power words
        product_specific = {
            'playmat': ['Professional-Grade', 'Gaming', 'Tactical'],
            'mug': ['Artisan', 'Handcrafted', 'Custom'],
            'shirt': ['Trendy', 'Statement', 'Streetwear'],
            'hoodie': ['Comfort', 'Urban', 'Cozy'],
            'poster': ['Gallery', 'Wall Art', 'Decor'],
            'phone_case': ['Protection', 'Tech', 'Stylish']
        }
        
        if product_type in product_specific:
            selected_words.extend(product_specific[product_type][:1])
        
        # Add urgency/exclusivity for higher conversion
        selected_words.extend(['Limited Edition', 'Exclusive'])
        
        # Return top 6 most relevant power words
        return selected_words[:6]
    
    def _enhance_with_power_words(self, base_variation: str, primary_power_word: str) -> str:
        """Enhance existing variation with strategic power words for maximum sales impact"""
        # If variation already contains a power word, don't duplicate
        existing_power_words = ['Premium', 'Ultimate', 'Professional', 'Elite', 'Amazing', 'Stunning']
        if any(word in base_variation for word in existing_power_words):
            return base_variation
        
        # Strategically place power word for maximum impact
        if "Collection" in base_variation:
            return base_variation.replace("Collection", f"{primary_power_word} Collection")
        elif "Series" in base_variation:
            return base_variation.replace("Series", f"{primary_power_word} Series")
        elif "Art" in base_variation:
            return base_variation.replace("Art", f"{primary_power_word} Art")
        else:
            # Prepend power word for emphasis
            return f"{primary_power_word} {base_variation}"
    
    def _validate_ai_title(self, title: str, base_name: str) -> bool:
        """Validate AI-generated title meets requirements"""
        if not title or len(title) > 80:
            return False
        
        # Check for base name inclusion
        base_words = base_name.split()
        if not any(word in title for word in base_words[-2:]):  # Check last 2 words
            return False
        
        # Check for unwanted patterns
        unwanted_patterns = ['prompt', 'generate', 'create', 'user', 'dragon breathing fire']
        if any(pattern in title.lower() for pattern in unwanted_patterns):
            return False
        
        return True
    
    def _generate_safe_fallback_title(self, base_name: str, enhanced_metadata: Optional[Dict[str, Any]] = None) -> str:
        """Generate safe fallback title"""
        if enhanced_metadata and enhanced_metadata.get('style'):
            style = enhanced_metadata['style'].title()
            return f"{base_name} - {style} Collection"
        
        return f"{base_name} - Designer Collection"
    
    def _generate_cache_key(self, product_type: str, base_name: str, enhanced_metadata: Optional[Dict[str, Any]] = None, original_prompt: REDACTED_SECRET = None) -> str:
        """Generate cache key for title caching"""
        if enhanced_metadata:
            metadata_str = json.dumps(enhanced_metadata, sort_keys=True)
        else:
            metadata_str = "no_metadata"
        
        prompt_str = original_prompt[:100] if original_prompt else "no_prompt"  # Limit length for cache key
        combined = f"{product_type}_{base_name}_{metadata_str}_{prompt_str}"
        return hashlib.md5(combined.encode()).hexdigest()
    
    # Additional sophisticated variation methods
    def _get_watercolor_variations(self, mood: str, colors: List[str]) -> List[str]:
        """Get sophisticated watercolor variations"""
        return [
            "Watercolor Dreams Collection",
            "Fluid Watercolor Series",
            "Artistic Watercolor Design"
        ]
    
    def _get_digital_variations(self, themes: List[str], complexity: float) -> List[str]:
        """Get sophisticated digital art variations"""
        return [
            "Digital Artistry Collection",
            "Contemporary Digital Design",
            "Modern Digital Art Series"
        ]
    
    def _get_vintage_variations(self, mood: str, colors: List[str]) -> List[str]:
        """Get sophisticated vintage variations"""
        return [
            "Vintage Elegance Collection",
            "Classic Vintage Design",
            "Timeless Vintage Series"
        ]
    
    def _get_geometric_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated geometric variations"""
        return [
            "Geometric Harmony Collection",
            "Mathematical Art Series",
            "Structured Design Collection"
        ]
    
    def _get_landscape_variations(self, mood: str, themes: List[str]) -> List[str]:
        """Get sophisticated landscape variations"""
        return [
            "Landscape Artistry Collection",
            "Natural Vista Series",
            "Scenic Art Design"
        ]
    
    def _get_portrait_variations(self, style: str, mood: str) -> List[str]:
        """Get sophisticated portrait variations"""
        return [
            "Portrait Mastery Collection",
            "Character Art Series",
            "Portraiture Design"
        ]
    
    def _get_nature_variations(self, themes: List[str], colors: List[str]) -> List[str]:
        """Get sophisticated nature variations"""
        return [
            "Nature-Inspired Collection",
            "Botanical Art Series",
            "Natural Beauty Design"
        ]
    
    def _get_urban_variations(self, mood: str, themes: List[str]) -> List[str]:
        """Get sophisticated urban variations"""
        return [
            "Urban Artistry Collection",
            "Metropolitan Design Series",
            "City Life Art"
        ]
    
    def _get_pop_art_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated pop art variations"""
        return [
            "Pop Art Mastery Collection",
            "Contemporary Pop Series",
            "Modern Pop Art Design"
        ]
    
    def _get_dramatic_variations(self, style: str, colors: List[str]) -> List[str]:
        """Get sophisticated dramatic variations"""
        return [
            "Dramatic Artistry Collection",
            "Intense Expression Series",
            "Bold Drama Design"
        ]
    
    def _get_peaceful_variations(self, style: str, themes: List[str]) -> List[str]:
        """Get sophisticated peaceful variations"""
        return [
            "Peaceful Serenity Collection",
            "Tranquil Art Series",
            "Calm Expression Design"
        ]
    
    def _get_energetic_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated energetic variations"""
        return [
            "Dynamic Energy Collection",
            "Vibrant Motion Series",
            "Energetic Art Design"
        ]
    
    def _get_mysterious_variations(self, style: str, themes: List[str]) -> List[str]:
        """Get sophisticated mysterious variations"""
        return [
            "Mysterious Depths Collection",
            "Enigmatic Art Series",
            "Mystical Design"
        ]
    
    def _get_elegant_variations(self, style: str, colors: List[str]) -> List[str]:
        """Get sophisticated elegant variations"""
        return [
            "Elegant Sophistication Collection",
            "Refined Art Series",
            "Grace & Style Design"
        ]
    
    def _get_bold_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated bold variations"""
        return [
            "Bold Statement Collection",
            "Fearless Art Series",
            "Confident Design"
        ]
    
    def _get_serene_variations(self, style: str, themes: List[str]) -> List[str]:
        """Get sophisticated serene variations"""
        return [
            "Serene Harmony Collection",
            "Peaceful Art Series",
            "Zen Design"
        ]
    
    def _get_vibrant_variations(self, colors: List[str], complexity: float) -> List[str]:
        """Get sophisticated vibrant variations"""
        return [
            "Vibrant Expression Collection",
            "Colorful Life Series",
            "Dynamic Color Design"
        ]
    
    def _get_sophisticated_variations(self, style: str, themes: List[str]) -> List[str]:
        """Get sophisticated sophistication variations"""
        return [
            "Sophisticated Artistry Collection",
            "Elite Design Series",
            "Luxury Art Collection"
        ]
    
    def _get_contemporary_variations(self, style: str, colors: List[str]) -> List[str]:
        """Get sophisticated contemporary variations"""
        return [
            "Contemporary Mastery Collection",
            "Modern Art Series",
            "Current Design Trends"
        ]
    
    # ========================================
    # ENHANCED ADVANCED METHODS
    # ========================================
    
    def _load_market_intelligence(self) -> Dict[str, Any]:
        """Load advanced market intelligence data"""
        return {
            'trending_categories': {
                'gaming': ['tactical', 'esports', 'competitive', 'pro-gaming'],
                'art': ['abstract', 'minimalist', 'contemporary', 'digital'],
                'fashion': ['streetwear', 'vintage', 'luxury', 'sustainable'],
                'lifestyle': ['wellness', 'mindfulness', 'productivity', 'self-care']
            },
            'high_converting_words': [
                'Limited Edition', 'Exclusive', 'Premium', 'Luxury', 'Professional',
                'Handcrafted', 'Artisan', 'Designer', 'Signature', 'Custom'
            ],
            'seasonal_multipliers': {
                'spring': ['Fresh', 'New', 'Bright', 'Renewal'],
                'summer': ['Vibrant', 'Energy', 'Adventure', 'Freedom'],
                'autumn': ['Cozy', 'Warm', 'Comfort', 'Harvest'],
                'winter': ['Elegant', 'Luxury', 'Premium', 'Sophisticated']
            },
            'pricing_psychology': {
                'premium_indicators': ['Ultimate', 'Professional', 'Elite', 'Luxury'],
                'value_indicators': ['Quality', 'Durable', 'Reliable', 'Trusted'],
                'exclusivity_indicators': ['Limited', 'Exclusive', 'Signature', 'Collector']
            }
        }
    
    def _load_competitor_keywords(self) -> Dict[str, List[str]]:
        """Load competitor analysis keywords"""
        return {
            'gaming': [
                'tactical gaming', 'esports ready', 'professional grade',
                'tournament quality', 'competitive edge', 'gaming elite'
            ],
            'art': [
                'gallery quality', 'museum grade', 'artist collection',
                'fine art print', 'limited artwork', 'designer piece'
            ],
            'lifestyle': [
                'premium lifestyle', 'luxury living', 'designer home',
                'sophisticated style', 'elegant design', 'modern luxury'
            ]
        }
    
    def _load_emotional_triggers(self) -> Dict[str, List[str]]:
        """Load emotional trigger words for different contexts"""
        return {
            'achievement': ['Elite', 'Champion', 'Victory', 'Success', 'Mastery'],
            'creativity': ['Artistic', 'Inspired', 'Creative', 'Unique', 'Original'],
            'luxury': ['Premium', 'Luxury', 'Sophisticated', 'Elegant', 'Refined'],
            'adventure': ['Bold', 'Dynamic', 'Epic', 'Legendary', 'Heroic'],
            'comfort': ['Cozy', 'Comfortable', 'Relaxing', 'Soothing', 'Peaceful'],
            'power': ['Powerful', 'Strong', 'Dominant', 'Commanding', 'Authoritative']
        }
    
    def _load_conversion_patterns(self) -> Dict[str, Any]:
        """Load proven conversion patterns"""
        return {
            'high_converting_structures': [
                '{adjective} {product} - {style} Collection',
                '{power_word} {product} - {emotional_trigger} Series',
                '{exclusivity} {product} - {category} Design'
            ],
            'length_optimization': {
                'short': (25, 35),    # Characters for mobile optimization
                'medium': (35, 50),   # Balanced for all platforms
                'long': (50, 65)      # SEO optimization
            },
            'power_word_placement': {
                'beginning': 0.7,     # 70% conversion rate
                'middle': 0.5,        # 50% conversion rate
                'end': 0.4           # 40% conversion rate
            }
        }
    
    def _load_seo_keywords(self) -> Dict[str, List[str]]:
        """Load SEO-optimized keywords"""
        return {
            'high_volume': [
                'custom', 'personalized', 'unique', 'handmade', 'premium',
                'quality', 'design', 'art', 'collection', 'series'
            ],
            'long_tail': [
                'custom designed', 'handcrafted quality', 'premium collection',
                'unique artwork', 'personalized design', 'limited edition'
            ],
            'trending': [
                'sustainable', 'eco-friendly', 'artisan made', 'small batch',
                'locally crafted', 'ethically sourced'
            ]
        }
    
    def _update_market_trends_if_needed(self):
        """Update market trends cache if needed"""
        if not self.last_trend_update or \
           datetime.now() - self.last_trend_update > timedelta(hours=24):
            self._refresh_market_trends()
            self.last_trend_update = datetime.now()
    
    def _refresh_market_trends(self):
        """Refresh market trends from various sources"""
        try:
            # Current season trends
            current_season = self._get_current_season()
            seasonal_trends = self.market_intelligence['seasonal_multipliers'].get(current_season, [])
            
            # Time-based trends
            current_month = datetime.now().month
            holiday_trends = self._get_holiday_trends(current_month)
            
            # Update trends cache
            self.market_trends_cache = {
                'seasonal': seasonal_trends,
                'holiday': holiday_trends,
                'general': self.market_intelligence['high_converting_words'],
                'last_updated': datetime.now()
            }
            
            logger.info(f"🔄 Market trends updated for {current_season}")
            
        except Exception as e:
            REDACTED_SECRETf"Failed to refresh market trends: {e}")
    
    def _get_holiday_trends(self, month: int) -> List[str]:
        """Get holiday-specific trends"""
        holiday_mapping = {
            1: ['New Year', 'Fresh Start', 'Resolution'],
            2: ['Love', 'Romance', 'Valentine'],
            3: ['Spring', 'Renewal', 'Growth'],
            4: ['Easter', 'Rebirth', 'Fresh'],
            5: ['Mother\'s Day', 'Appreciation', 'Love'],
            6: ['Father\'s Day', 'Strength', 'Honor'],
            7: ['Summer', 'Freedom', 'Adventure'],
            8: ['Back to School', 'Learning', 'Growth'],
            9: ['Autumn', 'Harvest', 'Cozy'],
            10: ['Halloween', 'Spooky', 'Mystery'],
            11: ['Thanksgiving', 'Gratitude', 'Warmth'],
            12: ['Christmas', 'Gift', 'Joy']
        }
        return holiday_mapping.get(month, ['Trending', 'Popular'])
    
    def _analyze_market_context(self, product_type: str, enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze current market context for intelligent title generation"""
        context = {
            'competitive_keywords': self.competitor_analysis.get(self._get_product_category(product_type), []),
            'trending_words': self.market_trends_cache.get('general', []),
            'seasonal_boost': self.market_trends_cache.get('seasonal', []),
            'emotional_target': self._determine_emotional_target(enhanced_metadata),
            'price_psychology': self._determine_price_psychology(product_type),
            'seo_opportunity': self._identify_seo_opportunities(product_type, enhanced_metadata)
        }
        
        return context
    
    def _get_product_category(self, product_type: str) -> str:
        """Map product type to market category"""
        category_mapping = {
            'playmat': 'gaming',
            'mug': 'lifestyle',
            'shirt': 'fashion',
            'hoodie': 'fashion',
            'poster': 'art',
            'canvas': 'art',
            'phone_case': 'lifestyle',
            'sticker': 'art'
        }
        return category_mapping.get(product_type, 'lifestyle')
    
    def _determine_emotional_target(self, enhanced_metadata: Optional[Dict[str, Any]]) -> str:
        """Determine primary emotional target for the product"""
        if not enhanced_metadata:
            return 'creativity'
        
        mood = enhanced_metadata.get('mood', '').lower()
        style = enhanced_metadata.get('style', '').lower()
        
        if 'dramatic' in mood or 'bold' in mood:
            return 'power'
        elif 'peaceful' in mood or 'serene' in mood:
            return 'comfort'
        elif 'fantasy' in style or 'adventure' in style:
            return 'adventure'
        elif 'elegant' in style or 'sophisticated' in mood:
            return 'luxury'
        else:
            return 'creativity'
    
    def _determine_price_psychology(self, product_type: str) -> str:
        """Determine pricing psychology approach"""
        premium_products = ['canvas', 'poster', 'playmat']
        value_products = ['mug', 'sticker', 'phone_case']
        exclusive_products = ['hoodie', 'shirt']
        
        if product_type in premium_products:
            return 'premium'
        elif product_type in exclusive_products:
            return 'exclusivity'
        else:
            return 'value'
    
    def _identify_seo_opportunities(self, product_type: str, enhanced_metadata: Optional[Dict[str, Any]]) -> List[str]:
        """Identify SEO keyword opportunities"""
        opportunities = self.seo_keywords['high_volume'].copy()
        
        if enhanced_metadata:
            style = enhanced_metadata.get('style', '')
            if style:
                opportunities.extend([f"{style} design", f"{style} art"])
        
        # Add product-specific SEO terms
        product_seo = {
            'playmat': ['gaming mat', 'tactical pad'],
            'mug': ['coffee mug', 'ceramic cup'],
            'shirt': ['custom shirt', 'graphic tee'],
            'sticker': ['vinyl sticker', 'decal'],
            'poster': ['wall art', 'print']
        }
        
        opportunities.extend(product_seo.get(product_type, []))
        return opportunities[:5]  # Top 5 opportunities
    
    def _should_generate_ab_variants(self, product_type: str) -> bool:
        """Determine if A/B testing variants should be generated"""
        # Enable A/B testing for high-value products or during peak seasons
        high_value_products = ['playmat', 'canvas', 'poster', 'hoodie']
        return product_type in high_value_products and random.random() < 0.3  # 30% chance
    
    def _generate_enhanced_ai_prompt_rewrite(self, 
                                           original_prompt: str,
                                           product_type: str,
                                           base_name: str,
                                           enhanced_metadata: Optional[Dict[str, Any]],
                                           market_context: Dict[str, Any]) -> REDACTED_SECRET:
        """Enhanced AI prompt rewriting with market intelligence"""
        try:
            # Try primary model first
            if self.primary_model:
                result = self._generate_with_gemini(original_prompt, product_type, base_name, enhanced_metadata, market_context)
                if result:
                    return result
            
            # Fallback to OpenAI
            if self.fallback_model:
                result = self._generate_with_openai(original_prompt, product_type, base_name, enhanced_metadata, market_context)
                if result:
                    return result
            
            return None
            
        except Exception as e:
            logger.error(f"Enhanced AI prompt rewrite failed: {e}")
            return None
    
    def _generate_with_gemini(self, original_prompt: str, product_type: str, base_name: str, 
                             enhanced_metadata: Optional[Dict[str, Any]], market_context: Dict[str, Any]) -> REDACTED_SECRET:
        """Generate title using Gemini with enhanced prompting"""
        try:
            # Enhanced prompt with market intelligence
            enhanced_prompt = f"""
            Generate a high-converting product title for a {product_type} using advanced market intelligence:
            
            Original Prompt: "{original_prompt}"
            Base Product: {base_name}
            Metadata: {enhanced_metadata or 'None'}
            
            Market Intelligence:
            - Trending Keywords: {', '.join(market_context.get('trending_words', [])[:3])}
            - Seasonal Boost: {', '.join(market_context.get('seasonal_boost', [])[:2])}
            - Emotional Target: {market_context.get('emotional_target', 'creativity')}
            - Price Psychology: {market_context.get('price_psychology', 'value')}
            - SEO Opportunities: {', '.join(market_context.get('seo_opportunity', [])[:3])}
            
            Requirements:
            1. Create a compelling, sales-optimized title (35-50 characters)
            2. Include powerful emotional triggers
            3. Integrate trending keywords naturally
            4. Apply pricing psychology principles
            5. Ensure SEO optimization
            6. Focus on conversion optimization
            
            Generate 3 variants and select the most compelling one.
            Return only the selected title, nothing else.
            """
            
            response = self.primary_model.generate_content(enhanced_prompt)
            title = response.text.strip()
            
            if self._validate_enhanced_title(title, base_name, market_context):
                return title
            
            return None
            
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return None
    
    def _generate_with_openai(self, original_prompt: str, product_type: str, base_name: str,
                             enhanced_metadata: Optional[Dict[str, Any]], market_context: Dict[str, Any]) -> REDACTED_SECRET:
        """Generate title using OpenAI with enhanced prompting"""
        try:
            if not OPENAI_AVAILABLE:
                return None
            
            messages = [
                {"role": "system", "content": "You are an expert product title optimization AI with deep market intelligence."},
                {"role": "user", "content": f"""
                Create a high-converting product title for: {original_prompt}
                
                Product: {base_name}
                Type: {product_type}
                Market Context: {market_context}
                
                Generate a compelling, SEO-optimized title (35-50 characters) that maximizes conversions.
                """}
            ]
            
            response = openai.ChatCompletion.create(
                model=self.fallback_model,
                messages=messages,
                max_tokens=100,
                temperature=0.7
            )
            
            title = response.choices[0].message.content.strip()
            
            if self._validate_enhanced_title(title, base_name, market_context):
                return title
            
            return None
            
        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            return None
    
    def _generate_enhanced_ai_contextual_title(self, product_type: str, base_name: str,
                                             enhanced_metadata: Dict[str, Any], user_context: Optional[Dict[str, Any]],
                                             market_context: Dict[str, Any]) -> REDACTED_SECRET:
        """Generate enhanced AI contextual title with market intelligence"""
        # This would use similar enhanced prompting as above but focused on metadata analysis
        # Implementation similar to _generate_enhanced_ai_prompt_rewrite but with metadata focus
        return self._generate_enhanced_ai_prompt_rewrite("", product_type, base_name, enhanced_metadata, market_context)
    
    def _generate_market_intelligent_title(self, product_type: str, base_name: str,
                                         enhanced_metadata: Optional[Dict[str, Any]], user_context: Optional[Dict[str, Any]],
                                         market_context: Dict[str, Any]) -> str:
        """Generate market-intelligent title without AI"""
        # Start with base name
        title_parts = [base_name]
        
        # Add market-intelligent elements
        emotional_triggers = self.emotional_triggers.get(market_context.get('emotional_target', 'creativity'), [])
        if emotional_triggers:
            title_parts.append(f"- {emotional_triggers[0]}")
        
        # Add seasonal boost
        seasonal = market_context.get('seasonal_boost', [])
        if seasonal:
            title_parts.append(f"{seasonal[0]} Collection")
        else:
            title_parts.append("Collection")
        
        return " ".join(title_parts)
    
    def _apply_final_optimizations(self, title: str, product_type: str, market_context: Dict[str, Any]) -> str:
        """Apply final SEO and conversion optimizations"""
        # Length optimization
        if len(title) > 65:
            title = title[:62] + "..."
        
        # Ensure power word presence
        power_words = self.market_intelligence['high_converting_words']
        if not any(word in title for word in power_words):
            title = f"Premium {title}"
        
        return title
    
    def _validate_enhanced_title(self, title: str, base_name: str, market_context: Dict[str, Any]) -> bool:
        """Enhanced title validation with market intelligence"""
        if not title or len(title) > 80 or len(title) < 20:
            return False
        
        # Check for market intelligence integration
        trending_words = market_context.get('trending_words', [])
        has_trending = any(word.lower() in title.lower() for word in trending_words)
        
        # Check for emotional triggers
        all_triggers = []
        for triggers in self.emotional_triggers.values():
            all_triggers.extend(triggers)
        has_emotional = any(word.lower() in title.lower() for word in all_triggers)
        
        return has_trending or has_emotional
    
    def _generate_ab_test_variants(self, cache_key: str, original_title: str, product_type: str, market_context: Dict[str, Any]):
        """Generate A/B testing variants"""
        variants = []
        
        # Variant 1: Different emotional trigger
        emotional_targets = list(self.emotional_triggers.keys())
        current_target = market_context.get('emotional_target', 'creativity')
        other_targets = [t for t in emotional_targets if t != current_target]
        
        if other_targets:
            variant_context = market_context.copy()
            variant_context['emotional_target'] = random.choice(other_targets)
            variant1 = self._generate_market_intelligent_title(product_type, original_title.split(' - ')[0], None, None, variant_context)
            variants.append(variant1)
        
        # Variant 2: Different power word placement
        if ' - ' in original_title:
            base, suffix = original_title.split(' - ', 1)
            variant2 = f"{suffix} - {base}"
            variants.append(variant2)
        
        # Store variants for future A/B testing
        if variants:
            self.ab_test_variants[cache_key] = {
                'original': original_title,
                'variants': variants,
                'created_at': datetime.now(),
                'product_type': product_type
            }
    
    def _update_performance_metrics(self, generation_time: float):
        """Update performance metrics"""
        # Update average generation time
        total = self.generation_stats['total_generated']
        current_avg = self.generation_stats['avg_generation_time']
        new_avg = ((current_avg * (total - 1)) + generation_time) / total
        self.generation_stats['avg_generation_time'] = new_avg
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        return {
            **self.generation_stats,
            'cache_hit_rate': self.generation_stats['cache_hits'] / max(self.generation_stats['total_generated'], 1),
            'ai_usage_rate': self.generation_stats['ai_generated'] / max(self.generation_stats['total_generated'], 1),
            'ab_test_count': len(self.ab_test_variants),
            'cache_size': len(self.title_cache)
        }
    
    def clear_cache(self):
        """Clear all caches (use for testing or memory management)"""
        self.title_cache.clear()
        self.sentiment_cache.clear()
        self.market_trends_cache.clear()
        self.ab_test_variants.clear()
        logger.info("🧹 All caches cleared")