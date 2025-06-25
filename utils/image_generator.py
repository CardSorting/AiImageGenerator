import asyncio
import logging
from typing import Optional, Dict
from openai import OpenAI

logger = logging.getLogger(__name__)

class ImageGenerator:
    """Handles AI image generation using OpenAI's DALL-E API"""
    
    def __init__(self, api_key: str):
        """
        Initialize the image generator
        
        Args:
            api_key: OpenAI API key
        """
        if not api_key:
            raise ValueError("OpenAI API key is required")
            
        self.client = OpenAI(api_key=api_key)
        
        # Image generation settings
        self.model = "gpt-image-1"  # Using GPT Image for best quality
        self.size = "1024x1024"
        self.quality = "standard"  # standard, hd, or auto
        
    async def generate_image(self, prompt: str) -> Optional[Dict]:
        """
        Generate an image using DALL-E
        
        Args:
            prompt: Text prompt describing the desired image
            
        Returns:
            Dictionary with image URL and metadata, or None if failed
        """
        try:
            # Validate prompt
            if not prompt or len(prompt.strip()) < 3:
                logger.error("Invalid prompt provided")
                return None
                
            if len(prompt) > 1000:
                logger.error("Prompt too long")
                return None
            
            # Clean and prepare prompt
            cleaned_prompt = self._clean_prompt(prompt)
            
            logger.info(f"Generating image with prompt: {cleaned_prompt[:100]}...")
            
            # Run the OpenAI API call in a thread to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, 
                self._generate_image_sync, 
                cleaned_prompt
            )
            
            if response and response.data:
                image_data = {
                    'url': response.data[0].url,  # DALL-E 3 returns URL by default
                    'revised_prompt': getattr(response.data[0], 'revised_prompt', cleaned_prompt),
                    'size': self.size,
                    'model': self.model
                }
                
                logger.info("Image generated successfully")
                return image_data
            else:
                logger.error("No image data returned from OpenAI")
                return None
                
        except Exception as e:
            logger.error(f"Error generating image: {e}")
            return None
    
    def _generate_image_sync(self, prompt: str):
        """
        Synchronous image generation call
        
        Args:
            prompt: Cleaned prompt for image generation
            
        Returns:
            OpenAI response object
        """
        try:
            # Using DALL-E 3 for high-quality image generation
            # This model offers superior instruction following and image quality
            response = self.client.images.generate(
                model=self.model,
                prompt=prompt,
                n=1,
                size=self.size,
                quality=self.quality,
                response_format="url"  # Get URL response (default for DALL-E 3)
            )
            return response
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def _clean_prompt(self, prompt: str) -> str:
        """
        Clean and validate the prompt
        
        Args:
            prompt: Raw user prompt
            
        Returns:
            Cleaned prompt
        """
        # Basic cleaning
        cleaned = prompt.strip()
        
        # Remove potentially problematic content
        # Note: OpenAI has its own content filters, but we can add basic filtering
        banned_words = [
            'nsfw', 'nude', 'naked', 'sex', 'porn', 'explicit',
            'gore', 'violence', 'blood', 'death', 'kill'
        ]
        
        cleaned_lower = cleaned.lower()
        for word in banned_words:
            if word in cleaned_lower:
                REDACTED_SECRETf"Potentially inappropriate content detected in prompt")
                # You might want to reject the prompt or modify it
                break
        
        # Ensure prompt isn't too long
        if len(cleaned) > 1000:
            cleaned = cleaned[:1000].rsplit(' ', 1)[0]  # Cut at word boundary
            
        return cleaned
    
    async def test_connection(self) -> bool:
        """
        Test the OpenAI API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Simple test generation
            response = await self.generate_image("a simple test image")
            return response is not None
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def update_settings(self, size: str = None, quality: str = None, model: str = None):
        """
        Update image generation settings
        
        Args:
            size: Image size (1024x1024, 1792x1024, or 1024x1792 for DALL-E 3)
            quality: Image quality (standard or hd)
            model: Model to use (dall-e-3 or dall-e-2)
        """
        if size and size in ["1024x1024", "1792x1024", "1024x1792"]:
            self.size = size
            logger.info(f"Updated image size to {size}")
            
        if quality and quality in ["standard", "hd"]:
            self.quality = quality
            logger.info(f"Updated image quality to {quality}")
            
        if model and model in ["gpt-image-1", "dall-e-3", "dall-e-2"]:
            self.model = model
            logger.info(f"Updated model to {model}")
