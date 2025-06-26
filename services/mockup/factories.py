"""
Mockup System Factories - SOLID Principle: Single Responsibility
Factory classes for creating mockup system components
"""

import logging
from typing import Dict, List, Optional, Any, Type

from .interfaces import MockupFactoryInterface, MockupGeneratorInterface
from .models import (
    MockupContext, MockupJob, MockupCategory, AspectRatio, 
    UserInfo, MockupJobPriority, MockupConfiguration
)
from .core import MockupOrchestrator, MockupExecutor
from .registry import MockupRegistry
from .validators import MockupValidator
from .queue import MockupJobQueue, MockupJobScheduler

logger = logging.getLogger(__name__)


class MockupContextFactory(MockupFactoryInterface):
    """Factory for creating MockupContext objects - SOLID: Single Responsibility"""
    
    def create(self, **kwargs) -> MockupContext:
        """Create MockupContext from parameters"""
        try:
            # Extract required parameters
            base_image_bytes = kwargs.get('base_image_bytes')
            original_prompt = kwargs.get('original_prompt')
            user_id = kwargs.get('user_id')
            user_name = kwargs.get('user_name')
            category = kwargs.get('category')
            aspect_ratio = kwargs.get('aspect_ratio')
            
            # Validate required parameters
            if not base_image_bytes:
                raise ValueError("base_image_bytes is required")
            if not original_prompt:
                raise ValueError("original_prompt is required")
            if user_id is None:
                raise ValueError("user_id is required")
            if not user_name:
                raise ValueError("user_name is required")
            if not category:
                raise ValueError("category is required")
            if not aspect_ratio:
                raise ValueError("aspect_ratio is required")
            
            # Convert string parameters to enums if needed
            if isinstance(category, str):
                category = MockupCategory(category)
            if isinstance(aspect_ratio, str):
                aspect_ratio = AspectRatio(aspect_ratio)
            
            # Create user info
            user_info = UserInfo(
                user_id=user_id,
                user_name=user_name,
                additional_info=kwargs.get('user_additional_info')
            )
            
            # Create context
            context = MockupContext(
                base_image_bytes=base_image_bytes,
                original_prompt=original_prompt,
                user_info=user_info,
                aspect_ratio=aspect_ratio,
                category=category,
                metadata=kwargs.get('metadata', {})
            )
            
            logger.debug(f"Created MockupContext for user {user_name} with category {category.value}")
            return context
            
        except Exception as e:
            logger.error(f"Failed to create MockupContext: {str(e)}")
            raise
    
    def can_create(self, **kwargs) -> bool:
        """Check if factory can create MockupContext with given parameters"""
        required_params = ['base_image_bytes', 'original_prompt', 'user_id', 'user_name', 'category', 'aspect_ratio']
        return all(param in kwargs and kwargs[param] is not None for param in required_params)


class MockupJobFactory(MockupFactoryInterface):
    """Factory for creating MockupJob objects - SOLID: Single Responsibility"""
    
    def create(self, **kwargs) -> MockupJob:
        """Create MockupJob from parameters"""
        try:
            context = kwargs.get('context')
            if not context:
                raise ValueError("context is required")
            
            priority = kwargs.get('priority', MockupJobPriority.NORMAL)
            if isinstance(priority, str):
                priority = MockupJobPriority[priority.upper()]
            
            generator_id = kwargs.get('generator_id')
            max_retries = kwargs.get('max_retries', 3)
            job_metadata = kwargs.get('metadata', {})
            
            # Create job
            job = MockupJob.create(context, priority)
            job.generator_id = generator_id
            job.max_retries = max_retries
            job.metadata = job_metadata
            
            logger.debug(f"Created MockupJob {job.job_id} with priority {priority.name}")
            return job
            
        except Exception as e:
            logger.error(f"Failed to create MockupJob: {str(e)}")
            raise
    
    def can_create(self, **kwargs) -> bool:
        """Check if factory can create MockupJob with given parameters"""
        return 'context' in kwargs and kwargs['context'] is not None


class MockupGeneratorFactory(MockupFactoryInterface):
    """Factory for creating and registering mockup generators - SOLID: Single Responsibility"""
    
    def __init__(self):
        self._generator_classes: Dict[str, Type[MockupGeneratorInterface]] = {}
        self._registered_instances: Dict[str, MockupGeneratorInterface] = {}
    
    def register_generator_class(self, generator_type: str, generator_class: Type[MockupGeneratorInterface]):
        """Register a generator class for creation"""
        self._generator_classes[generator_type] = generator_class
        logger.info(f"Registered generator class: {generator_type}")
    
    def create(self, **kwargs) -> MockupGeneratorInterface:
        """Create generator instance from parameters"""
        generator_type = kwargs.get('generator_type')
        if not generator_type:
            raise ValueError("generator_type is required")
        
        if generator_type not in self._generator_classes:
            raise ValueError(f"Unknown generator type: {generator_type}")
        
        # Check if instance already exists
        instance_key = f"{generator_type}_{hash(frozenset(kwargs.items()))}"
        if instance_key in self._registered_instances:
            return self._registered_instances[instance_key]
        
        # Create new instance
        generator_class = self._generator_classes[generator_type]
        
        try:
            # Extract parameters needed for generator
            editing_service = kwargs.get('editing_service')
            priority = kwargs.get('priority', 1)
            
            # Create instance
            generator = generator_class(editing_service, priority=priority)
            
            # Cache instance
            self._registered_instances[instance_key] = generator
            
            logger.info(f"Created generator instance: {generator.get_generator_id()}")
            return generator
            
        except Exception as e:
            logger.error(f"Failed to create generator {generator_type}: {str(e)}")
            raise
    
    def can_create(self, **kwargs) -> bool:
        """Check if factory can create generator with given parameters"""
        generator_type = kwargs.get('generator_type')
        return generator_type in self._generator_classes
    
    def get_available_types(self) -> List[str]:
        """Get list of available generator types"""
        return list(self._generator_classes.keys())
    
    def create_all_generators(self, editing_service, **kwargs) -> List[MockupGeneratorInterface]:
        """Create instances of all registered generator types"""
        generators = []
        
        for generator_type in self._generator_classes:
            try:
                generator = self.create(
                    generator_type=generator_type,
                    editing_service=editing_service,
                    **kwargs
                )
                generators.append(generator)
            except Exception as e:
                logger.error(f"Failed to create generator {generator_type}: {str(e)}")
        
        logger.info(f"Created {len(generators)} generators")
        return generators


class MockupSystemFactory(MockupFactoryInterface):
    """Factory for creating complete mockup system instances - SOLID: Single Responsibility"""
    
    def __init__(self):
        self.context_factory = MockupContextFactory()
        self.job_factory = MockupJobFactory()
        self.generator_factory = MockupGeneratorFactory()
    
    def create(self, **kwargs) -> MockupOrchestrator:
        """Create complete mockup system"""
        try:
            # Get configuration
            config = kwargs.get('config', MockupConfiguration())
            editing_service = kwargs.get('editing_service')
            
            if not editing_service:
                raise ValueError("editing_service is required")
            
            # Create core components
            registry = MockupRegistry()
            validator = MockupValidator()
            queue = MockupJobQueue(
                max_size=config.queue_size_limit,
                max_concurrent=config.max_concurrent_jobs
            )
            executor = MockupExecutor(registry, validator)
            
            # Create orchestrator
            orchestrator = MockupOrchestrator(
                registry=registry,
                executor=executor,
                queue=queue,
                validator=validator,
                config=config
            )
            
            # Register generators if provided
            generators = kwargs.get('generators', [])
            for generator in generators:
                registry.register_generator(generator)
            
            logger.info("Created complete mockup system")
            return orchestrator
            
        except Exception as e:
            logger.error(f"Failed to create mockup system: {str(e)}")
            raise
    
    def can_create(self, **kwargs) -> bool:
        """Check if factory can create mockup system with given parameters"""
        return 'editing_service' in kwargs and kwargs['editing_service'] is not None
    
    def create_with_generators(self, editing_service, generator_configs: List[Dict[str, Any]], 
                             config: Optional[MockupConfiguration] = None) -> MockupOrchestrator:
        """Create mockup system with specific generator configurations"""
        # Create generators
        generators = []
        for gen_config in generator_configs:
            try:
                generator = self.generator_factory.create(
                    editing_service=editing_service,
                    **gen_config
                )
                generators.append(generator)
            except Exception as e:
                REDACTED_SECRETf"Failed to create generator from config {gen_config}: {str(e)}")
        
        # Create system
        return self.create(
            editing_service=editing_service,
            generators=generators,
            config=config or MockupConfiguration()
        )


class MockupComponentFactory:
    """Factory for creating individual mockup system components"""
    
    @staticmethod
    def create_registry() -> MockupRegistry:
        """Create registry instance"""
        return MockupRegistry()
    
    @staticmethod
    def create_validator(min_image_size: int = 1024, max_image_size: int = 50 * 1024 * 1024) -> MockupValidator:
        """Create validator instance"""
        return MockupValidator(min_image_size, max_image_size)
    
    @staticmethod
    def create_queue(max_size: int = 1000, max_concurrent: int = 3) -> MockupJobQueue:
        """Create queue instance"""
        return MockupJobQueue(max_size, max_concurrent)
    
    @staticmethod
    def create_executor(registry: MockupRegistry, validator: MockupValidator) -> MockupExecutor:
        """Create executor instance"""
        return MockupExecutor(registry, validator)
    
    @staticmethod
    def create_scheduler(queue: MockupJobQueue, executor: MockupExecutor) -> MockupJobScheduler:
        """Create scheduler instance"""
        return MockupJobScheduler(queue, executor)
    
    @staticmethod
    def create_orchestrator(registry: MockupRegistry, executor: MockupExecutor, 
                          queue: MockupJobQueue, validator: MockupValidator,
                          config: MockupConfiguration) -> MockupOrchestrator:
        """Create orchestrator instance"""
        return MockupOrchestrator(registry, executor, queue, validator, config)