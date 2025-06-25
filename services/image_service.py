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

logger = logging.getLogger(__name__)

class ImageService:
    """Main service for handling all image generation operations"""
    
    def __init__(self, openai_api_key: str):
        """
        Initialize image service with all required components
        
        Args:
            openai_api_key: OpenAI API key
        """
        self.image_generator = ImageGenerator(openai_api_key)
        self.responses_generator = ResponsesImageGenerator(openai_api_key)
        self.conversation_manager = ConversationManager()
        self.file_manager = FileManager(openai_api_key)
    
    async def create_or_edit_image(self, user_id: int, channel_id: int, prompt: str) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Create new image or edit existing one based on session state
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: User's image prompt or edit instruction
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        existing_session = self.conversation_manager.get_session(user_id, channel_id)
        
        if existing_session:
            return await self._edit_existing_image(user_id, channel_id, prompt, existing_session)
        else:
            return await self._create_new_image(user_id, channel_id, prompt)
    
    async def _create_new_image(self, user_id: int, channel_id: int, prompt: str) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """Create a new image and start editing session"""
        try:
            logger.info(f"Creating new image for user {user_id}")
            
            # Generate initial image using Responses API for multi-turn capability
            image_data = await self.responses_generator.generate_initial_image(prompt)
            
            if not image_data:
                return None, None, False
            
            # Create new editing session
            self.conversation_manager.create_session(
                user_id, 
                channel_id, 
                image_data['response_id'], 
                image_data['b64_json']
            )
            
            # Convert to bytes
            image_bytes = base64.b64decode(image_data['b64_json'])
            
            metadata = {
                'original_prompt': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'generation_number': 1,
                'is_new_session': True
            }
            
            return image_bytes, metadata, False
            
        except Exception as e:
            logger.error(f"Error creating new image: {e}")
            return None, None, False
    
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