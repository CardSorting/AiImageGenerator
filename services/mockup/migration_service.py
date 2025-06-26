"""
Mockup System Migration Service - SOLID Principle Implementation
Handles seamless migration from old to new mockup system
"""

import logging
from typing import Dict, List, Optional, Any
import asyncio

from .core import MockupOrchestrator
from .adapter import LegacyMockupContextAdapter, create_context_from_dict
from .generators import *
from .factories import MockupSystemFactory
from .models import MockupConfiguration

logger = logging.getLogger(__name__)


class MockupMigrationService:
    """
    Migration service for transitioning from legacy to new mockup system
    SOLID: Single Responsibility for migration coordination
    """
    
    def __init__(self, editing_service):
        self.editing_service = editing_service
        self.new_orchestrator: Optional[MockupOrchestrator] = None
        self.legacy_generators = []
        self._migration_completed = False
        
        logger.info("MockupMigrationService initialized")
    
    async def initialize_new_system(self) -> MockupOrchestrator:
        """Initialize the new SOLID-compliant mockup system"""
        try:
            # Create all new generators
            generators = [
                # Playmat generators
                PlaymatProductShowcaseGenerator(self.editing_service, priority=1),
                PlaymatLifestyleGenerator(self.editing_service, priority=2),
                
                # Apparel generators
                ShirtMockupGenerator(self.editing_service, priority=1),
                HoodieMockupGenerator(self.editing_service, priority=1),
                SweatshirtMockupGenerator(self.editing_service, priority=1),
                
                # Accessory generators
                PhoneCaseMockupGenerator(self.editing_service, priority=1),
                PinbackButtonGenerator(self.editing_service, priority=1),
                StickerMockupGenerator(self.editing_service, priority=1),
                NotebookMockupGenerator(self.editing_service, priority=1),
                MugMockupGenerator(self.editing_service, priority=1),
                
                # Print generators
                PosterFramedGenerator(self.editing_service, priority=1),
                CanvasGalleryGenerator(self.editing_service, priority=1),
                BusinessCardMockupGenerator(self.editing_service, priority=1),
                InstantFilmMockupGenerator(self.editing_service, priority=1),
                ATCProductDisplayGenerator(self.editing_service, priority=1),
                ATCCollectionGenerator(self.editing_service, priority=2),
                
                # General fallback
                GeneralProductGenerator(self.editing_service, priority=10)
            ]
            
            # Create system configuration
            config = MockupConfiguration(
                max_concurrent_jobs=3,
                job_timeout_seconds=300,
                max_retries=3,
                enable_metrics=True
            )
            
            # Create new system
            factory = MockupSystemFactory()
            self.new_orchestrator = factory.create(
                editing_service=self.editing_service,
                generators=generators,
                config=config
            )
            
            logger.info(f"New mockup system initialized with {len(generators)} generators")
            return self.new_orchestrator
            
        except Exception as e:
            logger.error(f"Failed to initialize new mockup system: {str(e)}")
            raise
    
    async def migrate_legacy_call(self, 
                                 base_image_bytes: bytes,
                                 original_prompt: str,
                                 user_name: str,
                                 user_id: int,
                                 aspect_ratio: str,
                                 product_category: str,
                                 additional_metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Migrate a legacy mockup generation call to the new system
        Provides backward compatibility during transition
        """
        try:
            # Ensure new system is initialized
            if not self.new_orchestrator:
                await self.initialize_new_system()
            
            # Create context using adapter
            context = LegacyMockupContextAdapter(
                base_image_bytes=base_image_bytes,
                original_prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio=aspect_ratio,
                product_category=product_category,
                additional_metadata=additional_metadata
            )
            
            # Execute using new system
            result = await self.new_orchestrator.orchestrate_mockup(context)
            
            # Convert result to legacy format
            legacy_result = self._convert_result_to_legacy_format(result)
            
            logger.info(f"Successfully migrated legacy call for user {user_name}")
            return legacy_result
            
        except Exception as e:
            error_msg = f"Migration failed: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'error_message': error_msg,
                'migration_error': True
            }
    
    def _convert_result_to_legacy_format(self, result) -> Dict[str, Any]:
        """Convert new MockupResult to legacy format"""
        return {
            'success': result.success,
            'image_bytes': result.image_bytes,
            'image_url': result.image_url,
            'generator_id': result.generator_id,
            'processing_time': result.processing_time,
            'metadata': result.metadata,
            'error_message': result.error_message,
            'warnings': result.warnings,
            'created_at': result.created_at.isoformat() if result.created_at else None
        }
    
    async def validate_migration(self) -> Dict[str, Any]:
        """Validate that migration is working correctly"""
        validation_results = {
            'new_system_initialized': self.new_orchestrator is not None,
            'generators_count': 0,
            'categories_supported': [],
            'aspect_ratios_supported': [],
            'validation_errors': []
        }
        
        try:
            if self.new_orchestrator:
                metrics = self.new_orchestrator.get_orchestration_metrics()
                registry_info = metrics.get('registry_info', {})
                
                validation_results['generators_count'] = registry_info.get('total_generators', 0)
                validation_results['categories_supported'] = list(registry_info.get('category_statistics', {}).keys())
                validation_results['aspect_ratios_supported'] = list(registry_info.get('aspect_ratio_statistics', {}).keys())
                
                # Check minimum requirements
                if validation_results['generators_count'] < 15:
                    validation_results['validation_errors'].append(f"Expected at least 15 generators, found {validation_results['generators_count']}")
                
                if len(validation_results['categories_supported']) < 10:
                    validation_results['validation_errors'].append(f"Expected at least 10 categories, found {len(validation_results['categories_supported'])}")
            
            else:
                validation_results['validation_errors'].append("New system not initialized")
        
        except Exception as e:
            validation_results['validation_errors'].append(f"Validation error: {str(e)}")
        
        validation_results['is_valid'] = len(validation_results['validation_errors']) == 0
        
        return validation_results
    
    async def test_migration_with_sample_data(self) -> Dict[str, Any]:
        """Test migration with sample data to ensure everything works"""
        test_results = {
            'tests_run': 0,
            'tests_passed': 0,
            'test_details': []
        }
        
        # Sample test data
        test_cases = [
            {
                'name': 'Playmat Test',
                'base_image_bytes': b'\x89PNG\r\n\x1a\n' + b'0' * 100,  # Minimal PNG
                'original_prompt': 'Test playmat artwork',
                'user_name': 'test_user',
                'user_id': 12345,
                'aspect_ratio': '16:9',
                'product_category': 'playmat'
            },
            {
                'name': 'Shirt Test',
                'base_image_bytes': b'\x89PNG\r\n\x1a\n' + b'0' * 100,  # Minimal PNG
                'original_prompt': 'Test shirt design',
                'user_name': 'test_user',
                'user_id': 12345,
                'aspect_ratio': '1:1',
                'product_category': 'shirt'
            },
            {
                'name': 'ATC Test',
                'base_image_bytes': b'\x89PNG\r\n\x1a\n' + b'0' * 100,  # Minimal PNG
                'original_prompt': 'Test ATC artwork',
                'user_name': 'test_user',
                'user_id': 12345,
                'aspect_ratio': '9:16',
                'product_category': 'atc'
            }
        ]
        
        for test_case in test_cases:
            test_results['tests_run'] += 1
            try:
                # Run test without actual image generation (dry run)
                context = LegacyMockupContextAdapter(**test_case)
                
                # Validate context creation
                if context.category and context.aspect_ratio:
                    test_results['tests_passed'] += 1
                    test_results['test_details'].append({
                        'name': test_case['name'],
                        'status': 'PASSED',
                        'message': 'Context created successfully'
                    })
                else:
                    test_results['test_details'].append({
                        'name': test_case['name'],
                        'status': 'FAILED',
                        'message': 'Context creation failed'
                    })
                    
            except Exception as e:
                test_results['test_details'].append({
                    'name': test_case['name'],
                    'status': 'FAILED',
                    'message': f'Test failed: {str(e)}'
                })
        
        test_results['success_rate'] = test_results['tests_passed'] / test_results['tests_run'] if test_results['tests_run'] > 0 else 0
        
        return test_results
    
    def get_migration_status(self) -> Dict[str, Any]:
        """Get current migration status"""
        return {
            'migration_service_initialized': True,
            'new_system_initialized': self.new_orchestrator is not None,
            'migration_completed': self._migration_completed,
            'editing_service_available': self.editing_service is not None,
            'legacy_generators_count': len(self.legacy_generators)
        }
    
    async def complete_migration(self):
        """Mark migration as completed"""
        try:
            # Run final validation
            validation = await self.validate_migration()
            
            if validation['is_valid']:
                self._migration_completed = True
                logger.info("Migration completed successfully")
            else:
                logger.error(f"Migration validation failed: {validation['validation_errors']}")
                raise RuntimeError(f"Migration validation failed: {validation['validation_errors']}")
                
        except Exception as e:
            logger.error(f"Failed to complete migration: {str(e)}")
            raise


# Global migration service instance
_migration_service: Optional[MockupMigrationService] = None


def get_migration_service(editing_service=None) -> MockupMigrationService:
    """Get or create global migration service instance"""
    global _migration_service
    
    if _migration_service is None:
        if editing_service is None:
            raise ValueError("editing_service is required for first initialization")
        _migration_service = MockupMigrationService(editing_service)
    
    return _migration_service


async def migrate_legacy_mockup_call(**kwargs) -> Dict[str, Any]:
    """
    Convenience function for migrating legacy mockup calls
    Can be used as drop-in replacement for legacy mockup functions
    """
    migration_service = get_migration_service()
    return await migration_service.migrate_legacy_call(**kwargs)