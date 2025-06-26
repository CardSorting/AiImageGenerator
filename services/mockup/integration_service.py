"""
Mockup Integration Service - SOLID Principle Implementation
Seamless integration with existing Discord bot and WooCommerce systems
"""

import logging
from typing import Dict, List, Optional, Any
import asyncio

from .migration_service import get_migration_service
from .adapter import create_context_from_dict
from .models import MockupConfiguration

logger = logging.getLogger(__name__)


class MockupIntegrationService:
    """
    Integration service for connecting new mockup system with existing codebase
    SOLID: Single Responsibility for system integration
    """
    
    def __init__(self, editing_service):
        self.editing_service = editing_service
        self.migration_service = get_migration_service(editing_service)
        self._initialized = False
        
        logger.info("MockupIntegrationService initialized")
    
    async def initialize(self):
        """Initialize the integration service"""
        try:
            # Initialize new mockup system
            await self.migration_service.initialize_new_system()
            
            # Validate system
            validation = await self.migration_service.validate_migration()
            if not validation['is_valid']:
                raise RuntimeError(f"System validation failed: {validation['validation_errors']}")
            
            self._initialized = True
            logger.info("MockupIntegrationService successfully initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize integration service: {str(e)}")
            raise
    
    async def generate_product_mockup(self,
                                    base_image_bytes: bytes,
                                    original_prompt: str,
                                    user_name: str,
                                    user_id: int,
                                    aspect_ratio: str,
                                    product_category: str,
                                    additional_metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Main entry point for product mockup generation
        Drop-in replacement for existing mockup functions
        """
        try:
            # Ensure system is initialized
            if not self._initialized:
                await self.initialize()
            
            # Use migration service for backward compatibility
            result = await self.migration_service.migrate_legacy_call(
                base_image_bytes=base_image_bytes,
                original_prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio=aspect_ratio,
                product_category=product_category,
                additional_metadata=additional_metadata
            )
            
            return result
            
        except Exception as e:
            error_msg = f"Product mockup generation failed: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'error_message': error_msg,
                'integration_error': True
            }
    
    async def generate_multiple_mockups(self, requests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate multiple mockups concurrently"""
        try:
            if not self._initialized:
                await self.initialize()
            
            # Create tasks for concurrent execution
            tasks = []
            for request in requests:
                task = self.generate_product_mockup(**request)
                tasks.append(task)
            
            # Execute all tasks concurrently
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Handle any exceptions
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append({
                        'success': False,
                        'error_message': f"Concurrent execution error: {str(result)}",
                        'request_index': i
                    })
                else:
                    processed_results.append(result)
            
            return processed_results
            
        except Exception as e:
            logger.error(f"Multiple mockup generation failed: {str(e)}")
            # Return error for all requests
            return [{'success': False, 'error_message': str(e)} for _ in requests]
    
    def get_supported_categories(self) -> List[str]:
        """Get list of supported product categories"""
        from .models import MockupCategory
        return [category.value for category in MockupCategory]
    
    def get_supported_aspect_ratios(self) -> List[str]:
        """Get list of supported aspect ratios"""
        from .models import AspectRatio
        return [ratio.value for ratio in AspectRatio]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        try:
            migration_status = self.migration_service.get_migration_status()
            
            status = {
                'integration_service_initialized': self._initialized,
                'migration_service_status': migration_status,
                'supported_categories': self.get_supported_categories(),
                'supported_aspect_ratios': self.get_supported_aspect_ratios(),
                'editing_service_available': self.editing_service is not None
            }
            
            # Add orchestrator metrics if available
            if self.migration_service.new_orchestrator:
                try:
                    metrics = self.migration_service.new_orchestrator.get_orchestration_metrics()
                    status['orchestrator_metrics'] = metrics
                except Exception as e:
                    status['orchestrator_metrics_error'] = str(e)
            
            return status
            
        except Exception as e:
            return {
                'error': f"Failed to get system status: {str(e)}",
                'integration_service_initialized': self._initialized
            }
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        health_status = {
            'overall_health': 'UNKNOWN',
            'components': {},
            'timestamp': logger.info("Starting health check...")
        }
        
        try:
            # Check integration service
            health_status['components']['integration_service'] = {
                'status': 'HEALTHY' if self._initialized else 'UNHEALTHY',
                'initialized': self._initialized
            }
            
            # Check migration service
            migration_status = self.migration_service.get_migration_status()
            health_status['components']['migration_service'] = {
                'status': 'HEALTHY' if migration_status['new_system_initialized'] else 'UNHEALTHY',
                'details': migration_status
            }
            
            # Check editing service
            health_status['components']['editing_service'] = {
                'status': 'HEALTHY' if self.editing_service else 'UNHEALTHY',
                'available': self.editing_service is not None
            }
            
            # Check orchestrator
            if self.migration_service.new_orchestrator:
                try:
                    metrics = self.migration_service.new_orchestrator.get_orchestration_metrics()
                    health_status['components']['orchestrator'] = {
                        'status': 'HEALTHY',
                        'active_generators': metrics.get('registry_info', {}).get('total_generators', 0)
                    }
                except Exception as e:
                    health_status['components']['orchestrator'] = {
                        'status': 'UNHEALTHY',
                        'error': str(e)
                    }
            else:
                health_status['components']['orchestrator'] = {
                    'status': 'UNHEALTHY',
                    'error': 'Not initialized'
                }
            
            # Determine overall health
            component_statuses = [comp['status'] for comp in health_status['components'].values()]
            if all(status == 'HEALTHY' for status in component_statuses):
                health_status['overall_health'] = 'HEALTHY'
            elif any(status == 'HEALTHY' for status in component_statuses):
                health_status['overall_health'] = 'DEGRADED'
            else:
                health_status['overall_health'] = 'UNHEALTHY'
            
            logger.info(f"Health check completed: {health_status['overall_health']}")
            
        except Exception as e:
            health_status['overall_health'] = 'UNHEALTHY'
            health_status['error'] = str(e)
            logger.error(f"Health check failed: {str(e)}")
        
        return health_status


# Global integration service instance
_integration_service: Optional[MockupIntegrationService] = None


def get_integration_service(editing_service=None) -> MockupIntegrationService:
    """Get or create global integration service instance"""
    global _integration_service
    
    if _integration_service is None:
        if editing_service is None:
            raise ValueError("editing_service is required for first initialization")
        _integration_service = MockupIntegrationService(editing_service)
    
    return _integration_service


# Convenience functions for easy integration

async def generate_mockup(base_image_bytes: bytes,
                         original_prompt: str,
                         user_name: str,
                         user_id: int,
                         aspect_ratio: str,
                         product_category: str,
                         additional_metadata: Optional[Dict] = None,
                         editing_service=None) -> Dict[str, Any]:
    """
    Convenience function for mockup generation
    Can be used as drop-in replacement throughout the codebase
    """
    if editing_service:
        service = MockupIntegrationService(editing_service)
        await service.initialize()
    else:
        service = get_integration_service()
    
    return await service.generate_product_mockup(
        base_image_bytes=base_image_bytes,
        original_prompt=original_prompt,
        user_name=user_name,
        user_id=user_id,
        aspect_ratio=aspect_ratio,
        product_category=product_category,
        additional_metadata=additional_metadata
    )


async def get_mockup_system_status(editing_service=None) -> Dict[str, Any]:
    """Get current mockup system status"""
    if editing_service:
        service = MockupIntegrationService(editing_service)
    else:
        service = get_integration_service()
    
    return service.get_system_status()


async def perform_mockup_health_check(editing_service=None) -> Dict[str, Any]:
    """Perform mockup system health check"""
    if editing_service:
        service = MockupIntegrationService(editing_service)
        await service.initialize()
    else:
        service = get_integration_service()
    
    return await service.health_check()