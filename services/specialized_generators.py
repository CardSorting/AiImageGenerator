"""
Specialized mockup generators implementing the registry-based architecture
Each generator focuses on a specific mockup type with clear separation of concerns
"""
import logging
from typing import List, Optional, Dict
from services.mockup_registry import (
    BaseMockupGenerator, MockupContext, ProductCategory, AspectRatio
)

logger = logging.getLogger(__name__)

class PlaymatProductShowcaseGenerator(BaseMockupGenerator):
    """Professional product showcase generator for gaming playmats"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a professional product photo showing it as a gaming playmat "
            f"on a wooden gaming table with dice, cards, and gaming accessories around it. "
            f"Studio lighting, product photography style, clean composition, high-end presentation."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "playmat_product_showcase"
    
    def get_display_name(self) -> str:
        return "Professional Product Showcase"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.PLAYMAT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.ULTRAWIDE]

class PlaymatLifestyleGenerator(BaseMockupGenerator):
    """Lifestyle photo generator for gaming playmats in use"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a lifestyle photo showing gamers using this playmat "
            f"during an intense gaming session. Show hands reaching for cards/dice over the playmat, "
            f"atmospheric gaming room lighting, engaging gameplay scene, authentic gaming environment."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "playmat_lifestyle"
    
    def get_display_name(self) -> str:
        return "Gaming Lifestyle Photo"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.PLAYMAT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.ULTRAWIDE]

class ATCProductDisplayGenerator(BaseMockupGenerator):
    """Professional display generator for Artist Trading Cards"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a professional product photo showing it as an Artist Trading Card "
            f"in a protective sleeve on a clean white background with soft studio lighting. "
            f"Show the card standing in a display stand with premium presentation, collector quality."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "atc_product_display"
    
    def get_display_name(self) -> str:
        return "Professional Card Display"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.ATC]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.PORTRAIT]

class ATCCollectionGenerator(BaseMockupGenerator):
    """Collection display generator for Artist Trading Cards"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a collection photo showing it as part of an Artist Trading Card "
            f"collection in a binder page or display case. Show multiple card slots with this card featured "
            f"prominently among other cards, collector's desk setup, warm ambient lighting, hobby atmosphere."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "atc_collection"
    
    def get_display_name(self) -> str:
        return "Collection Display"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.ATC]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.PORTRAIT]

class PosterFramedGenerator(BaseMockupGenerator):
    """Framed poster generator for wall art displays"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a professional framed poster mockup hanging on a modern wall. "
            f"Show it in an elegant black frame with matting, gallery lighting, clean interior design, "
            f"sophisticated presentation suitable for home or office display."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "poster_framed"
    
    def get_display_name(self) -> str:
        return "Framed Wall Art"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.POSTER]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.PORTRAIT, AspectRatio.SQUARE]

class CanvasGalleryGenerator(BaseMockupGenerator):
    """Canvas print generator for gallery displays"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a canvas print mockup displayed in a modern gallery setting. "
            f"Show it as a stretched canvas on a white gallery wall with professional lighting, "
            f"museum-quality presentation, contemporary art space atmosphere."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "canvas_gallery"
    
    def get_display_name(self) -> str:
        return "Gallery Canvas Print"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.CANVAS]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.PORTRAIT, AspectRatio.SQUARE]

class StickerSheetGenerator(BaseMockupGenerator):
    """Sticker sheet generator for product mockups"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a sticker sheet mockup showing multiple copies arranged "
            f"on a backing sheet. Show die-cut stickers with glossy finish, professional packaging, "
            f"bright product photography lighting, appealing to sticker collectors."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "sticker_sheet"
    
    def get_display_name(self) -> str:
        return "Sticker Sheet"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.STICKER]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.SQUARE, AspectRatio.STANDARD]

class GeneralProductGenerator(BaseMockupGenerator):
    """General-purpose product generator for uncategorized items"""
    
    def __init__(self, editing_service, priority: int = 10):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a clean product mockup with professional presentation. "
            f"Show it as a high-quality print or digital display with studio lighting, "
            f"neutral background, suitable for general product photography."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "general_product"
    
    def get_display_name(self) -> str:
        return "General Product Display"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.GENERAL]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return list(AspectRatio)  # Supports all aspect ratios

class GeneratorFactory:
    """Factory for creating and registering specialized generators"""
    
    @staticmethod
    def create_all_generators(editing_service) -> List[BaseMockupGenerator]:
        """
        Create all available specialized generators
        
        Args:
            editing_service: FLUX.1 Kontext editing service
            
        Returns:
            List of all specialized generators
        """
        return [
            # Playmat generators
            PlaymatProductShowcaseGenerator(editing_service, priority=1),
            PlaymatLifestyleGenerator(editing_service, priority=2),
            
            # ATC generators
            ATCProductDisplayGenerator(editing_service, priority=1),
            ATCCollectionGenerator(editing_service, priority=2),
            
            # Poster generators
            PosterFramedGenerator(editing_service, priority=1),
            
            # Canvas generators
            CanvasGalleryGenerator(editing_service, priority=1),
            
            # Sticker generators
            StickerSheetGenerator(editing_service, priority=1),
            
            # General fallback
            GeneralProductGenerator(editing_service, priority=10)
        ]
    
    @staticmethod
    def register_all_generators(registry, editing_service):
        """
        Register all specialized generators with the registry
        
        Args:
            registry: MockupRegistry instance
            editing_service: FLUX.1 Kontext editing service
        """
        generators = GeneratorFactory.create_all_generators(editing_service)
        
        for generator in generators:
            registry.register_generator(generator)
        
        logger.info(f"Registered {len(generators)} specialized mockup generators")
        return generators