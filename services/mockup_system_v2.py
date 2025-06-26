"""
Mockup System V2 - SOLID-Compliant Architecture
Complete replacement for the fragmented mockup system with clear pipeline and SOLID principles

This module provides a unified interface to the new SOLID-compliant mockup system
while maintaining backward compatibility with existing code.
"""

import logging
from typing import Dict, List, Optional, Any
import asyncio

from .mockup.integration_service import get_integration_service, generate_mockup
from .mockup.models import MockupCategory, AspectRatio, MockupConfiguration
from .mockup.migration_service import get_migration_service

logger = logging.getLogger(__name__)


class MockupSystemV2:
    """
    Unified interface for SOLID-compliant mockup system
    Replaces fragmented legacy components with clear, organized architecture
    """
    
    def __init__(self, editing_service):
        self.editing_service = editing_service
        self.integration_service = get_integration_service(editing_service)
        self._system_ready = False
        
        logger.info("MockupSystemV2 initialized with SOLID architecture")
    
    async def initialize(self):
        """Initialize the mockup system"""
        try:
            await self.integration_service.initialize()
            self._system_ready = True
            logger.info("MockupSystemV2 ready for operation")
            
        except Exception as e:
            logger.error(f"Failed to initialize MockupSystemV2: {str(e)}")
            raise
    
    async def generate_product_mockup(self,
                                    base_image_bytes: bytes,
                                    prompt: str,
                                    user_name: str,
                                    user_id: int,
                                    aspect_ratio: str = "16:9",
                                    category: str = "general",
                                    metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Generate product mockup with SOLID architecture
        
        Args:
            base_image_bytes: Original image data
            prompt: Description for mockup generation
            user_name: User name
            user_id: User ID
            aspect_ratio: Image aspect ratio (16:9, 1:1, 9:16, etc.)
            category: Product category (playmat, shirt, mug, etc.)
            metadata: Additional metadata
            
        Returns:
            Dictionary with mockup result
        """
        if not self._system_ready:
            await self.initialize()
        
        return await self.integration_service.generate_product_mockup(
            base_image_bytes=base_image_bytes,
            original_prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            aspect_ratio=aspect_ratio,
            product_category=category,
            additional_metadata=metadata
        )
    
    async def generate_multiple_mockups(self, requests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate multiple mockups concurrently"""
        if not self._system_ready:
            await self.initialize()
        
        return await self.integration_service.generate_multiple_mockups(requests)
    
    def get_supported_categories(self) -> List[str]:
        """Get all supported product categories"""
        return [category.value for category in MockupCategory]
    
    def get_supported_aspect_ratios(self) -> List[str]:
        """Get all supported aspect ratios"""
        return [ratio.value for ratio in AspectRatio]
    
    def get_category_info(self) -> Dict[str, str]:
        """Get detailed category information"""
        return {
            "playmat": "Gaming playmats and table mats",
            "atc": "Artist Trading Cards",
            "poster": "Wall posters and prints",
            "sticker": "Vinyl stickers and decals",
            "canvas": "Canvas prints and gallery art",
            "shirt": "T-shirts and casual wear",
            "hoodie": "Hoodies and sweatshirts",
            "sweatshirt": "Sweatshirts and pullovers",
            "phone_case": "Phone cases and mobile accessories",
            "pinback_button": "Collectible buttons and badges",
            "notebook": "Notebooks and journals",
            "mug": "Coffee mugs and drinkware",
            "business_card": "Professional business cards",
            "instant_film": "Vintage instant film prints",
            "general": "General product mockups"
        }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return self.integration_service.get_system_status()
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform system health check"""
        return await self.integration_service.health_check()
    
    def get_architecture_info(self) -> Dict[str, Any]:
        """Get information about the SOLID architecture"""
        return {
            "architecture": "SOLID-Compliant",
            "version": "2.0",
            "principles": {
                "single_responsibility": "Each component has one clear purpose",
                "open_closed": "Extensible without modifying existing code",
                "liskov_substitution": "Generators are interchangeable",
                "interface_segregation": "Clear, focused interfaces",
                "dependency_inversion": "Depends on abstractions, not concretions"
            },
            "components": {
                "MockupOrchestrator": "Coordinates the complete generation process",
                "MockupExecutor": "Executes generation jobs with error handling",
                "MockupRegistry": "Manages generator registration and discovery",
                "MockupValidator": "Validates contexts, jobs, and results",
                "MockupQueue": "Priority-based job queue with concurrency control",
                "MockupGenerators": "Specialized generators for each product type",
                "MockupProcessors": "Image and metadata processing",
                "MockupStrategies": "Strategy pattern for generation approaches"
            },
            "benefits": [
                "Clear separation of concerns",
                "Easy testing and debugging",
                "Simple extensibility for new product types",
                "Robust error handling and recovery",
                "Comprehensive metrics and monitoring",
                "Backward compatibility with existing code"
            ]
        }


# Backward compatibility functions

async def generate_playmat_mockup(base_image_bytes: bytes, prompt: str, user_name: str, user_id: int) -> Dict[str, Any]:
    """Generate playmat mockup - backward compatibility"""
    system = MockupSystemV2(editing_service=None)  # Will use global service
    return await system.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        prompt=prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio="16:9",
        category="playmat"
    )


async def generate_shirt_mockup(base_image_bytes: bytes, prompt: str, user_name: str, user_id: int) -> Dict[str, Any]:
    """Generate shirt mockup - backward compatibility"""
    system = MockupSystemV2(editing_service=None)  # Will use global service
    return await system.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        prompt=prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio="1:1",
        category="shirt"
    )


async def generate_atc_mockup(base_image_bytes: bytes, prompt: str, user_name: str, user_id: int) -> Dict[str, Any]:
    """Generate ATC mockup - backward compatibility"""
    system = MockupSystemV2(editing_service=None)  # Will use global service
    return await system.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        prompt=prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio="9:16",
        category="atc"
    )


# Factory function for easy instantiation
def create_mockup_system(editing_service) -> MockupSystemV2:
    """Create a new MockupSystemV2 instance"""
    return MockupSystemV2(editing_service)


# System validation function
async def validate_mockup_system(editing_service) -> Dict[str, Any]:
    """Validate the complete mockup system"""
    try:
        system = MockupSystemV2(editing_service)
        await system.initialize()
        
        # Run health check
        health = await system.health_check()
        
        # Get system status
        status = await system.get_system_status()
        
        validation_result = {
            "system_valid": health["overall_health"] == "HEALTHY",
            "health_check": health,
            "system_status": status,
            "architecture_info": system.get_architecture_info(),
            "supported_categories": system.get_supported_categories(),
            "supported_aspect_ratios": system.get_supported_aspect_ratios()
        }
        
        logger.info(f"System validation completed: {'PASSED' if validation_result['system_valid'] else 'FAILED'}")
        return validation_result
        
    except Exception as e:
        logger.error(f"System validation failed: {str(e)}")
        return {
            "system_valid": False,
            "error": str(e),
            "validation_failed": True
        }