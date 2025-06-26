"""
Mockup Registry - Central registry for managing mockup generators
Provides complete separation of concerns for product mockup management
"""
import logging
from typing import Dict, List, Optional, Type, Protocol
from abc import ABC, abstractmethod
from enum import Enum

logger = logging.getLogger(__name__)

class ProductCategory(Enum):
    """Enumeration of product categories"""
    PLAYMAT = "playmat"
    ATC = "atc"
    POSTER = "poster"
    STICKER = "sticker"
    CANVAS = "canvas"
    SHIRT = "shirt"
    PINBACK_BUTTON = "pinback_button"
    SWEATSHIRT = "sweatshirt"
    PHONE_CASE = "phone_case"
    NOTEBOOK = "notebook"
    MUG = "mug"
    HOODIE = "hoodie"
    BUSINESS_CARD = "business_card"
    INSTANT_FILM = "instant_film"
    GENERAL = "general"

class AspectRatio(Enum):
    """Enumeration of supported aspect ratios"""
    WIDESCREEN = "16:9"  # Playmats, posters
    PORTRAIT = "9:16"    # ATCs, phone wallpapers
    SQUARE = "1:1"       # Instagram posts, stickers
    ULTRAWIDE = "21:9"   # Ultrawide monitors
    STANDARD = "4:3"     # Standard prints

class MockupContext:
    """Context object containing all information needed for mockup generation"""
    
    def __init__(self, base_image_bytes: bytes, original_prompt: str, 
                 user_name: str, user_id: int, aspect_ratio: str, 
                 product_category: str, additional_metadata: Optional[Dict] = None):
        self.base_image_bytes = base_image_bytes
        self.original_prompt = original_prompt
        self.user_name = user_name
        self.user_id = user_id
        self.aspect_ratio = aspect_ratio
        self.product_category = product_category
        self.additional_metadata = additional_metadata or {}

class MockupGeneratorInterface(Protocol):
    """Interface for all mockup generators"""
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        """Generate a mockup based on the provided context"""
        ...
    
    def get_generator_id(self) -> str:
        """Get unique identifier for this generator"""
        ...
    
    def get_display_name(self) -> str:
        """Get human-readable display name"""
        ...
    
    def get_supported_categories(self) -> List[ProductCategory]:
        """Get list of supported product categories"""
        ...
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        """Get list of supported aspect ratios"""
        ...
    
    def get_priority(self) -> int:
        """Get generation priority (lower = higher priority)"""
        ...

class BaseMockupGenerator(ABC):
    """Abstract base class for mockup generators"""
    
    def __init__(self, editing_service, priority: int = 10):
        self.editing_service = editing_service
        self._priority = priority
    
    @abstractmethod
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        """Generate a mockup based on the provided context"""
        pass
    
    @abstractmethod
    def get_generator_id(self) -> str:
        """Get unique identifier for this generator"""
        pass
    
    @abstractmethod
    def get_display_name(self) -> str:
        """Get human-readable display name"""
        pass
    
    @abstractmethod
    def get_supported_categories(self) -> List[ProductCategory]:
        """Get list of supported product categories"""
        pass
    
    @abstractmethod
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        """Get list of supported aspect ratios"""
        pass
    
    def get_priority(self) -> int:
        """Get generation priority (lower = higher priority)"""
        return self._priority
    
    async def _edit_with_flux_kontext(self, prompt: str, context: MockupContext) -> Optional[Dict]:
        """Helper method to edit image using FLUX.1 Kontext"""
        try:
            import base64
            base64_image = base64.b64encode(context.base_image_bytes).decode('utf-8')
            reference_images = [{'base64': base64_image}]
            
            result = await self.editing_service.edit_image_with_reference(
                prompt, reference_images
            )
            
            if result:
                logger.info(f"Successfully created {self.get_generator_id()} mockup")
                return {
                    'image_bytes': result['image_bytes'],
                    'prompt': prompt,
                    'generator_id': self.get_generator_id(),
                    'display_name': self.get_display_name(),
                    'original_prompt': context.original_prompt,
                    'context': context
                }
            
            REDACTED_SECRETf"Failed to create {self.get_generator_id()} mockup")
            return None
            
        except Exception as e:
            logger.error(f"Error creating {self.get_generator_id()} mockup: {e}")
            return None

class MockupRegistry:
    """
    Central registry for managing mockup generators
    Provides complete separation of concerns and extensibility
    """
    
    def __init__(self):
        self._generators: Dict[str, MockupGeneratorInterface] = {}
        self._category_mapping: Dict[ProductCategory, List[str]] = {}
        self._aspect_ratio_mapping: Dict[AspectRatio, List[str]] = {}
        
    def register_generator(self, generator: MockupGeneratorInterface):
        """
        Register a mockup generator in the registry
        
        Args:
            generator: Mockup generator to register
        """
        generator_id = generator.get_generator_id()
        
        if generator_id in self._generators:
            REDACTED_SECRETf"Generator {generator_id} already registered, overwriting")
        
        self._generators[generator_id] = generator
        
        # Update category mappings
        for category in generator.get_supported_categories():
            if category not in self._category_mapping:
                self._category_mapping[category] = []
            if generator_id not in self._category_mapping[category]:
                self._category_mapping[category].append(generator_id)
        
        # Update aspect ratio mappings
        for aspect_ratio in generator.get_supported_aspect_ratios():
            if aspect_ratio not in self._aspect_ratio_mapping:
                self._aspect_ratio_mapping[aspect_ratio] = []
            if generator_id not in self._aspect_ratio_mapping[aspect_ratio]:
                self._aspect_ratio_mapping[aspect_ratio].append(generator_id)
        
        logger.info(f"Registered mockup generator: {generator_id} ({generator.get_display_name()})")
    
    def unregister_generator(self, generator_id: str):
        """
        Unregister a mockup generator
        
        Args:
            generator_id: ID of generator to unregister
        """
        if generator_id not in self._generators:
            REDACTED_SECRETf"Generator {generator_id} not found for unregistration")
            return
        
        generator = self._generators[generator_id]
        
        # Remove from category mappings
        for category in generator.get_supported_categories():
            if category in self._category_mapping:
                self._category_mapping[category] = [
                    gid for gid in self._category_mapping[category] if gid != generator_id
                ]
        
        # Remove from aspect ratio mappings
        for aspect_ratio in generator.get_supported_aspect_ratios():
            if aspect_ratio in self._aspect_ratio_mapping:
                self._aspect_ratio_mapping[aspect_ratio] = [
                    gid for gid in self._aspect_ratio_mapping[aspect_ratio] if gid != generator_id
                ]
        
        del self._generators[generator_id]
        logger.info(f"Unregistered mockup generator: {generator_id}")
    
    def get_generators_for_category(self, category: ProductCategory) -> List[MockupGeneratorInterface]:
        """
        Get all generators for a specific product category
        
        Args:
            category: Product category
            
        Returns:
            List of mockup generators sorted by priority
        """
        generator_ids = self._category_mapping.get(category, [])
        generators = [self._generators[gid] for gid in generator_ids if gid in self._generators]
        return sorted(generators, key=lambda g: g.get_priority())
    
    def get_generators_for_aspect_ratio(self, aspect_ratio: AspectRatio) -> List[MockupGeneratorInterface]:
        """
        Get all generators for a specific aspect ratio
        
        Args:
            aspect_ratio: Aspect ratio
            
        Returns:
            List of mockup generators sorted by priority
        """
        generator_ids = self._aspect_ratio_mapping.get(aspect_ratio, [])
        generators = [self._generators[gid] for gid in generator_ids if gid in self._generators]
        return sorted(generators, key=lambda g: g.get_priority())
    
    def get_compatible_generators(self, category: ProductCategory, 
                                aspect_ratio: AspectRatio) -> List[MockupGeneratorInterface]:
        """
        Get generators compatible with both category and aspect ratio
        
        Args:
            category: Product category
            aspect_ratio: Aspect ratio
            
        Returns:
            List of compatible mockup generators sorted by priority
        """
        category_generators = set(g.get_generator_id() for g in self.get_generators_for_category(category))
        aspect_generators = set(g.get_generator_id() for g in self.get_generators_for_aspect_ratio(aspect_ratio))
        
        compatible_ids = category_generators.intersection(aspect_generators)
        compatible_generators = [self._generators[gid] for gid in compatible_ids if gid in self._generators]
        
        return sorted(compatible_generators, key=lambda g: g.get_priority())
    
    def get_all_generators(self) -> List[MockupGeneratorInterface]:
        """
        Get all registered generators
        
        Returns:
            List of all mockup generators sorted by priority
        """
        return sorted(self._generators.values(), key=lambda g: g.get_priority())
    
    def get_generator_by_id(self, generator_id: str) -> Optional[MockupGeneratorInterface]:
        """
        Get a specific generator by ID
        
        Args:
            generator_id: Generator identifier
            
        Returns:
            Mockup generator or None if not found
        """
        return self._generators.get(generator_id)
    
    def get_supported_categories(self) -> List[ProductCategory]:
        """
        Get all supported product categories
        
        Returns:
            List of supported categories
        """
        return list(self._category_mapping.keys())
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        """
        Get all supported aspect ratios
        
        Returns:
            List of supported aspect ratios
        """
        return list(self._aspect_ratio_mapping.keys())
    
    def get_registry_stats(self) -> Dict:
        """
        Get registry statistics
        
        Returns:
            Dictionary with registry statistics
        """
        return {
            'total_generators': len(self._generators),
            'supported_categories': len(self._category_mapping),
            'supported_aspect_ratios': len(self._aspect_ratio_mapping),
            'generators_by_category': {
                category.value: len(generators) 
                for category, generators in self._category_mapping.items()
            },
            'generators_by_aspect_ratio': {
                aspect_ratio.value: len(generators) 
                for aspect_ratio, generators in self._aspect_ratio_mapping.items()
            }
        }

# Global registry instance
_mockup_registry = MockupRegistry()

def get_mockup_registry() -> MockupRegistry:
    """Get the global mockup registry instance"""
    return _mockup_registry