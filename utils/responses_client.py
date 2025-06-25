import asyncio
import logging
from typing import Optional, Dict, List, Any
from openai import OpenAI
import base64

logger = logging.getLogger(__name__)

class ResponsesImageGenerator:
    """Handles multi-turn image generation using OpenAI's Responses API"""
    
    def __init__(self, api_key: str):
        """
        Initialize the Responses API client
        
        Args:
            api_key: OpenAI API key
        """
        if not api_key:
            raise ValueError("OpenAI API key is required")
            
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4.1-mini"  # Model that supports image generation tool
        
    async def generate_initial_image(self, prompt: str) -> Optional[Dict]:
        """
        Generate initial image using Responses API
        
        Args:
            prompt: Text prompt for image generation
            
        Returns:
            Dictionary with response data or None if failed
        """
        try:
            cleaned_prompt = self._clean_prompt(prompt)
            logger.info(f"Generating initial image with prompt: {cleaned_prompt[:100]}...")
            
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                self._create_initial_response,
                cleaned_prompt
            )
            
            if response and response.output:
                # Extract image generation calls
                image_calls = [
                    output for output in response.output
                    if output.type == "image_generation_call"
                ]
                
                if image_calls:
                    image_call = image_calls[0]
                    return {
                        'response_id': response.id,
                        'image_call_id': image_call.id,
                        'b64_json': image_call.result,
                        'revised_prompt': getattr(image_call, 'revised_prompt', cleaned_prompt),
                        'status': image_call.status
                    }
            
            logger.error("No image data returned from Responses API")
            return None
            
        except Exception as e:
            logger.error(f"Error generating initial image: {e}")
            return None
    
    async def edit_image(self, previous_response_id: str, edit_prompt: str) -> Optional[Dict]:
        """
        Edit existing image using previous response ID
        
        Args:
            previous_response_id: ID of previous response
            edit_prompt: Prompt for editing the image
            
        Returns:
            Dictionary with response data or None if failed
        """
        try:
            cleaned_prompt = self._clean_prompt(edit_prompt)
            logger.info(f"Editing image with prompt: {cleaned_prompt[:100]}...")
            
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                self._create_followup_response,
                previous_response_id,
                cleaned_prompt
            )
            
            if response and response.output:
                # Extract image generation calls
                image_calls = [
                    output for output in response.output
                    if output.type == "image_generation_call"
                ]
                
                if image_calls:
                    image_call = image_calls[0]
                    return {
                        'response_id': response.id,
                        'image_call_id': image_call.id,
                        'b64_json': image_call.result,
                        'revised_prompt': getattr(image_call, 'revised_prompt', cleaned_prompt),
                        'status': image_call.status
                    }
            
            logger.error("No image data returned from edit request")
            return None
            
        except Exception as e:
            logger.error(f"Error editing image: {e}")
            return None
    
    def _create_initial_response(self, prompt: str):
        """
        Create initial response synchronously
        
        Args:
            prompt: Cleaned prompt for image generation
            
        Returns:
            OpenAI response object
        """
        try:
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
                tools=[{"type": "image_generation"}]
            )
            return response
            
        except Exception as e:
            logger.error(f"OpenAI Responses API error: {e}")
            raise
    
    def _create_followup_response(self, previous_response_id: str, prompt: str):
        """
        Create followup response synchronously
        
        Args:
            previous_response_id: Previous response ID for continuation
            prompt: Edit prompt
            
        Returns:
            OpenAI response object
        """
        try:
            response = self.client.responses.create(
                model=self.model,
                previous_response_id=previous_response_id,
                input=prompt,
                tools=[{"type": "image_generation"}]
            )
            return response
            
        except Exception as e:
            logger.error(f"OpenAI Responses API followup error: {e}")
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
        banned_words = [
            'nsfw', 'nude', 'naked', 'sex', 'porn', 'explicit',
            'gore', 'violence', 'blood', 'death', 'kill'
        ]
        
        cleaned_lower = cleaned.lower()
        for word in banned_words:
            if word in cleaned_lower:
                REDACTED_SECRETf"Potentially inappropriate content detected in prompt")
                break
        
        # Ensure prompt isn't too long
        if len(cleaned) > 1000:
            cleaned = cleaned[:1000].rsplit(' ', 1)[0]  # Cut at word boundary
            
        return cleaned
    
    async def test_connection(self) -> bool:
        """
        Test the OpenAI Responses API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = await self.generate_initial_image("a simple test image")
            return response is not None
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False