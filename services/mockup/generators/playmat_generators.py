"""
Playmat Mockup Generators - SOLID Principle Implementation
Specialized generators for playmat product mockups
"""

import logging
from typing import List

from .base_generator import BaseMockupGenerator
from ..interfaces import MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class PlaymatProductShowcaseGenerator(BaseMockupGenerator):
    """Professional product showcase generator for playmats"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate professional playmat product showcase"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a professional table mat product photo. "
            "Show it as a high-quality decorative mat displayed flat on a clean wooden table "
            "with professional studio lighting. Include subtle shadows and reflections "
            "around the edges to show scale and texture. Clean white background, "
            "professional product photography style with excellent color accuracy.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "playmat_product_showcase"
    
    def get_display_name(self) -> str:
        return "Playmat Product Showcase"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.PLAYMAT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_21_9, AspectRatio.RATIO_1_1]


class PlaymatLifestyleGenerator(BaseMockupGenerator):
    """Lifestyle photo generator for playmats in gaming environments"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate lifestyle playmat photo with players"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a lifestyle photo showing the decorative table mat in use. "
            "Show it placed on a cozy home table with board game components, tokens, "
            "and colorful game pieces nearby. Warm ambient home lighting, "
            "family-friendly environment, shows the mat being actively enjoyed during leisure time.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "playmat_lifestyle"
    
    def get_display_name(self) -> str:
        return "Playmat Lifestyle Photo"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.PLAYMAT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_21_9, AspectRatio.RATIO_1_1]