import logging
from typing import Optional, Dict, Tuple, List
from .image_generation_service import ImageGenerationService
from .session_management_service import SessionManagementService
from .metadata_service import MetadataService
from .image_editing_service import ImageEditingService
from .product_mockup_service import ProductMockupService
from .mockup_queue import MockupQueue
from .sync_queue import SyncQueue
from .woocommerce_service_v2 import WooCommerceService

logger = logging.getLogger(__name__)

class ImageOrchestrationService:
    """
    Main orchestration service that coordinates specialized image services
    Replaces the monolithic ImageService with better separation of concerns
    """
    
    def __init__(self, gemini_api_key: str, fal_api_key: REDACTED_SECRET = None, woocommerce_service=None):
        """
        Initialize the image orchestration service with all specialized services
        
        Args:
            gemini_api_key: Google Gemini API key for image generation
            fal_api_key: FAL AI API key for FLUX.1 Kontext image editing (optional)
            woocommerce_service: Optional WooCommerce service for product syncing
        """
        # Initialize specialized services
        self.generation_service = ImageGenerationService(gemini_api_key)
        self.session_service = SessionManagementService()
        self.metadata_service = MetadataService()
        
        # Only initialize editing service if FAL key is provided
        if fal_api_key:
            self.editing_service = ImageEditingService(fal_api_key)
            self.mockup_service = ProductMockupService(self.editing_service)
            logger.info("FLUX.1 Kontext image editing service initialized")
            logger.info("Product mockup service initialized")
        else:
            self.editing_service = None
            self.mockup_service = None
            logger.info("Image editing and mockup services disabled - FAL_KEY not provided")
        
        # Initialize sync queue for WooCommerce operations
        self.sync_queue = SyncQueue(woocommerce_service) if woocommerce_service else None
        
        # Initialize dedicated mockup queue to prevent collisions
        if self.mockup_service and self.sync_queue:
            self.mockup_queue = MockupQueue(self.mockup_service, self.sync_queue)
            logger.info("Dedicated mockup queue initialized for collision prevention")
        else:
            self.mockup_queue = None
        
        self.woocommerce_service = woocommerce_service
        
        # Log architecture information if using new SOLID-compliant WooCommerce service
        if woocommerce_service and hasattr(woocommerce_service, 'get_architecture_info'):
            arch_info = woocommerce_service.get_architecture_info()
            logger.info(f"Using {arch_info['architecture']} WooCommerce service v{arch_info['version']}")
        elif woocommerce_service:
            logger.info("Using legacy WooCommerce service")
    
    async def create_new_image(self, user_id: int, channel_id: int, prompt: str, 
                              user_name: str = None, aspect_ratio: str = "16:9") -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Create a fresh new image using the generation service
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: User's image prompt
            user_name: Discord user name for WooCommerce sync
            aspect_ratio: Image aspect ratio
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        try:
            # Always end any existing session to ensure fresh start
            self.session_service.end_session(user_id, channel_id)
            
            # Generate new image
            generation_result = await self.generation_service.generate_new_image(prompt, aspect_ratio)
            
            if not generation_result:
                return None, None, False
            
            # Create metadata for the new image
            metadata = self.metadata_service.create_new_image_metadata(
                prompt=prompt,
                revised_prompt=generation_result['revised_prompt'],
                aspect_ratio=aspect_ratio,
                generation_data=generation_result
            )
            
            # Queue main image for WooCommerce sync immediately
            sync_job_id = await self._queue_sync_job(
                generation_result['image_bytes'], prompt, user_name, user_id, aspect_ratio
            )
            
            # Queue mockup generation asynchronously to prevent pipeline collisions
            mockup_job_id = None
            if self.mockup_queue:
                mockup_job_id = await self.mockup_queue.add_mockup_job(
                    generation_result['image_bytes'], prompt, user_name, user_id, aspect_ratio, priority=1
                )
                logger.info(f"Queued mockup generation job: {mockup_job_id}")
            
            # Set empty mockups for immediate response (mockups will be generated asynchronously)
            additional_mockups = []
            
            # Add sync metadata
            metadata = self.metadata_service.add_sync_metadata(
                metadata, sync_job_id, self.sync_queue is not None
            )
            
            # Add mockup metadata
            if additional_mockups:
                metadata['additional_mockups'] = len(additional_mockups)
                metadata['mockup_types'] = [mockup.get('display_name', mockup['type']) for mockup in additional_mockups]
            
            logger.info(f"Created new image for user {user_id} with {len(additional_mockups)} mockups: {prompt[:100]}...")
            return generation_result['image_bytes'], metadata, False
            
        except Exception as e:
            logger.error(f"Error in create_new_image: {e}")
            return None, None, False
    
    async def apply_style_transformation(self, user_id: int, original_prompt: str, 
                                       style: str, user_name: str = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Apply a style transformation to create a new styled image
        
        Args:
            user_id: Discord user ID
            original_prompt: Original image prompt
            style: Style to apply
            user_name: Discord user name for WooCommerce sync
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        try:
            # Generate style-transformed image
            generation_result = await self.generation_service.generate_style_transformation(original_prompt, style)
            
            if not generation_result:
                return None, None, True
            
            # Create style transformation metadata
            metadata = self.metadata_service.create_style_transformation_metadata(
                original_prompt=original_prompt,
                style=style,
                style_prompt=generation_result['style_prompt'],
                generation_data=generation_result
            )
            
            # Queue WooCommerce sync for styled images
            sync_job_id = await self._queue_sync_job(
                generation_result['image_bytes'], generation_result['style_prompt'], 
                user_name, user_id, "16:9"
            )
            
            # Add sync metadata
            metadata = self.metadata_service.add_sync_metadata(
                metadata, sync_job_id, self.sync_queue is not None
            )
            
            logger.info(f"Applied {style} style transformation for user {user_id}")
            return generation_result['image_bytes'], metadata, True
            
        except Exception as e:
            logger.error(f"Error in apply_style_transformation: {e}")
            return None, None, True
    
    async def edit_image_with_reference(self, user_id: int, channel_id: int, prompt: str, 
                                       reference_images: List[Dict], mask_file_id: REDACTED_SECRET = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Edit an image using reference images and optional mask
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: Edit instruction
            reference_images: List of image data dicts
            mask_file_id: Optional mask file ID for inpainting
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        if not self.editing_service:
            logger.error("Image editing service not available - OpenAI API key required")
            return None, None, True
        
        try:
            # Validate edit request
            is_valid, error_msg = self.editing_service.validate_edit_request(prompt, reference_images)
            if not is_valid:
                logger.error(f"Invalid edit request: {error_msg}")
                return None, None, True
            
            # Perform the edit
            edit_result = await self.editing_service.edit_image_with_reference(
                prompt, reference_images, mask_file_id
            )
            
            if not edit_result:
                return None, None, True
            
            # Create edit metadata
            metadata = self.metadata_service.create_edit_metadata(
                edit_instruction=prompt,
                revised_prompt=edit_result['revised_prompt'],
                reference_count=len(reference_images),
                has_mask=mask_file_id is not None
            )
            
            logger.info(f"Edited image with {len(reference_images)} references for user {user_id}")
            return edit_result['image_bytes'], metadata, True
            
        except Exception as e:
            logger.error(f"Error in edit_image_with_reference: {e}")
            return None, None, True
    
    async def process_attachments(self, attachments) -> Tuple[List[Dict], REDACTED_SECRET]:
        """
        Process Discord attachments for image editing
        
        Args:
            attachments: List of Discord attachment objects
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        if not self.editing_service:
            return [], "Image editing service not available - OpenAI API key required"
        
        return await self.editing_service.process_discord_attachments(attachments)
    
    async def generate_product_mockups(self, image_bytes: bytes, original_prompt: str, 
                                     user_name: str, user_id: int, product_category: str) -> List[Dict]:
        """
        Generate product mockups for a specific category using the registry-based service
        
        Args:
            image_bytes: Original generated image bytes
            original_prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            product_category: Product category for mockup generation
            
        Returns:
            List of mockup dictionaries
        """
        if not self.mockup_service:
            REDACTED_SECRET"Product mockup service not available")
            return []
        
        try:
            # Use the mockup service to generate mockups for the specific category
            from services.mockup_registry import MockupContext, ProductCategory, AspectRatio
            
            # Create mockup context
            context = MockupContext(
                base_image_bytes=image_bytes,
                original_prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio="1:1",  # Default for individual mockups
                product_category=product_category
            )
            
            # Get compatible generators for the specified category
            registry = self.mockup_service.registry
            try:
                category_enum = ProductCategory(product_category)
                generators = registry.get_generators_for_category(category_enum)
            except ValueError:
                # Fallback to general category
                generators = registry.get_generators_for_category(ProductCategory.GENERAL)
            
            if not generators:
                logger.info(f"No generators available for category {product_category}")
                return []
            
            # Generate mockup using the first available generator for this category
            generator = generators[0]  # Use highest priority generator
            mockup = await generator.generate_mockup(context)
            
            if mockup:
                logger.info(f"Generated {generator.get_display_name()} mockup for user {user_id}")
                return [mockup]
            else:
                REDACTED_SECRETf"Failed to generate mockup for category {product_category}")
                return []
                
        except Exception as e:
            logger.error(f"Error generating product mockups: {e}")
            return []
    
    async def generate_single_product_mockup(self, base_image_bytes: bytes, original_prompt: str, 
                                           user_name: str, user_id: int, product_category: str, 
                                           priority: str = "normal") -> Dict:
        """
        Generate a single product mockup using the SOLID-compliant mockup system
        
        Args:
            base_image_bytes: Original image bytes
            original_prompt: Original prompt used to generate the image
            user_name: Discord user name
            user_id: Discord user ID
            product_category: Product category for mockup
            priority: Priority level for processing
            
        Returns:
            Dict with success status, image_bytes, and metadata
        """
        if not self.mockup_service:
            return {
                'success': False,
                'error_message': 'Product mockup service not available'
            }
        
        try:
            # Queue the mockup generation job for asynchronous processing
            job_id = await self.mockup_queue.add_job(
                base_image_bytes=base_image_bytes,
                original_prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                product_category=product_category,
                priority=priority
            )
            
            # Wait for the job to complete (with timeout)
            import asyncio
            timeout = 60  # 60 second timeout for button clicks
            
            try:
                result = await asyncio.wait_for(
                    self.mockup_queue.wait_for_completion(job_id),
                    timeout=timeout
                )
                
                if result and result.get('success'):
                    logger.info(f"Successfully generated {product_category} mockup for user {user_id}")
                    return result
                else:
                    error_msg = result.get('error_message', 'Unknown error') if result else 'Job failed'
                    logger.error(f"Mockup generation failed: {error_msg}")
                    return {
                        'success': False,
                        'error_message': f"Failed to generate {product_category} mockup: {error_msg}"
                    }
                    
            except asyncio.TimeoutError:
                logger.error(f"Mockup generation timed out for user {user_id}")
                return {
                    'success': False,
                    'error_message': f"Mockup generation timed out - please try again"
                }
                
        except Exception as e:
            logger.error(f"Error in generate_single_product_mockup: {e}")
            return {
                'success': False,
                'error_message': f"Error generating mockup: {str(e)}"
            }
    
    async def queue_category_product_sync(self, image_bytes: bytes, prompt: str, 
                                        user_name: str, user_id: int, product_category: str):
        """
        Queue WooCommerce product sync for specific category using SOLID-compliant architecture
        
        Args:
            image_bytes: Product mockup image bytes
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            product_category: Product category (shirt, hoodie, phone_case, etc.)
        """
        if not self.woocommerce_service:
            REDACTED_SECRET"WooCommerce service not available for category product sync")
            return
        
        try:
            # Use the extensible product factory to create category-specific product
            sync_data = {
                "image_bytes": image_bytes,
                "prompt": prompt,
                "user_name": user_name,
                "user_id": user_id,
                "product_category": product_category,
                "sync_type": "category_product"
            }
            
            # Queue the sync operation
            await self.sync_queue.add_sync_job(sync_data)
            logger.info(f"Queued {product_category} product sync for user {user_name}")
            
        except Exception as e:
            logger.error(f"Error queuing {product_category} product sync: {e}")
    
    def get_session_info(self, user_id: int, channel_id: int) -> Optional[Dict]:
        """Get information about user's active session"""
        return self.session_service.get_session_info(user_id, channel_id)
    
    def end_session(self, user_id: int, channel_id: int) -> Tuple[bool, Optional[Dict]]:
        """End user's editing session"""
        return self.session_service.end_session(user_id, channel_id)
    
    async def start_sync_queue(self):
        """Start the WooCommerce sync queue worker"""
        if self.sync_queue:
            await self.sync_queue.start()
            logger.info("WooCommerce sync queue started")
        
        if self.mockup_queue:
            await self.mockup_queue.start()
            logger.info("Mockup generation queue started")
    
    async def stop_sync_queue(self):
        """Stop the WooCommerce sync queue worker"""
        if self.sync_queue:
            await self.sync_queue.stop()
            logger.info("WooCommerce sync queue stopped")
        
        if self.mockup_queue:
            await self.mockup_queue.stop()
            logger.info("Mockup generation queue stopped")
    
    def get_sync_status(self, job_id: str) -> Optional[Dict]:
        """Get status of a WooCommerce sync job"""
        if self.sync_queue:
            return self.sync_queue.get_job_status(job_id)
        return None
    
    def get_sync_stats(self) -> Dict:
        """Get WooCommerce sync queue statistics"""
        if self.sync_queue:
            return self.sync_queue.get_queue_stats()
        return {
            'queue_size': 0,
            'running': False,
            'processed_jobs': 0,
            'successful_jobs': 0,
            'failed_jobs': 0,
            'woocommerce_enabled': False
        }
    
    def get_service_stats(self) -> Dict:
        """Get overall service statistics"""
        stats = {
            'session_stats': self.session_service.get_session_stats(),
            'sync_stats': self.get_sync_stats(),
            'editing_available': self.editing_service is not None,
            'generation_available': True,
            'woocommerce_enabled': self.sync_queue is not None
        }
        
        return stats
    
    async def _queue_sync_job(self, image_bytes: bytes, prompt: str, user_name: str, 
                             user_id: int, aspect_ratio: str) -> REDACTED_SECRET:
        """
        Queue a WooCommerce sync job (internal helper)
        
        Returns:
            Sync job ID if queued successfully, None otherwise
        """
        if not self.sync_queue or not user_name:
            return None
        
        try:
            sync_job_id = await self.sync_queue.add_sync_job(
                image_bytes, prompt, user_name, user_id, aspect_ratio
            )
            logger.info(f"Queued WooCommerce sync job: {sync_job_id}")
            return sync_job_id
            
        except Exception as e:
            REDACTED_SECRETf"Failed to queue WooCommerce sync: {e}")
            return None
    

    
    async def _queue_sync_job_with_mockups(self, main_image_bytes: bytes, prompt: str, user_name: str, 
                                         user_id: int, aspect_ratio: str, mockups: List[Dict]) -> REDACTED_SECRET:
        """
        Queue WooCommerce sync job for main image and additional mockups
        
        Args:
            main_image_bytes: Main generated image bytes
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio
            mockups: List of additional mockup images
            
        Returns:
            Sync job ID if queued successfully, None otherwise
        """
        if not self.sync_queue or not user_name:
            return None
        
        try:
            # Queue main image sync
            main_sync_job_id = await self.sync_queue.add_sync_job(
                main_image_bytes, prompt, user_name, user_id, aspect_ratio
            )
            
            # Queue mockup syncs as separate products
            for i, mockup in enumerate(mockups):
                mockup_prompt = f"{prompt} - {mockup['type'].replace('_', ' ').title()}"
                await self.sync_queue.add_sync_job(
                    mockup['image_bytes'], mockup_prompt, user_name, user_id, aspect_ratio,
                    product_type=f"playmat_{mockup['type']}"
                )
                logger.info(f"Queued {mockup['type']} mockup sync for user {user_id}")
            
            logger.info(f"Queued main sync job: {main_sync_job_id} with {len(mockups)} mockups")
            return main_sync_job_id
            
        except Exception as e:
            REDACTED_SECRETf"Failed to queue WooCommerce sync with mockups: {e}")
            # Fallback to original sync method
            return await self._queue_sync_job(main_image_bytes, prompt, user_name, user_id, aspect_ratio)