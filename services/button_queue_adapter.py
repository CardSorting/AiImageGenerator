"""
Button Queue Adapter - Provides compatibility layer for button views
Adapts the unified queue system for use with existing button views
"""

import asyncio
import logging
from typing import Dict, Any, Optional

from .queue_manager import get_queue_manager
from .unified_job_queue import JobPriority

logger = logging.getLogger(__name__)


class ButtonQueueAdapter:
    """
    Adapter for button views to use unified queue system
    Provides the same interface as the old enhanced_mockup_queue
    """
    
    def __init__(self):
        self._queue_manager = get_queue_manager()
    
    async def submit_mockup_request(self, 
                                  user_id: int,
                                  user_name: str,
                                  product_category: str,
                                  base_image_bytes: bytes,
                                  original_prompt: str,
                                  aspect_ratio: str = "1:1",
                                  discord_channel_id: Optional[int] = None) -> str:
        """
        Submit a mockup request to the unified queue
        
        Returns:
            request_id: Job ID for tracking
        """
        try:
            # Debug logging for prompt issue
            logger.info(f"Button adapter - original_prompt: '{original_prompt}' (len: {len(original_prompt) if original_prompt else 0})")
            
            job_id = await self._queue_manager.create_mockup(
                user_id=user_id,
                user_name=user_name,
                base_image_bytes=base_image_bytes,
                product_category=product_category,
                user_prompt=original_prompt,
                aspect_ratio=aspect_ratio,
                priority=JobPriority.NORMAL,  # Normal priority to prevent queue jumping
                discord_channel_id=discord_channel_id
            )
            
            logger.info(f"Submitted mockup request via button adapter: {job_id}")
            return job_id
            
        except Exception as e:
            logger.error(f"Failed to submit mockup request: {e}")
            raise
    
    async def get_request_status(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a mockup request"""
        try:
            status = await self._queue_manager.get_job_status(request_id)
            
            if not status:
                return None
            
            # Convert unified queue status to old format
            return {
                'status': self._convert_status(status['status']),
                'queued_at': status['created_at'],
                'started_at': status.get('started_at'),
                'completed_at': status.get('completed_at'),
                'processing_time': status.get('processing_time'),
                'error': status.get('error_message'),
                'progress': 100 if status['status'] == 'completed' else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get request status: {e}")
            return None
    
    async def get_request_result(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get result of a completed mockup request"""
        try:
            result = await self._queue_manager.get_job_result(request_id)
            
            if not result:
                return None
            
            # Convert unified queue result to old format
            if result.get('success'):
                return {
                    'success': True,
                    'image_bytes': result.get('image_bytes'),
                    'mockup_result': result.get('mockup_result', {}),
                    'product_category': result.get('product_category')
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Unknown error')
                }
                
        except Exception as e:
            logger.error(f"Failed to get request result: {e}")
            return None
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics in old format"""
        try:
            stats = self._queue_manager.get_queue_stats()
            
            # Convert to old format
            return {
                'current_pending_requests': stats.get('queue_size', 0),
                'current_processing_batches': stats.get('processing_count', 0),
                'total_requests_received': stats.get('total_jobs_created', 0),
                'total_requests_completed': stats.get('total_jobs_completed', 0),
                'total_requests_failed': stats.get('total_jobs_failed', 0),
                'system_running': stats.get('running', False),
                'workers_active': stats.get('workers_active', 0)
            }
            
        except Exception as e:
            logger.error(f"Failed to get queue stats: {e}")
            return {
                'current_pending_requests': 0,
                'current_processing_batches': 0,
                'total_requests_received': 0,
                'total_requests_completed': 0,
                'total_requests_failed': 0,
                'system_running': False,
                'workers_active': 0
            }
    
    def _convert_status(self, unified_status: str) -> str:
        """Convert unified queue status to old format"""
        status_mapping = {
            'pending': 'pending',
            'processing': 'processing',
            'completed': 'completed',
            'failed': 'failed',
            'cancelled': 'failed',
            'retrying': 'processing'
        }
        
        return status_mapping.get(unified_status, 'pending')


# Global adapter instance for button views
_global_adapter: Optional[ButtonQueueAdapter] = None


def get_button_queue_adapter() -> ButtonQueueAdapter:
    """Get or create the global button queue adapter"""
    global _global_adapter
    
    if _global_adapter is None:
        _global_adapter = ButtonQueueAdapter()
    
    return _global_adapter