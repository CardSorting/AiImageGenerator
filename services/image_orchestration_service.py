import logging
from typing import Optional, Dict, Tuple, List
from .image_generation_service import ImageGenerationService
from .session_management_service import SessionManagementService
from .metadata_service import MetadataService
from .image_editing_service import ImageEditingService
from .mockup_system_v2 import MockupSystemV2
from .sync_queue import SyncQueue
from .woocommerce_service_v2 import WooCommerceService

logger = logging.getLogger(__name__)

class ImageOrchestrationService:
    """
    Main orchestration service that coordinates specialized image services
    Fully migrated to SOLID-compliant mockup system
    """
    
    def __init__(self, gemini_api_key: str, fal_api_key: REDACTED_SECRET = None, woocommerce_service=None):
        """
        Initialize the image orchestration service with SOLID-compliant architecture
        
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
            self.mockup_system = MockupSystemV2(self.editing_service)
            logger.info("FLUX.1 Kontext image editing service initialized")
            logger.info("SOLID-compliant mockup system initialized")
        else:
            self.editing_service = None
            self.mockup_system = None
            logger.info("Image editing and mockup services disabled - FAL_KEY not provided")
        
        # Initialize sync queue for WooCommerce operations
        self.sync_queue = SyncQueue(woocommerce_service) if woocommerce_service else None
        
        # Store WooCommerce service reference
        self.woocommerce_service = woocommerce_service
        
        logger.info("Using SOLID Compliant WooCommerce service v2.0")
    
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
        # Create new session
        session_id = self.session_service.create_session(user_id, channel_id, prompt)
        
        # Generate new image
        image_result = await self.generation_service.generate_new_image(prompt, aspect_ratio)
        image_bytes = image_result['image_bytes'] if image_result else None
        
        if image_bytes:
            # Create metadata
            metadata = self.metadata_service.create_new_image_metadata(
                prompt=prompt,
                revised_prompt=image_result.get('revised_prompt', prompt),
                aspect_ratio=aspect_ratio
            )
            metadata['session_id'] = session_id
            metadata['is_edit'] = False
            
            # Queue WooCommerce sync if enabled
            if self.sync_queue and user_name:
                sync_job_id = await self._queue_sync_job(
                    image_bytes, prompt, user_name or f"user_{user_id}", user_id, aspect_ratio
                )
                if sync_job_id:
                    metadata['sync_job_id'] = sync_job_id
            
            logger.info(f"Generated new image for user {user_id}")
            return image_bytes, metadata, False
        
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
        # Create styled prompt
        styled_prompt = self.generation_service.apply_style_template(original_prompt, style)
        
        # Generate styled image
        image_bytes = await self.generation_service.generate_image(styled_prompt, "16:9")
        
        if image_bytes:
            # Create metadata
            metadata = self.metadata_service.create_image_metadata(
                prompt=styled_prompt,
                aspect_ratio="16:9",
                session_id=None,
                is_edit=True,
                style_applied=style
            )
            
            logger.info(f"Applied {style} style transformation for user {user_id}")
            return image_bytes, metadata, True
        
        return None, None, False
    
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
            REDACTED_SECRET"Image editing service not available")
            return None, None, False
        
        if not reference_images:
            REDACTED_SECRET"No reference images provided for editing")
            return None, None, False
        
        try:
            # Use the first reference image as base
            base_image = reference_images[0]
            
            # Edit the image
            edited_bytes = await self.editing_service.edit_image_with_reference(
                base_image['bytes'], prompt
            )
            
            if edited_bytes:
                # Create metadata
                metadata = self.metadata_service.create_image_metadata(
                    prompt=prompt,
                    aspect_ratio="16:9",
                    session_id=None,
                    is_edit=True,
                    edit_instruction=prompt
                )
                
                logger.info(f"Edited image for user {user_id}")
                return edited_bytes, metadata, True
            
        except Exception as e:
            logger.error(f"Error editing image: {e}")
        
        return None, None, False
    
    async def process_attachments(self, attachments) -> Tuple[List[Dict], REDACTED_SECRET]:
        """
        Process Discord attachments for image editing
        
        Args:
            attachments: List of Discord attachment objects
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        if not self.editing_service:
            return [], "Image editing service not available - FAL API key required"
        
        return await self.editing_service.process_discord_attachments(attachments)
    
    async def generate_product_mockups(self, image_bytes: bytes, original_prompt: str, 
                                     user_name: str, user_id: int, product_category: str) -> List[Dict]:
        """
        Generate product mockups for a specific category using the SOLID-compliant system
        
        Args:
            image_bytes: Original generated image bytes
            original_prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            product_category: Product category for mockup generation
            
        Returns:
            List of mockup dictionaries
        """
        if not self.mockup_system:
            REDACTED_SECRET"Mockup system not available")
            return []
        
        try:
            # Initialize system if needed
            await self.mockup_system.initialize()
            
            # Generate mockup using SOLID-compliant system
            result = await self.mockup_system.generate_product_mockup(
                base_image_bytes=image_bytes,
                prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio="16:9",  # Default for most products
                category=product_category
            )
            
            if result and result.get('success'):
                logger.info(f"Generated mockup for {product_category}")
                return [result]
            else:
                REDACTED_SECRETf"Failed to generate mockup for {product_category}")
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
        if not self.mockup_system:
            return {
                'success': False,
                'error_message': 'SOLID-compliant mockup system not available'
            }
        
        try:
            # Initialize system if needed
            await self.mockup_system.initialize()
            
            # Generate mockup using SOLID-compliant system
            result = await self.mockup_system.generate_product_mockup(
                base_image_bytes=base_image_bytes,
                prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio="1:1",  # Default for individual mockups
                category=product_category
            )
            
            # Debug: Log the result type and content
            logger.info(f"Mockup generation result type: {type(result)}")
            if result:
                logger.info(f"Result has success attribute: {hasattr(result, 'success')}")
                if hasattr(result, 'success'):
                    logger.info(f"Result success value: {result.success}")
                if hasattr(result, 'error_message'):
                    logger.info(f"Result error message: {result.error_message}")
            
            if result and hasattr(result, 'success') and result.success:
                logger.info(f"Successfully generated {product_category} mockup for user {user_id}")
                return {
                    'success': True,
                    'image_bytes': result.image_bytes,
                    'metadata': result.metadata
                }
            else:
                error_msg = getattr(result, 'error_message', 'Unknown error') if result else 'Job failed'
                logger.error(f"Mockup generation failed: {error_msg}")
                return {
                    'success': False,
                    'error_message': f"Failed to generate {product_category} mockup: {error_msg}"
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
            if self.sync_queue:
                await self.sync_queue.add_sync_job(
                    image_bytes=image_bytes,
                    prompt=prompt,
                    user_name=user_name,
                    user_id=user_id,
                    aspect_ratio="1:1",
                    product_category=product_category
                )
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
            await self.sync_queue.start_worker()
            logger.info("WooCommerce sync queue started")
    
    async def stop_sync_queue(self):
        """Stop the WooCommerce sync queue worker"""
        if self.sync_queue:
            await self.sync_queue.stop_worker()
            logger.info("WooCommerce sync queue stopped")
    
    def get_sync_status(self, job_id: str) -> Optional[Dict]:
        """Get status of a WooCommerce sync job"""
        if self.sync_queue:
            return self.sync_queue.get_job_status(job_id)
        return None
    
    def get_sync_stats(self) -> Dict:
        """Get WooCommerce sync queue statistics"""
        if self.sync_queue:
            return self.sync_queue.get_stats()
        return {}
    
    def get_service_stats(self) -> Dict:
        """Get overall service statistics"""
        stats = {
            "generation_service": True,
            "session_service": True,
            "metadata_service": True,
            "editing_service": self.editing_service is not None,
            "mockup_system": self.mockup_system is not None,
            "sync_queue": self.sync_queue is not None,
            "woocommerce_service": self.woocommerce_service is not None
        }
        
        if self.sync_queue:
            stats["sync_stats"] = self.get_sync_stats()
        
        return stats
    
    async def _queue_sync_job(self, image_bytes: bytes, prompt: str, user_name: str, 
                             user_id: int, aspect_ratio: str) -> REDACTED_SECRET:
        """
        Queue a WooCommerce sync job (internal helper)
        
        Returns:
            Sync job ID if queued successfully, None otherwise
        """
        if not self.sync_queue:
            return None
        
        try:
            job_id = await self.sync_queue.add_sync_job(
                image_bytes=image_bytes,
                prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio=aspect_ratio
            )
            return job_id
        except Exception as e:
            logger.error(f"Error queuing sync job: {e}")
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
        # Queue main image sync
        main_job_id = await self._queue_sync_job(
            main_image_bytes, prompt, user_name, user_id, aspect_ratio
        )
        
        # Queue additional mockups
        for mockup in mockups:
            if mockup.get('success') and mockup.get('image_bytes'):
                await self._queue_sync_job(
                    mockup['image_bytes'], f"{prompt} - {mockup.get('type', 'Mockup')}", 
                    user_name, user_id, aspect_ratio
                )
        
        return main_job_id