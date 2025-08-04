"""
Button Operation Service
Handles all button-related operations with proper separation of concerns to prevent collisions
"""

import asyncio
import logging
from typing import Optional, Dict, Any, Tuple
from concurrent.futures import ThreadPoolExecutor
from services.persistent_session_service import PersistentSessionService
from services.database_context_manager import with_db_context, db_context
from utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)

class ButtonOperationService:
    """Service to handle button operations with proper separation of concerns"""
    
    def __init__(self, image_service=None, persistent_session: Optional[PersistentSessionService] = None, 
                 rate_limiter: Optional[RateLimiter] = None):
        self.image_service = image_service
        self.persistent_session = persistent_session or PersistentSessionService()
        self.rate_limiter = rate_limiter or RateLimiter()
        self.executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="button_ops")
        
    async def handle_mockup_generation(self, user_id: int, username: str, channel_id: int, 
                                     product_type: str, product_name: str, 
                                     original_prompt: str, image_bytes: bytes) -> Dict[str, Any]:
        """
        Handle mockup generation with complete separation of concerns
        Returns result dictionary with success status and data
        """
        try:
            logger.info(f"Starting mockup generation for user {user_id}, product {product_type}")
            
            # Step 1: Database operations in thread pool with Flask context
            session_data = await self._get_session_data_safely(user_id, channel_id)
            
            # Step 2: Rate limiting check
            rate_check = await self._check_rate_limit_safely(user_id)
            if not rate_check['allowed']:
                return {
                    'success': False,
                    'error': 'rate_limited',
                    'message': 'Rate limit exceeded'
                }
            
            # Step 3: Log interaction start
            await self._log_interaction_safely(user_id, channel_id, 'button_click', 
                                             f"Product mockup: {product_type}", 'processing')
            
            # Step 4: Determine image data to use
            if session_data:
                image_id, current_image_bytes, current_prompt = session_data
            else:
                image_id = None
                current_image_bytes = image_bytes
                current_prompt = original_prompt
            
            if not current_image_bytes:
                return {
                    'success': False,
                    'error': 'no_image_data',
                    'message': 'Unable to retrieve image data'
                }
            
            # Step 5: Generate mockup (isolated operation)
            mockup_result = await self._generate_mockup_safely(
                current_image_bytes, current_prompt, username, user_id, product_type
            )
            
            if not mockup_result or not mockup_result.get('success'):
                await self._log_interaction_safely(user_id, channel_id, 'button_click',
                                                 f"Failed mockup: {product_type}", 'error',
                                                 error_message="Mockup generation failed")
                return {
                    'success': False,
                    'error': 'generation_failed',
                    'message': 'Mockup generation failed'
                }
            
            # Step 6: Store mockup if we have image ID
            mockup_id = None
            if image_id and mockup_result.get('image_bytes'):
                mockup_prompt = f"Product mockup: {product_type} using prompt: {current_prompt}"
                mockup_id = await self._store_mockup_safely(
                    image_id, user_id, product_type, mockup_prompt, 
                    mockup_result.get('image_bytes')
                )
            
            # Step 7: Increment rate limit
            await self._increment_rate_limit_safely(user_id)
            
            # Step 8: Log successful completion
            await self._log_interaction_safely(user_id, channel_id, 'button_click',
                                             f"Successful mockup: {product_type}", 'success')
            
            return {
                'success': True,
                'image_bytes': mockup_result.get('image_bytes'),
                'metadata': mockup_result.get('metadata', {}),
                'mockup_id': mockup_id,
                'prompt': current_prompt,
                'product_name': product_name
            }
            
        except Exception as e:
            logger.error(f"Error in mockup generation for user {user_id}: {e}")
            await self._log_interaction_safely(user_id, channel_id, 'button_click',
                                             f"Error mockup: {product_type}", 'error',
                                             error_message=str(e))
            return {
                'success': False,
                'error': 'unexpected_error',
                'message': str(e)
            }
    
    async def _get_session_data_safely(self, user_id: int, channel_id: int) -> Optional[Tuple[int, bytes, str]]:
        """Get session data with proper Flask context handling"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._get_session_data_sync,
                user_id, channel_id
            )
        except Exception as e:
            logger.error(f"Error getting session data: {e}")
            return None
    
    @with_db_context
    def _get_session_data_sync(self, user_id: int, channel_id: int) -> Optional[Tuple[int, bytes, str]]:
        """Synchronous session data retrieval with database context"""
        try:
            # Use the available method from persistent session service
            from services.database_service import DatabaseService
            db_service = DatabaseService()
            # Get the most recent image for the user
            user = db_service.get_or_create_user(str(user_id), "unknown")
            images = db_service.get_user_images(str(user_id), limit=1)
            if images:
                latest_image = images[0]  # Get most recent
                return (latest_image.id, latest_image.image_data, latest_image.prompt)
            return None
        except Exception as e:
            logger.error(f"Sync session data error: {e}")
            return None
    
    async def _check_rate_limit_safely(self, user_id: int) -> Dict[str, Any]:
        """Check rate limit safely"""
        try:
            allowed, remaining = await self.rate_limiter.check_rate_limit(user_id)
            return {'allowed': allowed, 'remaining': remaining}
        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
            return {'allowed': True, 'remaining': 0}  # Allow on error
    
    async def _log_interaction_safely(self, user_id: int, channel_id: int, query_type: str, 
                                    query_text: str, status: str, error_message: str = None):
        """Log interaction with proper context handling"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self._log_interaction_sync,
                user_id, channel_id, query_type, query_text, status, error_message
            )
        except Exception as e:
            logger.error(f"Error logging interaction: {e}")
    
    @with_db_context
    def _log_interaction_sync(self, user_id: int, channel_id: int, query_type: str, 
                            query_text: str, status: str, error_message: str = None):
        """Synchronous interaction logging with database context"""
        try:
            asyncio.run(self.persistent_session.log_user_interaction(
                user_id, channel_id, query_type, query_text, status, error_message=error_message
            ))
        except Exception as e:
            logger.error(f"Sync interaction logging error: {e}")
    
    async def _generate_mockup_safely(self, image_bytes: bytes, prompt: str, 
                                    username: str, user_id: int, product_type: str) -> Optional[Dict[str, Any]]:
        """Generate mockup with isolation"""
        try:
            if not self.image_service:
                logger.error("Image service not available")
                return None
                
            return await self.image_service.generate_single_product_mockup(
                base_image_bytes=image_bytes,
                original_prompt=prompt,
                user_name=username,
                user_id=user_id,
                product_category=product_type
            )
        except Exception as e:
            logger.error(f"Mockup generation error: {e}")
            return None
    
    async def _store_mockup_safely(self, image_id: int, user_id: int, product_type: str, 
                                 mockup_prompt: str, mockup_image_bytes: bytes) -> Optional[int]:
        """Store mockup with proper context handling"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._store_mockup_sync,
                image_id, user_id, product_type, mockup_prompt, mockup_image_bytes
            )
        except Exception as e:
            logger.error(f"Error storing mockup: {e}")
            return None
    
    @with_db_context
    def _store_mockup_sync(self, image_id: int, user_id: int, product_type: str, 
                          mockup_prompt: str, mockup_image_bytes: bytes) -> Optional[int]:
        """Synchronous mockup storage with database context"""
        try:
            return asyncio.run(self.persistent_session.store_product_mockup(
                image_id, user_id, product_type, mockup_prompt, mockup_image_bytes
            ))
        except Exception as e:
            logger.error(f"Sync mockup storage error: {e}")
            return None
    
    async def _increment_rate_limit_safely(self, user_id: int):
        """Increment rate limit safely"""
        try:
            await self.rate_limiter.increment_rate_limit(user_id)
        except Exception as e:
            logger.error(f"Rate limit increment error: {e}")
    
    def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, 'executor'):
            self.executor.shutdown(wait=False)