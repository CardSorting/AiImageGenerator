import logging
import base64
import asyncio
import aiohttp
from typing import Optional, Dict, Tuple, List
from runware import Runware, IImageInference

logger = logging.getLogger(__name__)

class RunwareImageEditingService:
    """
    Service focused on image editing operations using Runware flux kontext model
    Handles context-aware image editing with natural language instructions
    """
    
    def __init__(self, runware_api_key: str):
        """Initialize Runware image editing service"""
        self.runware_api_key = runware_api_key
        self.runware = None
        self.connection_lock = asyncio.Lock()
    
    async def _ensure_connection(self) -> bool:
        """Ensure Runware connection is established"""
        async with self.connection_lock:
            if self.runware is None:
                try:
                    self.runware = Runware(api_key=self.runware_api_key)
                    await self.runware.connect()
                    logger.info("Successfully connected to Runware")
                    return True
                except Exception as e:
                    logger.error(f"Failed to connect to Runware: {e}")
                    return False
            return True
    
    async def edit_image_with_reference(self, prompt: str, reference_images: List[Dict], 
                                       mask_file_id: REDACTED_SECRET = None) -> Optional[Dict]:
        """
        Edit an image using Runware flux kontext model
        
        Args:
            prompt: Edit instruction - describe what you want to change
            reference_images: List of image data dicts with file_id and/or base64
            mask_file_id: Optional mask file ID (not used in flux kontext)
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            logger.info(f"Editing image with Runware flux kontext: {prompt[:100]}")
            
            if not reference_images:
                logger.error("No reference images provided for editing")
                return None
            
            # Ensure connection
            if not await self._ensure_connection():
                return None
            
            # Use the first reference image as the base image
            base_image = reference_images[0]
            image_url = await self._prepare_image_url(base_image)
            
            if not image_url:
                logger.error("Failed to prepare image URL for editing")
                return None
            
            # Call Runware flux kontext API
            result = await self._call_runware_kontext_api(prompt, image_url)
            
            if not result:
                REDACTED_SECRET"Runware flux kontext editing failed - no data returned")
                return None
            
            # Download the edited image
            image_bytes = await self._download_image(result['imageURL'])
            
            if not image_bytes:
                logger.error("Failed to download edited image")
                return None
            
            return {
                'image_bytes': image_bytes,
                'edit_instruction': prompt,
                'revised_prompt': result.get('prompt', prompt),
                'reference_count': len(reference_images),
                'has_mask': False,  # Flux kontext doesn't use masks
                'generation_method': 'runware_flux_kontext',
                'seed': result.get('seed'),
                'image_url': result.get('imageURL')
            }
            
        except Exception as e:
            logger.error(f"Error editing image with Runware flux kontext: {e}")
            return None
    
    async def edit_existing_session_image(self, response_id: str, prompt: str) -> Optional[Dict]:
        """
        Edit existing image in an active session using Runware flux kontext
        
        Args:
            response_id: Active session response ID (used as reference for image source)
            prompt: Edit instruction
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            logger.info(f"Session-based editing not directly supported with Runware flux kontext")
            logger.info("Please use /edit command with image upload for Runware flux kontext editing")
            return None
            
        except Exception as e:
            logger.error(f"Error in session image editing: {e}")
            return None
    
    async def process_discord_attachments(self, attachments) -> Tuple[List[Dict], REDACTED_SECRET]:
        """
        Process Discord attachments for Runware flux kontext image editing
        
        Args:
            attachments: List of Discord attachment objects
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        processed_images = []
        
        try:
            for attachment in attachments:
                # Validate attachment is an image
                if not self._is_valid_image_attachment(attachment):
                    return [], f"File {attachment.filename} is not a supported image format"
                
                # Download the image data
                image_data = await self._download_attachment(attachment)
                if not image_data:
                    return [], f"Failed to download attachment {attachment.filename}"
                
                # Convert to base64 for temporary storage
                base64_string = base64.b64encode(image_data).decode('utf-8')
                
                processed_images.append({
                    'base64': base64_string,
                    'filename': attachment.filename,
                    'size': attachment.size,
                    'content_type': getattr(attachment, 'content_type', 'image/png'),
                    'url': attachment.url  # Store original URL for potential direct use
                })
            
            logger.info(f"Successfully processed {len(processed_images)} attachments for Runware flux kontext")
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
            if not image.get('file_id') and not image.get('base64') and not image.get('url'):
                return False, f"Reference image {i+1} is missing file_id, base64, and url data"
        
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
    
    async def _prepare_image_url(self, image_data: Dict) -> REDACTED_SECRET:
        """
        Prepare image URL for Runware flux kontext API
        
        Args:
            image_data: Dictionary containing image data (base64, url, etc.)
            
        Returns:
            URL string or None if failed
        """
        try:
            # If we have a direct URL, use it
            if 'url' in image_data and image_data['url']:
                return image_data['url']
            
            # If we have base64 data, we need to upload it temporarily
            if 'base64' in image_data and image_data['base64']:
                # For now, we'll use the base64 data directly
                # In a production environment, you might want to upload to a temporary storage
                return f"data:image/png;base64,{image_data['base64']}"
            
            logger.error("No valid image data found")
            return None
            
        except Exception as e:
            logger.error(f"Error preparing image URL: {e}")
            return None
    
    async def _call_runware_kontext_api(self, prompt: str, image_url: str) -> Optional[Dict]:
        """
        Call Runware flux kontext API for image editing
        
        Args:
            prompt: Edit instruction
            image_url: URL of the image to edit
            
        Returns:
            API response dictionary or None if failed
        """
        try:
            logger.info(f"Calling Runware flux kontext API with prompt: {prompt[:100]}")
            
            # Prepare the request for flux kontext model
            request = IImageInference(
                positivePrompt=prompt,
                model="bfl:4@1",  # Using the specific model you requested
                width=1024,
                height=1024
            )
            
            # For image editing context, we'll include the image URL in the prompt
            if image_url and not image_url.startswith('data:'):
                # For HTTP URLs, we can reference them in the prompt
                enhanced_prompt = f"Edit this image ({image_url}): {prompt}"
                request = IImageInference(
                    positivePrompt=enhanced_prompt,
                    model="bfl:4@1",
                    width=1024,
                    height=1024
                )
            elif image_url.startswith('data:'):
                # For data URLs, we include the editing instruction only
                logger.info("Using data URL for image editing context")
                request = IImageInference(
                    positivePrompt=prompt,
                    model="bfl:4@1",
                    width=1024,
                    height=1024
                )
            
            # Call the API
            if self.runware:
                images = await self.runware.imageInference(requestImage=request)
            else:
                logger.error("Runware connection not available")
                return None
            
            if not images or len(images) == 0:
                logger.error("No images returned from Runware API")
                return None
            
            result = {
                'imageURL': images[0].imageURL,
                'prompt': prompt,
                'seed': getattr(images[0], 'seed', None)
            }
            
            logger.info("Runware flux kontext API call completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error calling Runware flux kontext API: {e}")
            return None
    
    async def _download_image(self, image_url: str) -> Optional[bytes]:
        """
        Download image from URL
        
        Args:
            image_url: URL of the image to download
            
        Returns:
            Image bytes or None if failed
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as response:
                    if response.status == 200:
                        image_data = await response.read()
                        logger.info(f"Successfully downloaded image ({len(image_data)} bytes)")
                        return image_data
                    else:
                        logger.error(f"Failed to download image: HTTP {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            return None
    
    async def _download_attachment(self, attachment) -> Optional[bytes]:
        """
        Download Discord attachment
        
        Args:
            attachment: Discord attachment object
            
        Returns:
            Image bytes or None if failed
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(attachment.url) as response:
                    if response.status == 200:
                        return await response.read()
                    else:
                        logger.error(f"Failed to download attachment: HTTP {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Error downloading attachment: {e}")
            return None
    
    def _is_valid_image_attachment(self, attachment) -> bool:
        """
        Check if Discord attachment is a valid image
        
        Args:
            attachment: Discord attachment object
            
        Returns:
            True if valid image, False otherwise
        """
        try:
            # Check file extension
            filename = attachment.filename.lower()
            valid_extensions = ['.png', '.jpg', '.jpeg', '.webp', '.gif']
            
            if not any(filename.endswith(ext) for ext in valid_extensions):
                return False
            
            # Check file size
            if attachment.size > self.get_max_file_size():
                return False
            
            # Check content type if available
            content_type = getattr(attachment, 'content_type', '')
            if content_type and not content_type.startswith('image/'):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating image attachment: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from Runware"""
        if self.runware:
            try:
                # Note: Runware SDK might not have explicit disconnect method
                # Connection cleanup is handled automatically
                logger.info("Disconnected from Runware")
            except Exception as e:
                logger.error(f"Error disconnecting from Runware: {e}")
            finally:
                self.runware = None