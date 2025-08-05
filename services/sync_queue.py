"""
Asynchronous queue service for WooCommerce syncing with loop prevention
Prevents race conditions and separates SEO optimization from WooCommerce sync
Now uses ProductCategoryMappingService for proper product type handling
Integrated with Job Flow Controller to prevent queue loops
"""
import asyncio
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from .woocommerce.product_category_mapping_service import ProductCategoryMappingService
from .job_flow_controller import get_job_flow_controller, JobType

logger = logging.getLogger(__name__)

@dataclass
class SyncJob:
    """Represents a WooCommerce sync job"""
    job_id: str
    image_bytes: bytes
    prompt: str
    user_name: str
    user_id: int
    created_at: datetime
    aspect_ratio: REDACTED_SECRET = None
    product_type: REDACTED_SECRET = None  # For mockup variants like 'playmat_product_showcase'
    retries: int = 0
    max_retries: int = 3

class SyncQueue:
    """Asynchronous queue for WooCommerce product sync operations"""
    
    def __init__(self, woocommerce_service=None):
        """
        Initialize sync queue
        
        Args:
            woocommerce_service: WooCommerce service instance
        """
        self.woocommerce_service = woocommerce_service
        self.product_mapping_service = ProductCategoryMappingService()
        self.queue = asyncio.Queue()
        self.running = False
        self.worker_task = None
        self.processed_jobs = {}  # Track completed jobs
        
    async def start_worker(self):
        """Start the queue worker"""
        if not self.running:
            self.running = True
            self.worker_task = asyncio.create_task(self._worker())
            logger.info("Sync queue worker started")
    
    async def stop_worker(self):
        """Stop the queue worker"""
        self.running = False
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass
        logger.info("Sync queue worker stopped")
    
    async def add_sync_job(self, image_bytes: bytes, prompt: str, user_name: str, user_id: int, 
                          aspect_ratio: REDACTED_SECRET = None, product_type: REDACTED_SECRET = None) -> str:
        """
        Add a sync job to the queue with loop prevention
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio for product categorization
            product_type: Product type for mockup variants (e.g., 'playmat_product_showcase')
            
        Returns:
            Job ID for tracking
        """
        # Check with job flow controller first to prevent loops
        flow_controller = get_job_flow_controller()
        can_process, reason = flow_controller.can_process_job(
            image_bytes, user_id, JobType.WOOCOMMERCE_SYNC,
            context={'aspect_ratio': aspect_ratio, 'product_type': product_type}
        )
        
        if not can_process:
            REDACTED_SECRETf"WooCommerce sync job blocked by flow controller: {reason}")
            raise ValueError(f"Cannot process sync job: {reason}")
        import time
        job_id = f"sync_{user_id}_{int(time.time() * 1000)}"  # Use milliseconds for uniqueness
        
        job = SyncJob(
            job_id=job_id,
            image_bytes=image_bytes,
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            created_at=datetime.now(),
            aspect_ratio=aspect_ratio,
            product_type=product_type
        )
        
        await self.queue.put(job)
        logger.info(f"Added sync job to queue: {job_id}")
        return job_id
    
    async def _worker(self):
        """Background worker to process sync jobs"""
        while self.running:
            try:
                # Wait for job with timeout to allow graceful shutdown
                job = await asyncio.wait_for(self.queue.get(), timeout=1.0)
                
                if not self.woocommerce_service:
                    REDACTED_SECRETf"No WooCommerce service available for job {job.job_id}")
                    continue
                
                # Process the sync job
                await self._process_sync_job(job)
                
            except asyncio.TimeoutError:
                # No job available, continue loop
                continue
            except Exception as e:
                logger.error(f"Error in sync queue worker: {e}")
                await asyncio.sleep(1)  # Brief pause before retrying
    
    async def _process_sync_job(self, job: SyncJob):
        """Process a single sync job"""
        try:
            logger.info(f"Processing sync job: {job.job_id}")
            
            # Attempt WooCommerce sync
            if self.woocommerce_service:
                # Use specific product type if provided (for button mockups)
                if job.product_type:
                    logger.info(f"Syncing with explicit product type: {job.product_type}")
                    result = await self.woocommerce_service.sync_image_as_product_with_type(
                        job.image_bytes, job.prompt, job.user_name, job.user_id, job.product_type
                    )
                else:
                    # Fall back to aspect ratio-based product determination
                    logger.info(f"Syncing with aspect ratio determination: {job.aspect_ratio}")
                    result = await self.woocommerce_service.sync_image_as_product(
                        job.image_bytes, job.prompt, job.user_name, job.user_id, job.aspect_ratio
                    )
            else:
                result = None
            
            if result:
                # Success
                self.processed_jobs[job.job_id] = {
                    'status': 'success',
                    'result': result,
                    'completed_at': datetime.now()
                }
                logger.info(f"Successfully processed sync job {job.job_id}: Product ID {result.get('product_id')}")
                
                # Notify job flow controller of successful completion
                flow_controller = get_job_flow_controller()
                flow_controller.mark_job_completed(
                    job.image_bytes, job.user_id, JobType.WOOCOMMERCE_SYNC,
                    success=True,
                    context={'job_id': job.job_id, 'product_id': result.get('product_id')}
                )
            else:
                # Failed but don't retry (API issues)
                self.processed_jobs[job.job_id] = {
                    'status': 'failed',
                    'error': 'WooCommerce API not accessible',
                    'completed_at': datetime.now()
                }
                logger.info(f"Sync job {job.job_id} failed - API not accessible")
                
                # Notify job flow controller of failure
                flow_controller = get_job_flow_controller()
                flow_controller.mark_job_completed(
                    job.image_bytes, job.user_id, JobType.WOOCOMMERCE_SYNC,
                    success=False,
                    context={'job_id': job.job_id, 'error': 'WooCommerce API not accessible'}
                )
                
        except Exception as e:
            # Handle retries
            job.retries += 1
            if job.retries < job.max_retries:
                REDACTED_SECRETf"Sync job {job.job_id} failed (attempt {job.retries}), retrying: {e}")
                await asyncio.sleep(2 ** job.retries)  # Exponential backoff
                await self.queue.put(job)  # Re-queue for retry
            else:
                self.processed_jobs[job.job_id] = {
                    'status': 'failed',
                    'error': str(e),
                    'completed_at': datetime.now(),
                    'retries': job.retries
                }
                logger.error(f"Sync job {job.job_id} failed after {job.retries} retries: {e}")
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a sync job
        
        Args:
            job_id: Job ID to check
            
        Returns:
            Job status dict or None if not found
        """
        return self.processed_jobs.get(job_id)
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            'queue_size': self.queue.qsize(),
            'running': self.running,
            'processed_jobs': len(self.processed_jobs),
            'successful_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'success']),
            'failed_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'failed'])
        }