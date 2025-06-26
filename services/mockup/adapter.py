"""
Mockup System Adapter - SOLID Principle: Adapter Pattern
Bridges the gap between old and new mockup systems for seamless migration
"""

import logging
from typing import Dict, Any, Optional

from .interfaces import MockupContextInterface
from .models import MockupContext, UserInfo, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class LegacyMockupContextAdapter(MockupContextInterface):
    """
    Adapter to convert legacy context to new MockupContextInterface
    SOLID: Adapter Pattern for seamless integration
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
        
        # Convert string enums to proper enums
        try:
            self._aspect_ratio = AspectRatio(aspect_ratio)
        except ValueError:
            REDACTED_SECRETf"Unknown aspect ratio: {aspect_ratio}, defaulting to SQUARE")
            self._aspect_ratio = AspectRatio.SQUARE
        
        try:
            self._category = MockupCategory(product_category)
        except ValueError:
            REDACTED_SECRETf"Unknown category: {product_category}, defaulting to GENERAL")
            self._category = MockupCategory.GENERAL
        
        self._metadata = additional_metadata or {}
    
    @property
    def base_image_bytes(self) -> bytes:
        """Get base image data"""
        return self._base_image_bytes
    
    @property
    def original_prompt(self) -> str:
        """Get original prompt"""
        return self._original_prompt
    
    @property
    def user_info(self) -> Dict[str, Any]:
        """Get user information"""
        return self._user_info
    
    @property
    def aspect_ratio(self) -> AspectRatio:
        """Get aspect ratio"""
        return self._aspect_ratio
    
    @property
    def category(self) -> MockupCategory:
        """Get mockup category"""
        return self._category
    
    @property
    def metadata(self) -> Dict[str, Any]:
        """Get additional metadata"""
        return self._metadata
    
    @classmethod
    def from_legacy_context(cls, legacy_context) -> 'LegacyMockupContextAdapter':
        """Create adapter from legacy context object"""
        return cls(
            base_image_bytes=legacy_context.base_image_bytes,
            original_prompt=legacy_context.original_prompt,
            user_name=legacy_context.user_name,
            user_id=legacy_context.user_id,
            aspect_ratio=legacy_context.aspect_ratio,
            product_category=legacy_context.product_category,
            additional_metadata=getattr(legacy_context, 'additional_metadata', {})
        )


class NewMockupContextAdapter:
    """
    Adapter to convert new MockupContext to interface-compatible format
    """
    
    @staticmethod
    def from_mockup_context(context: MockupContext) -> MockupContextInterface:
        """Convert MockupContext to interface-compatible format"""
        
        class MockupContextImpl(MockupContextInterface):
            def __init__(self, ctx: MockupContext):
                self._context = ctx
            
            @property
            def base_image_bytes(self) -> bytes:
                return self._context.base_image_bytes
            
            @property
            def original_prompt(self) -> str:
                return self._context.original_prompt
            
            @property
            def user_info(self) -> Dict[str, Any]:
                return {
                    'user_name': self._context.user_name,
                    'user_id': self._context.user_id,
                    'additional_info': self._context.user_info.additional_info
                }
            
            @property
            def aspect_ratio(self) -> AspectRatio:
                return self._context.aspect_ratio
            
            @property
            def category(self) -> MockupCategory:
                return self._context.category
            
            @property
            def metadata(self) -> Dict[str, Any]:
                return self._context.metadata
        
        return MockupContextImpl(context)


class LegacyGeneratorAdapter:
    """
    Adapter to use legacy generators with new interface
    Allows gradual migration from old to new system
    """
    
    def __init__(self, legacy_generator):
        self.legacy_generator = legacy_generator
    
    async def generate_mockup(self, context: MockupContextInterface) -> Dict[str, Any]:
        """Generate mockup using legacy generator"""
        try:
            # Convert new context to legacy format
            legacy_context_dict = {
                'base_image_bytes': context.base_image_bytes,
                'original_prompt': context.original_prompt,
                'user_name': context.user_info.get('user_name', 'unknown'),
                'user_id': context.user_info.get('user_id', 0),
                'aspect_ratio': context.aspect_ratio.value,
                'product_category': context.category.value,
                'additional_metadata': context.metadata
            }
            
            # Create legacy context object
            LegacyContext = type('LegacyContext', (), legacy_context_dict)
            legacy_context = LegacyContext()
            
            # Call legacy generator
            result = await self.legacy_generator.generate_mockup(legacy_context)
            
            return result
            
        except Exception as e:
            logger.error(f"Legacy generator adapter failed: {str(e)}")
            return {
                'success': False,
                'error_message': f"Legacy adapter error: {str(e)}"
            }
    
    def get_generator_id(self) -> str:
        """Get generator ID from legacy generator"""
        if hasattr(self.legacy_generator, 'get_generator_id'):
            return f"legacy_{self.legacy_generator.get_generator_id()}"
        return f"legacy_{self.legacy_generator.__class__.__name__}"
    
    def get_display_name(self) -> str:
        """Get display name from legacy generator"""
        if hasattr(self.legacy_generator, 'get_display_name'):
            return f"Legacy {self.legacy_generator.get_display_name()}"
        return f"Legacy {self.legacy_generator.__class__.__name__}"


def create_context_from_dict(data: Dict[str, Any]) -> MockupContextInterface:
    """
    Factory function to create context from dictionary data
    Supports both legacy and new format data
    """
    required_fields = ['base_image_bytes', 'original_prompt', 'user_name', 'user_id', 'aspect_ratio', 'category']
    
    # Validate required fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        raise ValueError(f"Missing required fields: {missing_fields}")
    
    # Handle legacy 'product_category' field
    category = data.get('category') or data.get('product_category')
    if not category:
        raise ValueError("Category or product_category must be provided")
    
    return LegacyMockupContextAdapter(
        base_image_bytes=data['base_image_bytes'],
        original_prompt=data['original_prompt'],
        user_name=data['user_name'],
        user_id=data['user_id'],
        aspect_ratio=data['aspect_ratio'],
        product_category=category,
        additional_metadata=data.get('metadata', {})
    )