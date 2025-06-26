import asyncio
import logging
import tempfile
import os
from typing import Optional, Dict
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import base64

logger = logging.getLogger(__name__)

class ImageGenerator:
    """Handles AI image generation using Google's Gemini Imagen API"""
    
    def __init__(self, api_key: str):
        """
        Initialize the image generator
        
        Args:
            api_key: Gemini API key
        """
        if not api_key:
            raise ValueError("Gemini API key is required")
            
        self.client = genai.Client(api_key=api_key)
        
        # Image generation settings
        self.model = "gemini-2.0-flash-preview-image-generation"  # Using Gemini for image generation
        self.aspect_ratio = "16:9"  # 1:1, 3:4, 4:3, 9:16, 16:9
        self.number_of_images = 1
        self.person_generation = "allow_adult"  # dont_allow, allow_adult, allow_all
        
    async def generate_image(self, prompt: str, aspect_ratio: str = None) -> Optional[Dict]:
        """
        Generate an image using Gemini
        
        Args:
            prompt: Text prompt describing the desired image
            aspect_ratio: Optional aspect ratio (e.g., "9:16", "16:9", "1:1")
            
        Returns:
            Dictionary with image data (bytes) and metadata, or None if failed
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
            
            # Use provided aspect ratio or default
            current_aspect_ratio = aspect_ratio or self.aspect_ratio
            
            # Run the Gemini API call in a thread to avoid blocking
            loop = asyncio.get_event_loop()
            image_bytes = await loop.run_in_executor(
                None, 
                self._generate_image_sync, 
                cleaned_prompt,
                current_aspect_ratio
            )
            
            if image_bytes:
                image_data = {
                    'image_bytes': image_bytes,  # Direct image bytes
                    'revised_prompt': cleaned_prompt,  # Gemini doesn't revise prompts like DALL-E
                    'aspect_ratio': current_aspect_ratio,
                    'model': self.model
                }
                
                logger.info("Image generated successfully")
                return image_data
            else:
                logger.error("No image data returned from Gemini")
                return None
                
        except Exception as e:
            logger.error(f"Error generating image: {e}")
            return None
    
    def _generate_image_sync(self, prompt: str, aspect_ratio: str = None) -> Optional[bytes]:
        """
        Synchronous image generation call
        
        Args:
            prompt: Cleaned prompt for image generation
            aspect_ratio: Desired aspect ratio (defaults to instance setting)
            
        Returns:
            Image bytes or None if failed
        """
        try:
            # Use provided aspect ratio or fall back to instance default
            current_aspect_ratio = aspect_ratio or self.aspect_ratio
            
            # Try Imagen first for proper aspect ratio support
            try:
                logger.info(f"Attempting Imagen generation with aspect ratio {current_aspect_ratio}")
                return self._generate_with_imagen(prompt, current_aspect_ratio)
            except Exception as imagen_error:
                REDACTED_SECRETf"Imagen generation failed: {imagen_error}")
                logger.info("Falling back to Gemini multimodal generation")
            
            # Fallback to Gemini multimodal with aspect ratio in prompt
            aspect_instructions = {
                "16:9": "widescreen landscape format, 16:9 aspect ratio",
                "9:16": "tall portrait format, 9:16 aspect ratio", 
                "1:1": "square format, 1:1 aspect ratio",
                "4:3": "standard landscape format, 4:3 aspect ratio",
                "3:4": "portrait format, 3:4 aspect ratio"
            }
            
            aspect_instruction = aspect_instructions.get(current_aspect_ratio, f"{current_aspect_ratio} aspect ratio")
            enhanced_prompt = f"{prompt}, {aspect_instruction}"
            
            logger.info(f"Using Gemini fallback with aspect ratio {current_aspect_ratio}")
            
            # Using Gemini multimodal with aspect ratio in prompt
            response = self.client.models.generate_content(
                model=self.model,
                contents=enhanced_prompt,
                config=types.GenerateContentConfig(
                    response_modalities=['TEXT', 'IMAGE']  # Request both text and image as required
                )
            )
            
            if not response.candidates:
                logger.error("No candidates returned from Gemini")
                return None
            
            # Extract image data from response
            content = response.candidates[0].content
            if not content or not content.parts:
                logger.error("No content parts in Gemini response")
                return None
            
            # Look for image data in the response parts
            for part in content.parts:
                if part.inline_data and part.inline_data.data:
                    logger.info(f"Successfully generated image with aspect ratio {current_aspect_ratio}")
                    return part.inline_data.data
                elif part.text:
                    logger.info(f"Gemini text response: {part.text}")
            
            logger.error("No image data found in Gemini response")
            return None
            
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise
    
    def _generate_with_imagen(self, prompt: str, aspect_ratio: str) -> Optional[bytes]:
        """
        Generate image using dedicated Imagen model with proper aspect ratio support
        
        Args:
            prompt: Image generation prompt
            aspect_ratio: Desired aspect ratio
            
        Returns:
            Image bytes or None if failed
        """
        # Use Imagen 4 Ultra for specialized high-quality image generation with aspect ratio
        response = self.client.models.generate_images(
            model='imagen-4.0-ultra-generate-preview-06-06',
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=self.number_of_images,
                aspect_ratio=aspect_ratio,
                person_generation=types.PersonGeneration.ALLOW_ADULT
            )
        )
        
        if response.generated_images:
            # Return the first generated image as bytes
            image_data = response.generated_images[0]
            logger.info(f"Imagen response type: {type(image_data)}")
            logger.info(f"Imagen response attributes: {dir(image_data)}")
            
            # Check for different possible attributes
            if hasattr(image_data, 'image') and image_data.image is not None:
                image = image_data.image
                logger.info(f"Image type: {type(image)}")
                
                # Check for image_bytes attribute first (Google Genai Image objects)
                if hasattr(image, 'image_bytes') and image.image_bytes:
                    logger.info("Found image data in image_bytes attribute")
                    return image.image_bytes
                elif isinstance(image, bytes):
                    # Already in bytes format
                    return image
                elif hasattr(image, 'read'):
                    # File-like object
                    return image.read()
                else:
                    # Try to extract bytes from Google Genai Image object
                    try:
                        # Check for common image data attributes
                        for attr in ['_data', 'data', '_bytes', 'bytes', '_content', 'content']:
                            if hasattr(image, attr):
                                value = getattr(image, attr)
                                if value:
                                    logger.info(f"Found image data in attribute: {attr}")
                                    if isinstance(value, bytes):
                                        return value
                                    elif isinstance(value, str):
                                        try:
                                            return base64.b64decode(value)
                                        except:
                                            continue
                        
                        # Try to find methods that return bytes
                        for method in ['to_bytes', 'get_bytes', 'as_bytes']:
                            if hasattr(image, method):
                                try:
                                    result = getattr(image, method)()
                                    if isinstance(result, bytes):
                                        logger.info(f"Successfully extracted bytes using {method}()")
                                        return result
                                except Exception as method_error:
                                    REDACTED_SECRETf"Method {method}() failed: {method_error}")
                        
                        logger.error(f"Could not extract image bytes. Available attributes: {[attr for attr in dir(image) if not attr.startswith('_')]}")
                        return None
                        
                    except Exception as extract_error:
                        logger.error(f"Error extracting image data: {extract_error}")
                        return None
            elif hasattr(image_data, 'bytes') and image_data.bytes:
                # Direct bytes data
                return image_data.bytes
            elif hasattr(image_data, 'data') and image_data.data:
                # Base64 or raw data
                data = image_data.data
                if isinstance(data, str):
                    # Base64 encoded
                    return base64.b64decode(data)
                else:
                    return data
            else:
                logger.error(f"Unknown image data format in Imagen response. Available attributes: {dir(image_data)}")
                return None
        
        return None
    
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
        # Note: Gemini has its own content filters, but we can add basic filtering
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
            
        # Add explicit image generation instruction for better results
        if not any(word in cleaned_lower for word in ['image', 'picture', 'photo', 'generate', 'create', 'draw']):
            cleaned = f"Generate an image of {cleaned}"
            
        return cleaned
    
    async def test_connection(self) -> bool:
        """
        Test the Gemini API connection
        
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
    
    def update_settings(self, aspect_ratio: str = None, number_of_images: int = None, person_generation: str = None):
        """
        Update image generation settings
        
        Args:
            aspect_ratio: Image aspect ratio (1:1, 3:4, 4:3, 9:16, 16:9)
            number_of_images: Number of images to generate (1-4)
            person_generation: Person generation setting (dont_allow, allow_adult, allow_all)
        """
        if aspect_ratio and aspect_ratio in ["1:1", "3:4", "4:3", "9:16", "16:9"]:
            self.aspect_ratio = aspect_ratio
            logger.info(f"Updated aspect ratio to {aspect_ratio}")
            
        if number_of_images and 1 <= number_of_images <= 4:
            self.number_of_images = number_of_images
            logger.info(f"Updated number of images to {number_of_images}")
            
        if person_generation and person_generation in ["dont_allow", "allow_adult", "allow_all"]:
            self.person_generation = person_generation
            logger.info(f"Updated person generation to {person_generation}")
    
    def generate_image_with_imagen(self, prompt: str) -> Optional[bytes]:
        """
        Generate image using Imagen models (for specialized high-quality generation)
        
        Args:
            prompt: Text prompt describing the desired image
            
        Returns:
            Image bytes or None if failed
        """
        try:
            # Use Imagen 4 Ultra for specialized high-quality image generation
            response = self.client.models.generate_images(
                model='imagen-4.0-ultra-generate-preview-06-06',
                prompt=prompt,
                config=types.GenerateImagesConfig(
                    number_of_images=self.number_of_images,
                    aspect_ratio=self.aspect_ratio,
                    person_generation=types.PersonGeneration.ALLOW_ADULT
                )
            )
            
            if response.generated_images:
                # Return the first generated image as bytes
                image_data = response.generated_images[0]
                logger.info(f"Imagen response type: {type(image_data)}")
                logger.info(f"Imagen response attributes: {dir(image_data)}")
                
                # Check for different possible attributes
                if hasattr(image_data, 'image') and image_data.image is not None:
                    image = image_data.image
                    logger.info(f"Image type: {type(image)}")
                    logger.info(f"Image attributes: {dir(image)}")
                    
                    # Check for image_bytes attribute first (Google Genai Image objects)
                    if hasattr(image, 'image_bytes') and image.image_bytes:
                        logger.info("Found image data in image_bytes attribute")
                        return image.image_bytes
                    elif isinstance(image, bytes):
                        # Already in bytes format
                        return image
                    elif hasattr(image, 'read'):
                        # File-like object
                        return image.read()
                    else:
                        # Try to convert to bytes using proper Google Genai Image methods
                        try:
                            # Check for common image data attributes
                            for attr in ['_data', 'data', '_bytes', 'bytes', '_content', 'content']:
                                if hasattr(image, attr):
                                    value = getattr(image, attr)
                                    if value:
                                        logger.info(f"Found image data in attribute: {attr}")
                                        if isinstance(value, bytes):
                                            return value
                                        elif isinstance(value, str):
                                            try:
                                                return base64.b64decode(value)
                                            except:
                                                continue
                            
                            # Try to find methods that return bytes
                            for method in ['to_bytes', 'get_bytes', 'as_bytes']:
                                if hasattr(image, method):
                                    try:
                                        result = getattr(image, method)()
                                        if isinstance(result, bytes):
                                            logger.info(f"Successfully extracted bytes using {method}()")
                                            return result
                                    except Exception as method_error:
                                        REDACTED_SECRETf"Method {method}() failed: {method_error}")
                            
                            logger.error(f"Could not extract image bytes. Available attributes: {[attr for attr in dir(image) if not attr.startswith('_')]}")
                            return None
                            
                        except Exception as save_error:
                            logger.error(f"Error processing image: {save_error}")
                            return None
                elif hasattr(image_data, 'bytes') and image_data.bytes:
                    # Direct bytes data
                    return image_data.bytes
                elif hasattr(image_data, 'data') and image_data.data:
                    # Base64 or raw data
                    data = image_data.data
                    if isinstance(data, str):
                        # Base64 encoded
                        return base64.b64decode(data)
                    else:
                        return data
                else:
                    logger.error(f"Unknown image data format in Imagen response. Available attributes: {dir(image_data)}")
                    return None
            
            return None
            
        except Exception as e:
            logger.error(f"Imagen API error: {e}")
            return None
