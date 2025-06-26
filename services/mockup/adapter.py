"""
Mockup System Adapter - SOLID Principle Implementation
Adapter for backward compatibility with legacy mockup system
"""

import logging
from typing import Dict, Any, Optional

from .interfaces import MockupContextInterface
from .models import MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class LegacyMockupContextAdapter(MockupContextInterface):
    """
    Adapter for converting legacy mockup calls to new context interface
    SOLID: Single Responsibility for legacy compatibility
    """
    
    def __init__(self,
                 base_image_bytes: bytes,
                 original_prompt: str,
                 user_name: str,
                 user_id: int,
                 aspect_ratio: str,
                 product_category: str,
                 additional_metadata: Optional[Dict] = None):
        self._base_image_bytes = base_image_bytes
        self._original_prompt = original_prompt
        self._user_info = {
            'user_name': user_name,
            'user_id': user_id
        }
        self._aspect_ratio = self._convert_aspect_ratio(aspect_ratio)
        self._category = self._convert_category(product_category)
        self._metadata = additional_metadata or {}
        
        logger.debug(f"LegacyMockupContextAdapter created for category {product_category}, aspect ratio {aspect_ratio}")
    
    @property
    def base_image_bytes(self) -> bytes:
        return self._base_image_bytes
    
    @property
    def original_prompt(self) -> str:
        return self._original_prompt
    
    @property
    def user_info(self) -> Dict[str, Any]:
        return self._user_info
    
    @property
    def category(self) -> MockupCategory:
        return self._category
    
    @property
    def aspect_ratio(self) -> AspectRatio:
        return self._aspect_ratio
    
    @property
    def metadata(self) -> Dict[str, Any]:
        return self._metadata
    
    def _convert_aspect_ratio(self, aspect_ratio_str: str) -> AspectRatio:
        """Convert string aspect ratio to enum"""
        aspect_ratio_map = {
            '16:9': AspectRatio.RATIO_16_9,
            '9:16': AspectRatio.RATIO_9_16,
            '1:1': AspectRatio.RATIO_1_1,
            '4:3': AspectRatio.RATIO_4_3,
            '3:4': AspectRatio.RATIO_3_4,
            '21:9': AspectRatio.RATIO_21_9
        }
        
        return aspect_ratio_map.get(aspect_ratio_str, AspectRatio.RATIO_16_9)
    
    def _convert_category(self, category_str: str) -> MockupCategory:
        """Convert string category to enum"""
        category_map = {
            'playmat': MockupCategory.PLAYMAT,
            'atc': MockupCategory.ATC,
            'shirt': MockupCategory.SHIRT,
            'hoodie': MockupCategory.HOODIE,
            'sweatshirt': MockupCategory.SWEATSHIRT,
            'phone_case': MockupCategory.PHONE_CASE,
            'pinback_button': MockupCategory.PINBACK_BUTTON,
            'sticker': MockupCategory.STICKER,
            'notebook': MockupCategory.NOTEBOOK,
            'mug': MockupCategory.MUG,
            'poster': MockupCategory.POSTER,
            'canvas': MockupCategory.CANVAS,
            'business_card': MockupCategory.BUSINESS_CARD,
            'instant_film': MockupCategory.INSTANT_FILM,
            'general': MockupCategory.GENERAL
        }
        
        return category_map.get(category_str.lower(), MockupCategory.GENERAL)


def create_context_from_dict(context_dict: Dict[str, Any]) -> MockupContextInterface:
    """
    Create a context from a dictionary
    Useful for API calls and serialization
    """
    return LegacyMockupContextAdapter(
        base_image_bytes=context_dict.get('base_image_bytes', b''),
        original_prompt=context_dict.get('original_prompt', ''),
        user_name=context_dict.get('user_name', 'unknown'),
        user_id=context_dict.get('user_id', 0),
        aspect_ratio=context_dict.get('aspect_ratio', '16:9'),
        product_category=context_dict.get('product_category', 'general'),
        additional_metadata=context_dict.get('additional_metadata')
    )


def create_context_from_legacy_params(**kwargs) -> MockupContextInterface:
    """
    Create a context from legacy function parameters
    Drop-in replacement for legacy function calls
    """
    return LegacyMockupContextAdapter(
        base_image_bytes=kwargs.get('base_image_bytes', b''),
        original_prompt=kwargs.get('original_prompt', ''),
        user_name=kwargs.get('user_name', 'unknown'),
        user_id=kwargs.get('user_id', 0),
        aspect_ratio=kwargs.get('aspect_ratio', '16:9'),
        product_category=kwargs.get('product_category', 'general'),
        additional_metadata=kwargs.get('additional_metadata')
    )


class MockupResultAdapter:
    """
    Adapter for converting new MockupResult to legacy format
    SOLID: Single Responsibility for result conversion
    """
    
    @staticmethod
    def to_legacy_format(result) -> Dict[str, Any]:
        """Convert MockupResult to legacy dictionary format"""
        return {
            'success': result.success,
            'image_bytes': result.image_bytes,
            'image_url': result.image_url,
            'generator_id': result.generator_id,
            'processing_time': result.processing_time,
            'metadata': result.metadata,
            'error_message': result.error_message,
            'warnings': result.warnings,
            'created_at': result.created_at.isoformat() if result.created_at else None,
            'job_id': result.job_id
        }
    
    @staticmethod
    def from_legacy_format(legacy_dict: Dict[str, Any]):
        """Convert legacy dictionary format to MockupResult"""
        from .models import MockupResult
        
        if legacy_dict.get('success', False):
            return MockupResult.success_result(
                job_id=legacy_dict.get('job_id', ''),
                image_bytes=legacy_dict.get('image_bytes'),
                generator_id=legacy_dict.get('generator_id', 'unknown'),
                metadata=legacy_dict.get('metadata', {})
            )
        else:
            return MockupResult.failure_result(
                job_id=legacy_dict.get('job_id', ''),
                error_message=legacy_dict.get('error_message', 'Unknown error'),
                generator_id=legacy_dict.get('generator_id', 'unknown')
            )