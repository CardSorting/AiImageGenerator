"""
Product Mockup Service - Handles generation of product photography mockups
Refactored with registry-based architecture for complete separation of concerns
"""
import logging
from typing import List, Dict, Optional

from services.mockup_registry import (
    MockupRegistry, MockupContext, ProductCategory, AspectRatio, get_mockup_registry
)
from services.specialized_generators import GeneratorFactory

logger = logging.getLogger(__name__)

class ProductMockupService:
    """
    Service for generating product mockups based on product categories
    Provides extensible architecture for different product types and mockup styles
    """
    
    def __init__(self, editing_service):
        """
        Initialize the product mockup service
        
        Args:
            editing_service: FLUX.1 Kontext editing service for image manipulation
        """
        self.editing_service = editing_service
        self.mockup_generators = {}
        self._register_default_generators()
    
    def _register_default_generators(self):
        """Register default mockup generators for each product category"""
        if not self.editing_service:
            REDACTED_SECRET"No editing service available - mockup generation disabled")
            return
        
        # Playmat mockup generators
        self.register_generator("16:9", "playmat", [
            PlaymatProductShowcaseMockup(self.editing_service),
            PlaymatLifestyleMockup(self.editing_service)
        ])
        
        # Artist Trading Card mockup generators
        self.register_generator("9:16", "atc", [
            ATCProductShowcaseMockup(self.editing_service),
            ATCCollectionMockup(self.editing_service)
        ])
        
        logger.info(f"Registered mockup generators for {len(self.mockup_generators)} product categories")
    
    def register_generator(self, aspect_ratio: str, product_category: str, generators: List[BaseMockupGenerator]):
        """
        Register mockup generators for a specific product category
        
        Args:
            aspect_ratio: Image aspect ratio (e.g., "16:9", "9:16")
            product_category: Product category (e.g., "playmat", "atc")
            generators: List of mockup generators for this category
        """
        key = f"{aspect_ratio}_{product_category}"
        self.mockup_generators[key] = generators
        logger.info(f"Registered {len(generators)} generators for {product_category} ({aspect_ratio})")
    
    def get_available_mockup_types(self, aspect_ratio: str, product_category: str) -> List[str]:
        """
        Get list of available mockup types for a product category
        
        Args:
            aspect_ratio: Image aspect ratio
            product_category: Product category
            
        Returns:
            List of mockup type display names
        """
        key = f"{aspect_ratio}_{product_category}"
        generators = self.mockup_generators.get(key, [])
        return [gen.get_display_name() for gen in generators]
    
    async def generate_mockups(self, base_image_bytes: bytes, original_prompt: str, 
                             user_name: str, user_id: int, aspect_ratio: str) -> List[Dict]:
        """
        Generate all available mockups for the given product category
        
        Args:
            base_image_bytes: Original generated image bytes
            original_prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio to determine product category
            
        Returns:
            List of mockup dictionaries
        """
        mockups = []
        
        if not self.editing_service:
            REDACTED_SECRET"No editing service available for mockup generation")
            return mockups
        
        # Determine product category from aspect ratio
        product_category = self._get_product_category(aspect_ratio)
        key = f"{aspect_ratio}_{product_category}"
        
        generators = self.mockup_generators.get(key, [])
        
        if not generators:
            logger.info(f"No mockup generators available for {product_category} ({aspect_ratio})")
            return mockups
        
        logger.info(f"Generating {len(generators)} mockups for {product_category}")
        
        # Generate mockups concurrently for better performance
        import asyncio
        tasks = [
            gen.generate_mockup(base_image_bytes, original_prompt, user_name, user_id)
            for gen in generators
        ]
        
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Mockup generation failed: {result}")
                elif result:
                    mockups.append(result)
            
            logger.info(f"Successfully generated {len(mockups)} mockups for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error generating mockups: {e}")
        
        return mockups
    
    def _get_product_category(self, aspect_ratio: str) -> str:
        """
        Determine product category from aspect ratio
        
        Args:
            aspect_ratio: Image aspect ratio
            
        Returns:
            Product category identifier
        """
        category_mapping = {
            "16:9": "playmat",
            "9:16": "atc",
            "1:1": "general"
        }
        return category_mapping.get(aspect_ratio, "general")
    
    def add_custom_generator(self, aspect_ratio: str, product_category: str, generator: BaseMockupGenerator):
        """
        Add a custom mockup generator for extensibility
        
        Args:
            aspect_ratio: Image aspect ratio
            product_category: Product category
            generator: Custom mockup generator instance
        """
        key = f"{aspect_ratio}_{product_category}"
        if key not in self.mockup_generators:
            self.mockup_generators[key] = []
        
        self.mockup_generators[key].append(generator)
        logger.info(f"Added custom generator {generator.get_mockup_type()} for {product_category}")