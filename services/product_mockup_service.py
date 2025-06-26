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
    Registry-based service for generating product mockups
    Complete separation of concerns with extensible architecture
    """
    
    def __init__(self, editing_service):
        """
        Initialize the product mockup service with registry architecture
        
        Args:
            editing_service: FLUX.1 Kontext editing service for image manipulation
        """
        self.editing_service = editing_service
        self.registry = get_mockup_registry()
        self._initialize_generators()
    
    def _initialize_generators(self):
        """Initialize and register all specialized generators"""
        if not self.editing_service:
            REDACTED_SECRET"No editing service available - mockup generation disabled")
            return
        
        # Register all specialized generators using the factory
        GeneratorFactory.register_all_generators(self.registry, self.editing_service)
        
        # Log registry statistics
        stats = self.registry.get_registry_stats()
        logger.info(f"Mockup service initialized with {stats['total_generators']} generators")
        logger.info(f"Supporting {stats['supported_categories']} categories and {stats['supported_aspect_ratios']} aspect ratios")
    
    def get_available_mockup_types(self, aspect_ratio: str, product_category: str) -> List[str]:
        """
        Get list of available mockup types for a product category
        
        Args:
            aspect_ratio: Image aspect ratio
            product_category: Product category
            
        Returns:
            List of mockup type display names
        """
        try:
            category_enum = ProductCategory(product_category)
            aspect_enum = AspectRatio(aspect_ratio)
            
            generators = self.registry.get_compatible_generators(category_enum, aspect_enum)
            return [gen.get_display_name() for gen in generators]
            
        except ValueError:
            # Fallback for unknown categories/aspect ratios
            REDACTED_SECRETf"Unknown category {product_category} or aspect ratio {aspect_ratio}")
            return []
    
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
        
        # Create mockup context
        product_category = self._get_product_category(aspect_ratio)
        context = MockupContext(
            base_image_bytes=base_image_bytes,
            original_prompt=original_prompt,
            user_name=user_name,
            user_id=user_id,
            aspect_ratio=aspect_ratio,
            product_category=product_category
        )
        
        # Get compatible generators
        try:
            category_enum = ProductCategory(product_category)
            aspect_enum = AspectRatio(aspect_ratio)
            generators = self.registry.get_compatible_generators(category_enum, aspect_enum)
        except ValueError:
            # Fallback to general category
            logger.info(f"Using general category for unknown aspect ratio {aspect_ratio}")
            generators = self.registry.get_generators_for_category(ProductCategory.GENERAL)
        
        if not generators:
            logger.info(f"No mockup generators available for {product_category} ({aspect_ratio})")
            return mockups
        
        logger.info(f"Generating {len(generators)} mockups for {product_category}")
        
        # Generate mockups concurrently for better performance
        import asyncio
        tasks = [
            gen.generate_mockup(context)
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
            "16:9": ProductCategory.PLAYMAT.value,    # Gaming playmats
            "21:9": ProductCategory.POSTER.value,     # Ultrawide posters
            "9:16": ProductCategory.ATC.value,        # Artist Trading Cards
            "1:1": ProductCategory.SHIRT.value,       # Square designs for apparel
            "4:3": ProductCategory.POSTER.value       # Standard posters
        }
        return category_mapping.get(aspect_ratio, ProductCategory.GENERAL.value)
    
    def add_custom_generator(self, generator):
        """
        Add a custom mockup generator for extensibility
        
        Args:
            generator: Custom mockup generator instance implementing MockupGeneratorInterface
        """
        self.registry.register_generator(generator)
        logger.info(f"Added custom generator {generator.get_generator_id()}")
    
    def remove_generator(self, generator_id: str):
        """
        Remove a mockup generator
        
        Args:
            generator_id: ID of generator to remove
        """
        self.registry.unregister_generator(generator_id)
        logger.info(f"Removed generator {generator_id}")
    
    def get_registry_info(self) -> Dict:
        """
        Get information about the current registry state
        
        Returns:
            Dictionary with registry information
        """
        return self.registry.get_registry_stats()
    
    def get_supported_categories(self) -> List[str]:
        """
        Get all supported product categories
        
        Returns:
            List of supported category names
        """
        return [category.value for category in self.registry.get_supported_categories()]
    
    def get_supported_aspect_ratios(self) -> List[str]:
        """
        Get all supported aspect ratios
        
        Returns:
            List of supported aspect ratio values
        """
        return [aspect.value for aspect in self.registry.get_supported_aspect_ratios()]