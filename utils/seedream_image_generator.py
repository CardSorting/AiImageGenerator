import asyncio
import logging
import replicate
from typing import Optional, Dict
import io
import requests
import os

logger = logging.getLogger(__name__)

class SeedreamImageGenerator:
    """Handles AI image generation using Replicate's Seedream 3 model"""
    
    def __init__(self, api_key: str):
        """
        Initialize the Seedream image generator
        
        Args:
            api_key: Replicate API key
        """
        if not api_key:
            raise ValueError("Replicate API key is required")
            
        # Set up Replicate with explicit token
        # Handle case where API key might contain export command
        if api_key.startswith('export'):
            # Extract actual token from "export REPLICATE_API_TOKEN=r8_..."
            self.api_key = api_key.split('=')[-1].strip()
        else:
            self.api_key = api_key
            
        os.environ['REPLICATE_API_TOKEN'] = self.api_key
        self.client = replicate
        self.model = "bytedance/seedream-3"
        
        # Aspect ratio to size mapping for Seedream
        self.aspect_ratio_sizes = {
            "1:1": "1024x1024",
            "16:9": "1536x864",
            "9:16": "864x1536",
            "4:3": "1152x896",
            "3:4": "896x1152"
        }
        
        logger.info("Seedream image generator initialized with model: %s", self.model)
    
    async def generate_image(self, prompt: str, aspect_ratio: str = "16:9") -> Optional[Dict]:
        """
        Generate an image using Seedream 3
        
        Args:
            prompt: Text prompt describing the desired image
            aspect_ratio: Aspect ratio (e.g., "9:16", "16:9", "1:1")
            
        Returns:
            Dictionary with image data (bytes) and metadata, or None if failed
        """
        try:
            # Get appropriate size for aspect ratio
            size = self.aspect_ratio_sizes.get(aspect_ratio, "1024x1024")
            width, height = map(int, size.split('x'))
            
            logger.info(f"Generating image with Seedream 3, size: {size}, aspect ratio: {aspect_ratio}")
            
            # Prepare input for Seedream
            input_data = {
                "prompt": prompt,
                "width": width,
                "height": height,
                "num_inference_steps": 28,  # Good balance of quality and speed
                "guidance_scale": 7.5,      # Standard guidance scale
                "output_format": "jpg",     # JPEG for smaller file sizes
                "output_quality": 95        # High quality
            }
            
            # Run the model asynchronously 
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: self.client.run(self.model, input=input_data)
            )
            
            if output:
                # Handle different output formats from Replicate
                image_url = None
                if isinstance(output, list) and len(output) > 0:
                    # Output is a list of URLs
                    image_url = output[0]
                elif isinstance(output, str):
                    # Output is a single URL
                    image_url = output
                elif hasattr(output, '__iter__'):
                    # Output is an iterator
                    try:
                        image_url = next(iter(output))
                    except (StopIteration, TypeError):
                        pass
                
                if image_url:
                    # Download the image
                    image_bytes = await self._download_image(image_url)
                    
                    if image_bytes:
                        result = {
                            'image_bytes': image_bytes,
                            'revised_prompt': prompt,  # Seedream doesn't revise prompts
                            'aspect_ratio': aspect_ratio,
                            'model': self.model,
                            'size': size,
                            'quality': 'high'
                        }
                        
                        logger.info(f"Image generated successfully with Seedream 3, size: {len(image_bytes)} bytes")
                        return result
                    else:
                        logger.error("Failed to download image from Seedream")
                        return None
                else:
                    logger.error("No valid image URL found in Seedream output")
                    return None
            else:
                logger.error("No output returned from Seedream")
                return None
                
        except Exception as e:
            logger.error(f"Error generating image with Seedream: {e}")
            return None
    
    async def _download_image(self, image_url: str) -> Optional[bytes]:
        """
        Download image from URL
        
        Args:
            image_url: URL of the generated image
            
        Returns:
            Image bytes or None if failed
        """
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.get(image_url, timeout=30)
            )
            
            if response.status_code == 200:
                return response.content
            else:
                logger.error(f"Failed to download image, status code: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            return None
    
    async def test_connection(self) -> bool:
        """
        Test the Replicate API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Test with a simple prompt
            test_prompt = "a simple red circle"
            
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: self.client.run(
                    self.model,
                    input={
                        "prompt": test_prompt,
                        "width": 512,
                        "height": 512,
                        "num_inference_steps": 20,
                        "guidance_scale": 7.5,
                        "output_format": "jpg",
                        "output_quality": 80
                    }
                )
            )
            
            if output:
                logger.info("Seedream API connection test successful")
                return True
            else:
                logger.error("Seedream API connection test failed - no output")
                return False
                
        except Exception as e:
            logger.error(f"Seedream API connection test failed: {e}")
            return False
    
    def update_settings(self, quality: str = None, output_format: str = None):
        """
        Update image generation settings
        
        Args:
            quality: Image quality (high, medium, low)
            output_format: Output format (jpg, png, webp)
        """
        # Settings are passed per request in Seedream, so we just log the update
        if quality:
            logger.info(f"Quality setting updated to: {quality}")
        if output_format:
            logger.info(f"Output format setting updated to: {output_format}")
    
    def get_supported_aspect_ratios(self) -> list:
        """
        Get list of supported aspect ratios
        
        Returns:
            List of supported aspect ratio strings
        """
        return list(self.aspect_ratio_sizes.keys())
    
    def get_available_sizes(self) -> list:
        """
        Get list of available pixel sizes
        
        Returns:
            List of available size strings
        """
        return list(self.aspect_ratio_sizes.values())