"""
Mockup System - SOLID-Compliant Architecture
A comprehensive system for product mockup generation following SOLID principles
"""

from .interfaces import MockupGeneratorInterface, MockupContextInterface
from .core import MockupOrchestrator, MockupExecutor
from .registry import MockupRegistry
from .factories import MockupGeneratorFactory, MockupContextFactory
from .strategies import MockupStrategyManager
from .queue import MockupJobQueue, MockupJobScheduler
from .models import MockupJob, MockupResult, MockupCategory, AspectRatio
from .validators import MockupValidator, MockupJobValidator
from .processors import MockupImageProcessor, MockupMetadataProcessor

__all__ = [
    # Core interfaces
    'MockupGeneratorInterface',
    'MockupContextInterface',
    
    # Core components
    'MockupOrchestrator',
    'MockupExecutor',
    'MockupRegistry',
    
    # Factories
    'MockupGeneratorFactory',
    'MockupContextFactory',
    
    # Strategy management
    'MockupStrategyManager',
    
    # Queue system
    'MockupJobQueue',
    'MockupJobScheduler',
    
    # Models
    'MockupJob',
    'MockupResult',
    'MockupCategory',
    'AspectRatio',
    
    # Validators
    'MockupValidator',
    'MockupJobValidator',
    
    # Processors
    'MockupImageProcessor',
    'MockupMetadataProcessor'
]