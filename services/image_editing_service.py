import logging
import base64
from typing import Optional, Dict, Tuple, List
from utils.responses_client import ResponsesImageGenerator
from utils.file_manager import FileManager

logger = logging.getLogger(__name__)

class ImageEditingService:
    """
    Service focused on image editing operations
    Handles reference-based editing, inpainting, and multi-turn editing
    """
    
    def __init__(self, openai_api_key: str):
        """Initialize image editing service"""
        self.responses_generator = ResponsesImageGenerator(openai_api_key)
        self.file_manager = FileManager(openai_api_key)
    
    async def edit_image_with_reference(self, prompt: str, reference_images: List[Dict], 
                                       mask_file_id: REDACTED_SECRET = None) -> Optional[Dict]:
        """
        Edit an image using reference images and optional mask
        
        Args:
            prompt: Edit instruction
            reference_images: List of image data dicts with file_id and/or base64
            mask_file_id: Optional mask file ID for inpainting
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            logger.info(f"Editing image with {len(reference_images)} reference(s)")
            
            # Use the enhanced responses generator for image editing
            image_data = await self.responses_generator.edit_image_with_references(
                prompt, reference_images, mask_file_id
            )
            
            if not image_data:
                REDACTED_SECRET"Image editing failed - no data returned")
                return None
            
            return {
                'image_bytes': base64.b64decode(image_data['b64_json']),
                'edit_instruction': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'reference_count': len(reference_images),
                'has_mask': mask_file_id is not None,
                'response_id': image_data.get('response_id'),
                'generation_method': 'openai_responses'
            }
            
        except Exception as e:
            logger.error(f"Error editing image with references: {e}")
            return None
    
    async def edit_existing_session_image(self, response_id: str, prompt: str) -> Optional[Dict]:
        """
        Edit existing image in an active session
        
        Args:
            response_id: Active session response ID
            prompt: Edit instruction
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            logger.info(f"Editing existing session image with response_id: {response_id}")
            
            # Edit image using Responses API
            image_data = await self.responses_generator.edit_image(response_id, prompt)
            
            if not image_data:
                REDACTED_SECRET"Session image editing failed - no data returned")
                return None
            
            return {
                'image_bytes': base64.b64decode(image_data['b64_json']),
                'edit_instruction': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'response_id': image_data['response_id'],
                'generation_method': 'openai_responses_session'
            }
            
        except Exception as e:
            logger.error(f"Error editing session image: {e}")
            return None
    
    async def process_discord_attachments(self, attachments) -> Tuple[List[Dict], REDACTED_SECRET]:
        """
        Process Discord attachments for image editing
        
        Args:
            attachments: List of Discord attachment objects
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        processed_images = []
        
        try:
            for attachment in attachments:
                file_id, base64_string, error = await self.file_manager.process_discord_attachment(attachment)
                
                if error:
                    logger.error(f"Failed to process attachment {attachment.filename}: {error}")
                    return [], error
                
                processed_images.append({
                    'file_id': file_id,
                    'base64': base64_string,
                    'filename': attachment.filename,
                    'size': attachment.size,
                    'content_type': getattr(attachment, 'content_type', 'image/png')
                })
            
            logger.info(f"Successfully processed {len(processed_images)} attachments")
            return processed_images, None
            
        except Exception as e:
            logger.error(f"Error processing attachments: {e}")
            return [], f"Failed to process attachments: {str(e)}"
    
    def validate_edit_request(self, prompt: str, reference_images: List[Dict]) -> Tuple[bool, REDACTED_SECRET]:
        """
        Validate an image edit request
        
        Args:
            prompt: Edit instruction
            reference_images: List of reference images
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not prompt or not prompt.strip():
            return False, "Edit instruction cannot be empty"
        
        if not reference_images:
            return False, "At least one reference image is required for editing"
        
        if len(reference_images) > 10:  # Arbitrary limit
            return False, "Too many reference images (maximum 10 allowed)"
        
        # Validate each reference image
        for i, image in enumerate(reference_images):
            if not image.get('file_id') and not image.get('base64'):
                return False, f"Reference image {i+1} is missing both file_id and base64 data"
        
        return True, None
    
    def get_supported_image_formats(self) -> List[str]:
        """
        Get list of supported image formats for editing
        
        Returns:
            List of supported file extensions
        """
        return ['.png', '.jpg', '.jpeg', '.webp', '.gif']
    
    def get_max_file_size(self) -> int:
        """
        Get maximum file size for image editing
        
        Returns:
            Maximum file size in bytes
        """
        return 20 * 1024 * 1024  # 20MB limit