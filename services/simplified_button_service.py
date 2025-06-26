"""
Simplified Button Service
Handles button operations with proper separation of concerns to prevent collisions
"""

import asyncio
import logging
from typing import Optional, Dict, Any
import uuid
from main import app

logger = logging.getLogger(__name__)

class SimplifiedButtonService:
    """Simplified service for button operations with collision prevention"""
    
    def __init__(self, image_service=None):
        self.image_service = image_service
        self.active_operations = {}
        
    async def handle_button_click(self, user_id: int, username: str, channel_id: int,
                                product_type: str, product_name: str, 
                                original_prompt: str, image_bytes: bytes) -> Dict[str, Any]:
        """
        Handle button click with simple separation of concerns
        """
        operation_id = f"{user_id}_{channel_id}_{product_type}"
        
        # Check if operation already running for this user/product
        if operation_id in self.active_operations:
            return {
                'success': False,
                'error': 'operation_in_progress',
                'message': 'Already generating this product mockup'
            }
            
        try:
            # Mark operation as active
            self.active_operations[operation_id] = True
            
            logger.info(f"Starting button operation for user {user_id}, product {product_type}")
            
            # Generate mockup using the image service
            if not self.image_service:
                raise Exception("Image service not available")
                
            mockup_result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=image_bytes,
                original_prompt=original_prompt,
                user_name=username,
                user_id=user_id,
                product_category=product_type
            )
            
            if mockup_result and mockup_result.get('success'):
                logger.info(f"Button operation completed for user {user_id}, product {product_type}")
                return {
                    'success': True,
                    'image_bytes': mockup_result.get('image_bytes'),
                    'metadata': mockup_result.get('metadata', {}),
                    'prompt': original_prompt,
                    'product_name': product_name
                }
            else:
                logger.error(f"Mockup generation failed for user {user_id}, product {product_type}")
                return {
                    'success': False,
                    'error': 'generation_failed',
                    'message': 'Mockup generation failed'
                }
                
        except Exception as e:
            logger.error(f"Error in button operation for user {user_id}: {e}")
            return {
                'success': False,
                'error': 'unexpected_error',
                'message': str(e)
            }
        finally:
            # Remove operation from active list
            if operation_id in self.active_operations:
                del self.active_operations[operation_id]
                
    def get_active_operations(self) -> Dict[str, bool]:
        """Get currently active operations"""
        return self.active_operations.copy()
        
    def is_operation_active(self, user_id: int, channel_id: int, product_type: str) -> bool:
        """Check if operation is active for user/product"""
        operation_id = f"{user_id}_{channel_id}_{product_type}"
        return operation_id in self.active_operations