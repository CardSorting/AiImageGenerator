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

class ShirtMockupGenerator(BaseMockupGenerator):
    """T-shirt product mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a t-shirt mockup showing it printed on a high-quality cotton shirt. "
            f"Show the shirt on a clean white background or on a model, professional apparel photography style, "
            f"with natural fabric texture and realistic print placement on the chest area."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "shirt_mockup"
    
    def get_display_name(self) -> str:
        return "T-Shirt Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.SHIRT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.PORTRAIT, AspectRatio.SQUARE]

class PinbackButtonGenerator(BaseMockupGenerator):
    """Pinback button mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a pinback button mockup showing it as a round metal button pin. "
            f"Show the button with metallic rim and pin back visible, displayed on a clean surface or worn on clothing, "
            f"realistic button texture with slight glossy finish, collector-quality presentation."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "pinback_button"
    
    def get_display_name(self) -> str:
        return "Pinback Button"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.PINBACK_BUTTON]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.SQUARE]

class SweatshirtMockupGenerator(BaseMockupGenerator):
    """Sweatshirt mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a sweatshirt mockup showing it printed on a comfortable fleece sweatshirt. "
            f"Show the sweatshirt on a model or flat lay, cozy casual wear presentation, "
            f"with soft fabric texture and the design prominently displayed on the front chest area."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "sweatshirt_mockup"
    
    def get_display_name(self) -> str:
        return "Sweatshirt Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.SWEATSHIRT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.PORTRAIT, AspectRatio.SQUARE]

class PhoneCaseMockupGenerator(BaseMockupGenerator):
    """Phone case mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a phone case mockup showing it printed on a modern smartphone case. "
            f"Show the case protecting a phone with the design clearly visible on the back, "
            f"tech accessory photography style with clean background, highlighting both protection and style."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "phone_case_mockup"
    
    def get_display_name(self) -> str:
        return "Phone Case Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.PHONE_CASE]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.PORTRAIT, AspectRatio.SQUARE]

class NotebookMockupGenerator(BaseMockupGenerator):
    """Notebook mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a notebook mockup showing it as a cover design on a spiral-bound or hardcover notebook. "
            f"Show the notebook on a desk setting with pens and workspace elements, "
            f"stationery product photography with professional lighting and appealing to students and professionals."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "notebook_mockup"
    
    def get_display_name(self) -> str:
        return "Notebook Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.NOTEBOOK]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.PORTRAIT, AspectRatio.STANDARD]

class MugMockupGenerator(BaseMockupGenerator):
    """Coffee mug mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a coffee mug mockup showing it printed on a ceramic mug. "
            f"Show the mug in a cozy coffee shop or kitchen setting, with steam or coffee visible, "
            f"warm lifestyle photography that emphasizes the daily use and comfort of the design."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "mug_mockup"
    
    def get_display_name(self) -> str:
        return "Coffee Mug Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.MUG]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.SQUARE, AspectRatio.STANDARD]

class HoodieMockupGenerator(BaseMockupGenerator):
    """Hoodie mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a hoodie mockup showing it printed on a comfortable pullover hoodie. "
            f"Show the hoodie worn by a model or as flat lay, emphasizing the cozy streetwear style, "
            f"with the design prominently displayed and hood detail visible, urban casual wear presentation."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "hoodie_mockup"
    
    def get_display_name(self) -> str:
        return "Hoodie Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.HOODIE]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.PORTRAIT, AspectRatio.SQUARE]

class StickerMockupGenerator(BaseMockupGenerator):
    """Sticker mockup generator showing vinyl stickers in use"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a realistic sticker mockup showing it as a vinyl sticker "
            f"applied to a laptop, water bottle, or skateboard. Show the sticker with glossy finish, "
            f"clean edges, weatherproof appearance, in a lifestyle setting with good lighting."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "sticker_mockup"
    
    def get_display_name(self) -> str:
        return "Vinyl Sticker Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.STICKER]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.SQUARE, AspectRatio.WIDESCREEN, AspectRatio.STANDARD]

class BusinessCardMockupGenerator(BaseMockupGenerator):
    """Business card mockup generator for professional presentation"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a professional business card mockup showing it printed "
            f"on premium cardstock. Display multiple cards in an elegant arrangement on a desk "
            f"with professional lighting, emphasizing the high-quality print and paper texture."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "business_card_mockup"
    
    def get_display_name(self) -> str:
        return "Business Card Mockup"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.BUSINESS_CARD]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.WIDESCREEN, AspectRatio.SQUARE, AspectRatio.STANDARD]

class InstantFilmMockupGenerator(BaseMockupGenerator):
    """Instant film mockup generator for vintage Polaroid-style prints"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContext) -> Optional[Dict]:
        prompt = (
            f"Transform this artwork into a vintage instant film print mockup with classic Polaroid "
            f"styling. Show it as a physical photo with white border, slight aging effects, "
            f"displayed on a wooden surface or in someone's hands with nostalgic lighting."
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "instant_film_mockup"
    
    def get_display_name(self) -> str:
        return "Instant Film Print"
    
    def get_supported_categories(self) -> List[ProductCategory]:
        return [ProductCategory.INSTANT_FILM]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.SQUARE, AspectRatio.PORTRAIT, AspectRatio.STANDARD]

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
            
            # Apparel generators
            ShirtMockupGenerator(editing_service, priority=1),
            SweatshirtMockupGenerator(editing_service, priority=1),
            HoodieMockupGenerator(editing_service, priority=1),
            
            # Accessory generators
            PinbackButtonGenerator(editing_service, priority=1),
            PhoneCaseMockupGenerator(editing_service, priority=1),
            
            # Home/Office generators
            NotebookMockupGenerator(editing_service, priority=1),
            MugMockupGenerator(editing_service, priority=1),
            
            # Specialty product generators
            StickerMockupGenerator(editing_service, priority=1),
            BusinessCardMockupGenerator(editing_service, priority=1),
            InstantFilmMockupGenerator(editing_service, priority=1),
            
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

def create_all_generators(editing_service):
    """
    Create all mockup generators for SOLID-compliant system integration
    
    Args:
        editing_service: FLUX.1 Kontext editing service
        
    Returns:
        List of all mockup generators
    """
    return GeneratorFactory.create_all_generators(editing_service)