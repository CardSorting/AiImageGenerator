"""
SEO Queue Manager - Simple integration with existing sync queue
Handles SEO optimization separately from WooCommerce sync to prevent collisions
"""
import asyncio
import logging
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass

from .seo_queue import seo_queue
from .sync_queue import SyncJob

logger = logging.getLogger(__name__)

@dataclass
class EnhancedSyncJob(SyncJob):
    """Extended sync job with SEO support"""
    enhanced_metadata: Optional[Dict[str, Any]] = None
    seo_job_id: REDACTED_SECRET = None
    precomputed_seo: Optional[Dict[str, Any]] = None

class SEOQueueManager:
    """
    Manages SEO optimization queue integration with WooCommerce sync
    Single Responsibility: Coordinate SEO processing with sync operations
    """
    
    def __init__(self):
        """Initialize SEO queue manager"""
        self.active_seo_jobs: Dict[str, str] = {}  # sync_job_id -> seo_job_id
        logger.info("SEO queue manager initialized")
    
    async def enqueue_sync_with_seo(self, image_bytes: bytes, prompt: str, user_name: str, 
                                   user_id: int, aspect_ratio: str = None,
                                   enhanced_metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Enqueue sync job with SEO optimization
        Returns sync job ID for tracking
        """
        # Start SEO queue if needed
        if not seo_queue.is_running:
            await seo_queue.start()
        
        # Create sync job ID
        sync_job_id = f"sync_{user_id}_{int(time.time() * 1000)}"
        
        # Determine product type
        product_type = self._determine_product_type(aspect_ratio)
        
        # Enqueue SEO job first
        seo_job_id = seo_queue.enqueue_seo_job(
            product_type=product_type,
            original_prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            enhanced_metadata=enhanced_metadata,
            priority=1
        )
        
        # Track the relationship
        self.active_seo_jobs[sync_job_id] = seo_job_id
        
        logger.info(f"Enqueued sync job {sync_job_id} with SEO job {seo_job_id}")
        return sync_job_id
    
    async def get_seo_optimized_sync_data(self, sync_job_id: str, timeout: float = 25.0) -> Dict[str, Any]:
        """
        Get SEO-optimized data for sync job
        Returns sync-ready data or fallback
        """
        seo_job_id = self.active_seo_jobs.get(sync_job_id)
        if not seo_job_id:
            REDACTED_SECRETf"No SEO job found for sync job {sync_job_id}")
            return {}
        
        # Wait for SEO completion
        seo_result = await seo_queue.wait_for_seo_completion(seo_job_id, timeout)
        
        if seo_result:
            logger.info(f"SEO optimization completed for sync job {sync_job_id}")
            return {
                "seo_optimized": True,
                "seo_content": seo_result,
                "seo_job_id": seo_job_id
            }
        else:
            REDACTED_SECRETf"SEO optimization failed/timed out for sync job {sync_job_id}")
            return {
                "seo_optimized": False,
                "seo_content": {},
                "seo_job_id": seo_job_id
            }
    
    def cleanup_seo_job(self, sync_job_id: str):
        """Clean up SEO job tracking"""
        if sync_job_id in self.active_seo_jobs:
            seo_job_id = self.active_seo_jobs.pop(sync_job_id)
            logger.info(f"Cleaned up SEO job {seo_job_id} for sync job {sync_job_id}")
    
    def _determine_product_type(self, aspect_ratio: str = None) -> str:
        """Determine product type from aspect ratio"""
        if not aspect_ratio:
            return "playmat"
        
        # Use consistent mapping with ExtensibleProductFactory
        aspect_mapping = {
            "16:9": "playmat",
            "9:16": "atc", 
            "1:1": "shirt",      # Fixed: was incorrectly mapping to playmat
            "4:3": "notebook",   # Fixed: better mapping for 4:3 ratio
            "3:4": "atc"
        }
        
        return aspect_mapping.get(aspect_ratio, "playmat")
    
    def get_manager_stats(self) -> Dict[str, Any]:
        """Get manager statistics"""
        return {
            "active_seo_jobs": len(self.active_seo_jobs),
            "seo_queue_stats": seo_queue.get_queue_stats()
        }

# Global instance
seo_queue_manager = SEOQueueManager()