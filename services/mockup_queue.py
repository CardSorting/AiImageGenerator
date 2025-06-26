"""
Dedicated queue service for product mockup generation to prevent collisions
Separated from WooCommerce sync queue for better pipeline performance
"""
import asyncio
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
import time

logger = logging.getLogger(__name__)

@dataclass
class MockupJob:
    """Represents a product mockup generation job"""
    job_id: str
    base_image_bytes: bytes
    original_prompt: str
    user_name: str
    user_id: int
    aspect_ratio: str
    created_at: datetime
    retries: int = 0
    max_retries: int = 2
    priority: int = 1  # Higher numbers = higher priority

class MockupQueue:
    """
    Dedicated asynchronous queue for product mockup generation
    Prevents collisions with WooCommerce sync operations
    """
    
    def __init__(self, mockup_service=None, sync_queue=None):
        """
        Initialize mockup queue
        
        Args:
            mockup_service: ProductMockupService instance
            sync_queue: SyncQueue instance for downstream processing
        """
        self.mockup_service = mockup_service
        self.sync_queue = sync_queue
        self.queue = asyncio.PriorityQueue()
        self.running = False
        self.worker_task = None
        self.processed_jobs = {}  # Track completed jobs
        self.active_jobs = {}     # Track currently processing jobs
        self.max_concurrent_jobs = 2  # Limit concurrent mockup generation
        self.semaphore = asyncio.Semaphore(self.max_concurrent_jobs)
    
    async def start(self):
        """Start the mockup queue worker"""
        if not self.running:
            self.running = True
            self.worker_task = asyncio.create_task(self._worker())
            logger.info("Mockup queue worker started with max concurrent jobs: %d", self.max_concurrent_jobs)
    
    async def stop(self):
        """Stop the mockup queue worker"""
        self.running = False
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass
        logger.info("Mockup queue worker stopped")
    
    async def add_mockup_job(self, base_image_bytes: bytes, original_prompt: str, 
                           user_name: str, user_id: int, aspect_ratio: str, 
                           priority: int = 1) -> str:
        """
        Add a mockup generation job to the queue
        
        Args:
            base_image_bytes: Original generated image data
            original_prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio for product categorization
            priority: Job priority (higher = processed first)
            
        Returns:
            Job ID for tracking
        """
        job_id = f"mockup_{user_id}_{int(time.time() * 1000)}"
        
        job = MockupJob(
            job_id=job_id,
            base_image_bytes=base_image_bytes,
            original_prompt=original_prompt,
            user_name=user_name,
            user_id=user_id,
            aspect_ratio=aspect_ratio,
            created_at=datetime.now(),
            priority=priority
        )
        
        # Use negative priority for max-heap behavior (higher priority first)
        await self.queue.put((-priority, time.time(), job))
        logger.info("Added mockup job to queue: %s (priority: %d)", job_id, priority)
        return job_id
    
    async def _worker(self):
        """Background worker to process mockup jobs with concurrency control"""
        while self.running:
            try:
                # Wait for job with timeout to allow graceful shutdown
                priority_item = await asyncio.wait_for(self.queue.get(), timeout=1.0)
                _, timestamp, job = priority_item
                
                if not self.mockup_service:
                    REDACTED_SECRET"No mockup service available for job %s", job.job_id)
                    continue
                
                # Process job with concurrency control
                async with self.semaphore:
                    self.active_jobs[job.job_id] = job
                    await self._process_mockup_job(job)
                    self.active_jobs.pop(job.job_id, None)
                
            except asyncio.TimeoutError:
                # No job available, continue loop
                continue
            except Exception as e:
                logger.error("Error in mockup queue worker: %s", e)
                await asyncio.sleep(1)
    
    async def _process_mockup_job(self, job: MockupJob):
        """Process a single mockup generation job"""
        try:
            logger.info("Processing mockup job: %s", job.job_id)
            start_time = time.time()
            
            # Generate mockups using the dedicated service
            if self.mockup_service:
                mockups = await self.mockup_service.generate_mockups(
                    job.base_image_bytes, 
                    job.original_prompt, 
                    job.user_name, 
                    job.user_id, 
                    job.aspect_ratio
                )
            else:
                mockups = []
            
            generation_time = time.time() - start_time
            
            if mockups:
                # Queue each mockup for WooCommerce sync
                sync_jobs = []
                for mockup in mockups:
                    if self.sync_queue:
                        sync_job_id = await self.sync_queue.add_sync_job(
                            image_bytes=mockup['image_bytes'],
                            prompt=mockup['prompt'],
                            user_name=job.user_name,
                            user_id=job.user_id,
                            aspect_ratio=job.aspect_ratio,
                            product_type=mockup['type']
                        )
                        sync_jobs.append(sync_job_id)
                
                # Record successful completion
                self.processed_jobs[job.job_id] = {
                    'status': 'success',
                    'mockups_generated': len(mockups),
                    'mockup_types': [m.get('display_name', m['type']) for m in mockups],
                    'sync_jobs': sync_jobs,
                    'generation_time': generation_time,
                    'completed_at': datetime.now()
                }
                
                logger.info("Successfully processed mockup job %s: %d mockups in %.2fs", 
                          job.job_id, len(mockups), generation_time)
            else:
                # No mockups generated (possibly no generators for this category)
                self.processed_jobs[job.job_id] = {
                    'status': 'no_mockups',
                    'message': f'No mockup generators available for {job.aspect_ratio}',
                    'generation_time': generation_time,
                    'completed_at': datetime.now()
                }
                
                logger.info("Mockup job %s completed with no mockups generated", job.job_id)
                
        except Exception as e:
            # Handle retries with exponential backoff
            job.retries += 1
            if job.retries < job.max_retries:
                retry_delay = 2 ** job.retries
                REDACTED_SECRET"Mockup job %s failed (attempt %d), retrying in %ds: %s", 
                             job.job_id, job.retries, retry_delay, e)
                
                await asyncio.sleep(retry_delay)
                # Re-queue with same priority but updated timestamp
                await self.queue.put((-job.priority, time.time(), job))
            else:
                self.processed_jobs[job.job_id] = {
                    'status': 'failed',
                    'error': str(e),
                    'completed_at': datetime.now(),
                    'retries': job.retries
                }
                logger.error("Mockup job %s failed after %d retries: %s", 
                           job.job_id, job.retries, e)
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a mockup job
        
        Args:
            job_id: Job ID to check
            
        Returns:
            Job status dict or None if not found
        """
        if job_id in self.active_jobs:
            return {
                'status': 'processing',
                'started_at': self.active_jobs[job_id].created_at
            }
        return self.processed_jobs.get(job_id)
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get mockup queue statistics"""
        return {
            'queue_size': self.queue.qsize(),
            'active_jobs': len(self.active_jobs),
            'max_concurrent_jobs': self.max_concurrent_jobs,
            'running': self.running,
            'processed_jobs': len(self.processed_jobs),
            'successful_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'success']),
            'failed_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'failed']),
            'no_mockup_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'no_mockups'])
        }
    
    def get_active_jobs(self) -> List[Dict[str, Any]]:
        """Get list of currently active mockup jobs"""
        return [
            {
                'job_id': job.job_id,
                'user_id': job.user_id,
                'aspect_ratio': job.aspect_ratio,
                'started_at': job.created_at,
                'priority': job.priority
            }
            for job in self.active_jobs.values()
        ]