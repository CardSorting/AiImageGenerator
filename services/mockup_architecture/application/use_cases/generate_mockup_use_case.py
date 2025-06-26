"""
Generate Mockup Use Case - Application layer business logic
"""

from typing import Optional, Dict, Any
import logging

from ..dtos.mockup_request_dto import MockupRequestDTO
from ..dtos.mockup_response_dto import MockupResponseDTO
from ..interfaces.mockup_generator_interface import MockupGeneratorInterface
from ..interfaces.queue_service_interface import QueueServiceInterface
from ...domain.entities.mockup import Mockup
from ...domain.entities.product import Product
from ...domain.repositories.mockup_repository import MockupRepository
from ...domain.repositories.product_repository import ProductRepository
from ...domain.value_objects.mockup_type import MockupType
from ...shared.exceptions.domain_exceptions import ProductNotFoundError, MockupGenerationError

logger = logging.getLogger(__name__)


class GenerateMockupUseCase:
    """
    Use case for generating product mockups
    Orchestrates the mockup generation workflow while maintaining business rules
    """
    
    def __init__(self,
                 mockup_repository: MockupRepository,
                 product_repository: ProductRepository,
                 mockup_generator: MockupGeneratorInterface,
                 queue_service: QueueServiceInterface):
        """
        Initialize the use case with required dependencies
        
        Args:
            mockup_repository: Repository for mockup persistence
            product_repository: Repository for product data access
            mockup_generator: Service for generating mockups
            queue_service: Service for managing async processing
        """
        self.mockup_repository = mockup_repository
        self.product_repository = product_repository
        self.mockup_generator = mockup_generator
        self.queue_service = queue_service
    
    async def execute(self, request: MockupRequestDTO) -> MockupResponseDTO:
        """
        Execute the mockup generation use case
        
        Args:
            request: Mockup generation request
            
        Returns:
            Response containing mockup details and status
            
        Raises:
            ProductNotFoundError: If the product doesn't exist
            MockupGenerationError: If mockup generation fails
        """
        try:
            # Validate product exists
            product = await self.product_repository.find_by_id(request.product_id)
            if not product:
                raise ProductNotFoundError(f"Product not found: {request.product_id}")
            
            # Create mockup type from request
            mockup_type = self._create_mockup_type(request)
            
            # Apply business rules
            self._validate_mockup_request(product, mockup_type, request)
            
            # Create mockup entity
            mockup = Mockup.create_new(
                product_id=request.product_id,
                mockup_type=mockup_type,
                generation_prompt=self._build_generation_prompt(product, request),
                priority=self._calculate_priority(request),
                metadata=request.metadata
            )
            
            # Save mockup to repository
            saved_mockup = await self.mockup_repository.save(mockup)
            
            # Queue for async processing if requested
            if request.async_processing:
                await self.queue_service.enqueue_mockup(saved_mockup)
                logger.info(f"Mockup {saved_mockup.id} queued for async processing")
                
                return MockupResponseDTO.from_entity(
                    mockup=saved_mockup,
                    status="queued",
                    message="Mockup queued for processing"
                )
            else:
                # Process synchronously
                result = await self._process_mockup_sync(saved_mockup, product)
                return result
                
        except ProductNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to generate mockup: {str(e)}")
            raise MockupGenerationError(f"Mockup generation failed: {str(e)}")
    
    async def _process_mockup_sync(self, mockup: Mockup, product: Product) -> MockupResponseDTO:
        """Process mockup synchronously"""
        try:
            # Mark as processing
            mockup.start_processing()
            await self.mockup_repository.save(mockup)
            
            # Generate mockup
            result = await self.mockup_generator.generate_mockup(
                base_image=product.image_data,
                prompt=mockup.generation_prompt,
                mockup_type=mockup.mockup_type,
                metadata=mockup.metadata
            )
            
            if result and result.get('image_data'):
                # Complete successfully
                mockup.complete_successfully(
                    image_data=result['image_data'],
                    completion_metadata=result.get('metadata', {})
                )
                await self.mockup_repository.save(mockup)
                
                return MockupResponseDTO.from_entity(
                    mockup=mockup,
                    status="completed",
                    message="Mockup generated successfully"
                )
            else:
                # Mark as failed
                error_message = result.get('error', 'Unknown generation error')
                mockup.fail_with_error(error_message)
                await self.mockup_repository.save(mockup)
                
                raise MockupGenerationError(f"Generation failed: {error_message}")
                
        except Exception as e:
            # Mark as failed and save
            mockup.fail_with_error(str(e))
            await self.mockup_repository.save(mockup)
            raise
    
    def _create_mockup_type(self, request: MockupRequestDTO) -> MockupType:
        """Create mockup type from request"""
        type_mapping = {
            "product_showcase": MockupType.product_showcase(),
            "lifestyle": MockupType.lifestyle(),
            "collection": MockupType.collection_display(),
            "context": MockupType.context_usage(),
            "professional": MockupType.professional_flat(),
            "artistic": MockupType.artistic_composition()
        }
        
        mockup_type = type_mapping.get(request.mockup_type_id)
        if not mockup_type:
            # Default to product showcase
            mockup_type = MockupType.product_showcase()
            
        return mockup_type
    
    def _validate_mockup_request(self, product: Product, mockup_type: MockupType, request: MockupRequestDTO):
        """Validate business rules for mockup generation"""
        # Check aspect ratio compatibility
        if not product.aspect_ratio.is_compatible_with_category(product.category.category_type):
            raise MockupGenerationError(
                f"Product aspect ratio {product.aspect_ratio.value} not compatible with "
                f"category {product.category.value}"
            )
        
        # Check if mockup type requires context and context is provided
        if mockup_type.requires_context() and not request.context_metadata:
            raise MockupGenerationError(
                f"Mockup type {mockup_type.type_id} requires context metadata"
            )
    
    def _build_generation_prompt(self, product: Product, request: MockupRequestDTO) -> str:
        """Build the generation prompt for the mockup"""
        base_prompt = f"Transform this {product.category.get_display_name().lower()} artwork"
        
        # Add mockup type specific instructions
        mockup_type = self._create_mockup_type(request)
        style_keywords = mockup_type.get_style_keywords()
        
        if style_keywords:
            style_text = ", ".join(style_keywords)
            base_prompt += f" into a {style_text} mockup"
        
        # Add context if provided
        if request.context_metadata:
            context = request.context_metadata.get('setting', '')
            if context:
                base_prompt += f" in a {context} setting"
        
        # Add original prompt context
        base_prompt += f". Original concept: {product.prompt}"
        
        return base_prompt
    
    def _calculate_priority(self, request: MockupRequestDTO) -> int:
        """Calculate processing priority based on request"""
        base_priority = 5
        
        # Adjust for user tier
        if request.user_tier == "pro":
            base_priority -= 3
        elif request.user_tier == "premium":
            base_priority -= 1
        
        # Adjust for urgency
        if request.urgent:
            base_priority -= 2
        
        # Override with explicit priority
        if request.priority is not None:
            base_priority = request.priority
        
        return max(1, base_priority)  # Minimum priority of 1