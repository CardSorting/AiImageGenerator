"""
Mockup System V2 - SOLID-Compliant Architecture
Complete mockup generation system following all SOLID principles
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

from .mockup.models import (
    MockupCategory, AspectRatio, MockupJob, MockupResult, 
    MockupContext, UserInfo, MockupJobPriority, MockupConfiguration
)
from .mockup.core import MockupOrchestrator, MockupExecutor
from .mockup.registry import MockupRegistry
from .mockup.queue import MockupQueue
from .mockup.validators import MockupValidator
from .mockup.factories import MockupSystemFactory
from .mockup.generators import *

logger = logging.getLogger(__name__)


class MockupSystemV2:
    """
    Complete SOLID-compliant mockup system
    Single entry point for all mockup operations
    """
    
    def __init__(self, editing_service):
        """Initialize the complete mockup system"""
        self.editing_service = editing_service
        self.orchestrator = None
        self.executor = None
        self.registry = None
        self.queue = None
        self.validator = None
        self._initialized = False
        
        logger.info("MockupSystemV2 created - SOLID architecture")
    
    async def initialize(self):
        """Initialize all system components"""
        if self._initialized:
            return
        
        try:
            # Create system factory
            factory = MockupSystemFactory()
            
            # Create all generators
            generators = factory.create_all_generators(self.editing_service)
            
            # Create system configuration
            config = factory.create_default_config()
            
            # Create complete system
            self.orchestrator = factory.create(
                editing_service=self.editing_service,
                generators=generators,
                config=config
            )
            
            # Extract components for direct access
            self.registry = self.orchestrator.registry
            self.executor = self.orchestrator.executor
            self.queue = self.orchestrator.queue
            self.validator = self.orchestrator.validator
            
            self._initialized = True
            logger.info(f"MockupSystemV2 initialized with {len(generators)} generators")
            
        except Exception as e:
            logger.error(f"Failed to initialize MockupSystemV2: {str(e)}")
            raise
    
    async def generate_product_mockup(
        self,
        base_image_bytes: bytes,
        prompt: str,
        user_name: str,
        user_id: int,
        aspect_ratio: str,
        category: str,
        priority: str = "normal"
    ) -> Dict[str, Any]:
        """Generate a product mockup"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Convert string enums
            aspect_ratio_enum = AspectRatio(aspect_ratio)
            category_enum = MockupCategory(category)
            priority_enum = MockupJobPriority.NORMAL
            
            if priority.lower() == "high":
                priority_enum = MockupJobPriority.HIGH
            elif priority.lower() == "urgent":
                priority_enum = MockupJobPriority.URGENT
            elif priority.lower() == "low":
                priority_enum = MockupJobPriority.LOW
            
            # Create context
            user_info = UserInfo(user_id=user_id, user_name=user_name)
            context = MockupContext(
                base_image_bytes=base_image_bytes,
                original_prompt=prompt,
                user_info=user_info,
                aspect_ratio=aspect_ratio_enum,
                category=category_enum
            )
            
            # Generate mockup
            result = await self.orchestrator.generate_mockup(context)
            
            return {
                'success': result.success,
                'image_bytes': result.image_bytes,
                'image_url': result.image_url,
                'generator_id': result.generator_id,
                'processing_time': result.processing_time,
                'metadata': result.metadata,
                'error_message': result.error_message,
                'warnings': result.warnings
            }
            
        except Exception as e:
            logger.error(f"Failed to generate mockup: {str(e)}")
            return {
                'success': False,
                'error_message': str(e),
                'image_bytes': None,
                'metadata': {}
            }
    
    async def generate_multiple_mockups(
        self, 
        requests: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate multiple mockups concurrently"""
        if not self._initialized:
            await self.initialize()
        
        tasks = []
        for request in requests:
            task = self.generate_product_mockup(**request)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions
        processed_results = []
        for result in results:
            if isinstance(result, Exception):
                processed_results.append({
                    'success': False,
                    'error_message': str(result),
                    'image_bytes': None,
                    'metadata': {}
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_supported_categories(self) -> List[str]:
        """Get list of supported product categories"""
        return [category.value for category in MockupCategory]
    
    def get_supported_aspect_ratios(self) -> List[str]:
        """Get list of supported aspect ratios"""
        return [ratio.value for ratio in AspectRatio]
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        if not self._initialized:
            return {'initialized': False}
        
        try:
            queue_stats = self.queue.get_queue_stats()
            generator_count = len(self.registry.get_all_generators()) if hasattr(self.registry, 'get_all_generators') else 0
            
            return {
                'initialized': True,
                'active_generators': generator_count,
                'queue_size': queue_stats.get('current_queue_size', 0),
                'processing_jobs': queue_stats.get('current_processing', 0),
                'total_processed': queue_stats.get('total_processed', 0),
                'total_failed': queue_stats.get('total_failed', 0),
                'system_uptime': queue_stats.get('oldest_job_age', 0)
            }
            
        except Exception as e:
            logger.error(f"Failed to get system status: {str(e)}")
            return {'initialized': True, 'error': str(e)}
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform system health check"""
        if not self._initialized:
            return {'overall_health': 'NOT_INITIALIZED'}
        
        try:
            # Check components
            health_status = {
                'overall_health': 'HEALTHY',
                'components': {
                    'orchestrator': 'HEALTHY' if self.orchestrator else 'UNHEALTHY',
                    'registry': 'HEALTHY' if self.registry else 'UNHEALTHY',
                    'executor': 'HEALTHY' if self.executor else 'UNHEALTHY',
                    'queue': 'HEALTHY' if self.queue else 'UNHEALTHY',
                    'validator': 'HEALTHY' if self.validator else 'UNHEALTHY'
                }
            }
            
            # Check if any component is unhealthy
            unhealthy_components = [name for name, status in health_status['components'].items() 
                                 if status == 'UNHEALTHY']
            
            if unhealthy_components:
                health_status['overall_health'] = 'DEGRADED'
                health_status['unhealthy_components'] = unhealthy_components
            
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                'overall_health': 'UNHEALTHY',
                'error': str(e)
            }
    
    def get_architecture_info(self) -> Dict[str, Any]:
        """Get architecture information"""
        return {
            'architecture': 'SOLID-Compliant Mockup System',
            'version': '2.0',
            'principles': [
                'Single Responsibility',
                'Open/Closed',
                'Liskov Substitution',
                'Interface Segregation',
                'Dependency Inversion'
            ],
            'components': {
                'MockupOrchestrator': 'Coordinates all mockup operations',
                'MockupExecutor': 'Executes mockup generation jobs',
                'MockupRegistry': 'Manages generator registration and selection',
                'MockupQueue': 'Priority-based job queue with concurrency control',
                'MockupValidator': 'Validates contexts and jobs',
                'MockupGenerators': 'Specialized generators for each product type'
            },
            'generator_categories': [category.value for category in MockupCategory],
            'supported_ratios': [ratio.value for ratio in AspectRatio]
        }


# Global system instance
_global_system: Optional[MockupSystemV2] = None


async def get_global_system(editing_service=None) -> MockupSystemV2:
    """Get or create global system instance"""
    global _global_system
    
    if _global_system is None:
        if editing_service is None:
            raise ValueError("editing_service required for first initialization")
        _global_system = MockupSystemV2(editing_service)
        await _global_system.initialize()
    
    return _global_system


async def validate_mockup_system(editing_service) -> Dict[str, Any]:
    """Validate the mockup system setup"""
    try:
        # Create test system
        system = MockupSystemV2(editing_service)
        await system.initialize()
        
        # Check components
        health = await system.health_check()
        
        return {
            'system_valid': health['overall_health'] in ['HEALTHY', 'DEGRADED'],
            'health_status': health,
            'supported_categories': system.get_supported_categories(),
            'supported_ratios': system.get_supported_aspect_ratios(),
            'architecture_info': system.get_architecture_info()
        }
        
    except Exception as e:
        logger.error(f"System validation failed: {str(e)}")
        return {
            'system_valid': False,
            'error': str(e)
        }


# Legacy compatibility functions
async def generate_playmat_mockup(base_image_bytes: bytes, prompt: str, user_name: str, user_id: int):
    """Legacy compatibility for playmat mockup generation"""
    system = await get_global_system()
    return await system.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        prompt=prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio="16:9",
        category="playmat"
    )


async def generate_shirt_mockup(base_image_bytes: bytes, prompt: str, user_name: str, user_id: int):
    """Legacy compatibility for shirt mockup generation"""
    system = await get_global_system()
    return await system.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        prompt=prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio="1:1",
        category="shirt"
    )


async def generate_atc_mockup(base_image_bytes: bytes, prompt: str, user_name: str, user_id: int):
    """Legacy compatibility for ATC mockup generation"""
    system = await get_global_system()
    return await system.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        prompt=prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio="9:16",
        category="atc"
    )