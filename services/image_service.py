import logging
import base64
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Optional, Dict, Tuple, List
from utils.image_generator import ImageGenerator
from utils.responses_client import ResponsesImageGenerator
from utils.conversation_manager import ConversationManager
from utils.file_manager import FileManager
from .sync_queue import SyncQueue

logger = logging.getLogger(__name__)

class ImageService:
    """Main service for handling all image generation operations"""
    
    def __init__(self, gemini_api_key: str, woocommerce_service=None):
        """
        Initialize image service with all required components
        
        Args:
            gemini_api_key: Gemini API key
            woocommerce_service: Optional WooCommerce service for product syncing
        """
        self.image_generator = ImageGenerator(gemini_api_key)
        # Note: Responses generator and file manager still use OpenAI for multi-turn editing
        # We keep them for now but primary image generation uses Gemini
        self.conversation_manager = ConversationManager()
        self.woocommerce_service = woocommerce_service
        
        # Initialize sync queue for WooCommerce operations
        self.sync_queue = SyncQueue(woocommerce_service) if woocommerce_service else None
    
    async def create_new_image(self, user_id: int, channel_id: int, prompt: str, user_name: str = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Create a fresh new image - always generates a new image without session continuation
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: User's image prompt
            user_name: Discord user name for WooCommerce sync
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        # Always end any existing session to ensure fresh start
        self.end_session(user_id, channel_id)
        return await self._create_new_image(user_id, channel_id, prompt, user_name)
    
    async def _create_new_image(self, user_id: int, channel_id: int, prompt: str, user_name: str = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """Create a new image (no session management for style buttons)"""
        try:
            logger.info(f"Creating new image for user {user_id}: {prompt[:100]}...")
            
            # Generate image using standard generator for one-shot creation
            image_data = await self.image_generator.generate_image(prompt)
            
            if not image_data:
                return None, None, False
            
            # Gemini returns image bytes directly, no need to download
            image_bytes = image_data['image_bytes']
            
            # Queue WooCommerce sync (non-blocking)
            sync_job_id = None
            if self.sync_queue and user_name:
                try:
                    sync_job_id = await self.sync_queue.add_sync_job(
                        image_bytes, prompt, user_name, user_id, "16:9"
                    )
                    logger.info(f"Queued WooCommerce sync job: {sync_job_id}")
                except Exception as e:
                    REDACTED_SECRETf"Failed to queue WooCommerce sync: {e}")
            
            metadata = {
                'prompt': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'enable_style_buttons': True,  # Enable style transformation buttons
                'sync_job_id': sync_job_id,  # Track sync job instead of immediate result
                'woocommerce_enabled': self.sync_queue is not None
            }
            
            return image_bytes, metadata, False
            
        except Exception as e:
            logger.error(f"Error creating new image: {e}")
            return None, None, False

    async def create_new_image_with_aspect_ratio(self, user_id: int, channel_id: int, prompt: str, aspect_ratio: str, user_name: str = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """Create a new image with specific aspect ratio"""
        try:
            logger.info(f"Creating new image with {aspect_ratio} aspect ratio for user {user_id}: {prompt[:100]}...")
            
            # Generate image with specific aspect ratio
            image_data = await self.image_generator.generate_image(prompt, aspect_ratio)
            
            if not image_data:
                return None, None, False
            
            # Gemini returns image bytes directly, no need to download
            image_bytes = image_data['image_bytes']
            
            # Queue WooCommerce sync (non-blocking)
            sync_job_id = None
            if self.sync_queue and user_name:
                try:
                    sync_job_id = await self.sync_queue.add_sync_job(
                        image_bytes, prompt, user_name, user_id, aspect_ratio
                    )
                    logger.info(f"Queued WooCommerce sync job: {sync_job_id}")
                except Exception as e:
                    REDACTED_SECRETf"Failed to queue WooCommerce sync: {e}")
            
            metadata = {
                'prompt': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'aspect_ratio': aspect_ratio,
                'enable_style_buttons': True,
                'sync_job_id': sync_job_id,
                'woocommerce_enabled': self.sync_queue is not None
            }
            
            return image_bytes, metadata, False
            
        except Exception as e:
            logger.error(f"Error creating new image with aspect ratio: {e}")
            return None, None, False
    
    async def start_sync_queue(self):
        """Start the WooCommerce sync queue worker"""
        if self.sync_queue:
            await self.sync_queue.start()
            logger.info("WooCommerce sync queue started")
    
    async def stop_sync_queue(self):
        """Stop the WooCommerce sync queue worker"""
        if self.sync_queue:
            await self.sync_queue.stop()
            logger.info("WooCommerce sync queue stopped")
    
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
    
    async def _edit_existing_image(self, user_id: int, channel_id: int, prompt: str, session) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """Edit existing image in active session"""
        try:
            logger.info(f"Editing existing image for user {user_id}, generation #{session.generation_count + 1}")
            
            # Edit image using Responses API
            image_data = await self.responses_generator.edit_image(
                session.response_id, 
                prompt
            )
            
            if not image_data:
                return None, None, True
            
            # Update session
            self.conversation_manager.update_session(
                user_id, 
                channel_id, 
                image_data['response_id'], 
                image_data['b64_json']
            )
            
            # Convert to bytes
            image_bytes = base64.b64decode(image_data['b64_json'])
            
            metadata = {
                'edit_instruction': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'generation_number': session.generation_count + 1,
                'is_new_session': False
            }
            
            return image_bytes, metadata, True
            
        except Exception as e:
            logger.error(f"Error editing image: {e}")
            return None, None, True
    
    def get_session_info(self, user_id: int, channel_id: int) -> Optional[Dict]:
        """Get information about user's active session"""
        session = self.conversation_manager.get_session(user_id, channel_id)
        
        if not session:
            return None
        
        return {
            'generation_count': session.generation_count,
            'created_at': session.created_at,
            'last_activity': session.last_activity,
            'is_active': True
        }
    
    def end_session(self, user_id: int, channel_id: int) -> Tuple[bool, Optional[Dict]]:
        """
        End user's editing session
        
        Returns:
            Tuple of (success, session_info_before_ending)
        """
        session = self.conversation_manager.get_session(user_id, channel_id)
        
        if not session:
            return False, None
        
        session_info = {
            'generation_count': session.generation_count,
            'duration_minutes': (session.last_activity - session.created_at) / 60
        }
        
        success = self.conversation_manager.end_user_session(user_id, channel_id)
        return success, session_info
    
    async def apply_style_transformation(self, user_id: int, original_prompt: str, style: str, image_url: str) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """Apply a style transformation to an existing image"""
        try:
            logger.info(f"Applying {style} style transformation for user {user_id}")
            
            # Create style-specific prompt
            style_prompts = {
                "pop_art": f"Transform this image into vibrant pop art style with bold colors, high contrast, and comic book aesthetics: {original_prompt}",
                "classical": f"Recreate this image in classical fine art painting style with realistic details and traditional techniques: {original_prompt}",
                "sci_fi": f"Transform this image into a futuristic sci-fi style with neon lights, cyberpunk elements, and high-tech aesthetics: {original_prompt}",
                "pixel": f"Convert this image into detailed pixel art style with retro gaming aesthetics and blocky, pixelated appearance: {original_prompt}",
                "anime": f"Transform this image into anime/manga art style with characteristic large eyes, expressive features, and Japanese animation aesthetics: {original_prompt}",
                "cartoon": f"Convert this image into playful cartoon style with simplified shapes, bright colors, and animated character aesthetics: {original_prompt}"
            }
            
            style_prompt = style_prompts.get(style, f"Apply {style} artistic style to: {original_prompt}")
            
            # Generate new image with style transformation
            image_data = await self.image_generator.generate_image(style_prompt)
            
            if not image_data:
                return None, None, True
            
            # Gemini returns image bytes directly
            image_bytes = image_data['image_bytes']
            
            metadata = {
                'original_prompt': original_prompt,
                'style_applied': style,
                'revised_prompt': style_prompt,
                'is_style_transformation': True
            }
            
            return image_bytes, metadata, True
            
        except Exception as e:
            logger.error(f"Error applying style transformation: {e}")
            return None, None, True
    
    async def edit_image_with_reference(self, user_id: int, channel_id: int, prompt: str, 
                                        reference_images: List[Dict], mask_file_id: REDACTED_SECRET = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Edit an image using reference images and optional mask
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: Edit instruction
            reference_images: List of image data dicts with file_id and/or base64
            mask_file_id: Optional mask file ID for inpainting
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        try:
            logger.info(f"Editing image with {len(reference_images)} reference(s) for user {user_id}")
            
            # Use the enhanced responses generator for image editing
            image_data = await self.responses_generator.edit_image_with_references(
                prompt, reference_images, mask_file_id
            )
            
            if not image_data:
                return None, None, True
            
            # Convert to bytes
            image_bytes = base64.b64decode(image_data['b64_json'])
            
            metadata = {
                'edit_instruction': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'reference_count': len(reference_images),
                'has_mask': mask_file_id is not None,
                'is_reference_edit': True
            }
            
            return image_bytes, metadata, True
            
        except Exception as e:
            logger.error(f"Error editing image with references: {e}")
            return None, None, True
    
    async def process_attachments(self, attachments) -> Tuple[List[Dict], REDACTED_SECRET]:
        """
        Process Discord attachments for image editing
        
        Args:
            attachments: List of Discord attachment objects
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        processed_images = []
        
        for attachment in attachments:
            file_id, base64_string, error = await self.file_manager.process_discord_attachment(attachment)
            
            if error:
                return [], error
            
            processed_images.append({
                'file_id': file_id,
                'base64': base64_string,
                'filename': attachment.filename,
                'size': attachment.size
            })
        
        return processed_images, None
    
    def get_service_stats(self) -> Dict:
        """Get overall service statistics"""
        return self.conversation_manager.get_stats()