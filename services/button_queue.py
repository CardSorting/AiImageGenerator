"""
Button Queue Service
Dedicated queue for button operations to prevent Discord event loop collisions
"""

import asyncio
import logging
from typing import Dict, Any, Optional
import uuid
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class ButtonJobStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing" 
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class ButtonJob:
    """Button operation job"""
    job_id: str
    user_id: int
    username: str
    channel_id: int
    product_type: str
    product_name: str
    original_prompt: str
    image_bytes: bytes
    status: ButtonJobStatus = ButtonJobStatus.PENDING
    created_at: float = None
    result: Optional[Dict[str, Any]] = None
    error: REDACTED_SECRET = None
    
    def __post_init__(self):
        if self.created_at is None:
            import time
            self.created_at = time.time()

class ButtonQueue:
    """Asynchronous queue for button operations with collision prevention"""
    
    def __init__(self, max_concurrent_jobs: int = 3):
        self.max_concurrent_jobs = max_concurrent_jobs
        self.jobs: Dict[str, ButtonJob] = {}
        self.processing_jobs: Dict[str, asyncio.Task] = {}
        self.queue = asyncio.Queue()
        self.worker_task = None
        self.button_operation_service = None
        self._running = False
        
    def initialize(self, button_operation_service):
        """Initialize with button operation service"""
        self.button_operation_service = button_operation_service
        
    async def start_worker(self):
        """Start the queue worker"""
        if self._running:
            return
            
        self._running = True
        self.worker_task = asyncio.create_task(self._worker())
        logger.info("Button queue worker started")
        
    async def stop_worker(self):
        """Stop the queue worker"""
        self._running = False
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass
        logger.info("Button queue worker stopped")
        
    async def submit_button_job(self, user_id: int, username: str, channel_id: int,
                               product_type: str, product_name: str, 
                               original_prompt: str, image_bytes: bytes) -> str:
        """Submit a button job and return job ID"""
        job_id = str(uuid.uuid4())
        
        job = ButtonJob(
            job_id=job_id,
            user_id=user_id,
            username=username,
            channel_id=channel_id,
            product_type=product_type,
            product_name=product_name,
            original_prompt=original_prompt,
            image_bytes=image_bytes
        )
        
        self.jobs[job_id] = job
        await self.queue.put(job_id)
        
        logger.info(f"Submitted button job {job_id} for user {user_id}, product {product_type}")
        return job_id
        
    async def get_job_status(self, job_id: str) -> Optional[ButtonJob]:
        """Get job status and result"""
        return self.jobs.get(job_id)
        
    async def wait_for_job(self, job_id: str, timeout: float = 30.0) -> Optional[Dict[str, Any]]:
        """Wait for job completion with timeout"""
        try:
            start_time = asyncio.get_event_loop().time()
            
            while asyncio.get_event_loop().time() - start_time < timeout:
                job = self.jobs.get(job_id)
                if not job:
                    return None
                    
                if job.status == ButtonJobStatus.COMPLETED:
                    return job.result
                elif job.status == ButtonJobStatus.FAILED:
                    return {'success': False, 'error': job.error}
                    
                await asyncio.sleep(0.1)
                
            # Timeout
            job = self.jobs.get(job_id)
            if job:
                job.status = ButtonJobStatus.FAILED
                job.error = "Timeout"
                
            return {'success': False, 'error': 'timeout'}
            
        except Exception as e:
            logger.error(f"Error waiting for job {job_id}: {e}")
            return {'success': False, 'error': str(e)}
            
    async def _worker(self):
        """Queue worker that processes button jobs"""
        logger.info("Button queue worker started processing")
        
        while self._running:
            try:
                # Wait for jobs with timeout to allow periodic cleanup
                try:
                    job_id = await asyncio.wait_for(self.queue.get(), timeout=1.0)
                except asyncio.TimeoutError:
                    # Periodic cleanup of old jobs
                    await self._cleanup_old_jobs()
                    continue
                    
                job = self.jobs.get(job_id)
                if not job:
                    continue
                    
                # Check if we have capacity
                active_jobs = len(self.processing_jobs)
                if active_jobs >= self.max_concurrent_jobs:
                    # Put job back in queue and wait
                    await self.queue.put(job_id)
                    await asyncio.sleep(0.1)
                    continue
                    
                # Process the job
                job.status = ButtonJobStatus.PROCESSING
                task = asyncio.create_task(self._process_job(job))
                self.processing_jobs[job_id] = task
                
                logger.info(f"Started processing button job {job_id}")
                
            except Exception as e:
                logger.error(f"Error in button queue worker: {e}")
                await asyncio.sleep(1.0)
                
    async def _process_job(self, job: ButtonJob):
        """Process a single button job"""
        try:
            logger.info(f"Processing button job {job.job_id} for user {job.user_id}")
            
            if not self.button_operation_service:
                raise Exception("Button operation service not initialized")
                
            # Execute the mockup generation
            result = await self.button_operation_service.handle_mockup_generation(
                user_id=job.user_id,
                username=job.username,
                channel_id=job.channel_id,
                product_type=job.product_type,
                product_name=job.product_name,
                original_prompt=job.original_prompt,
                image_bytes=job.image_bytes
            )
            
            # Update job with result
            job.result = result
            if result.get('success'):
                job.status = ButtonJobStatus.COMPLETED
                logger.info(f"Button job {job.job_id} completed successfully")
            else:
                job.status = ButtonJobStatus.FAILED
                job.error = result.get('error', 'Unknown error')
                logger.error(f"Button job {job.job_id} failed: {job.error}")
                
        except Exception as e:
            logger.error(f"Error processing button job {job.job_id}: {e}")
            job.status = ButtonJobStatus.FAILED
            job.error = str(e)
            
        finally:
            # Remove from processing jobs
            if job.job_id in self.processing_jobs:
                del self.processing_jobs[job.job_id]
                
    async def _cleanup_old_jobs(self):
        """Clean up old completed jobs"""
        import time
        current_time = time.time()
        cutoff_time = current_time - 300  # 5 minutes
        
        to_remove = []
        for job_id, job in self.jobs.items():
            if (job.status in [ButtonJobStatus.COMPLETED, ButtonJobStatus.FAILED] and 
                job.created_at < cutoff_time):
                to_remove.append(job_id)
                
        for job_id in to_remove:
            del self.jobs[job_id]
            
        if to_remove:
            logger.info(f"Cleaned up {len(to_remove)} old button jobs")
            
    def get_queue_stats(self) -> Dict[str, int]:
        """Get queue statistics"""
        stats = {
            'total_jobs': len(self.jobs),
            'pending_jobs': sum(1 for job in self.jobs.values() if job.status == ButtonJobStatus.PENDING),
            'processing_jobs': len(self.processing_jobs),
            'completed_jobs': sum(1 for job in self.jobs.values() if job.status == ButtonJobStatus.COMPLETED),
            'failed_jobs': sum(1 for job in self.jobs.values() if job.status == ButtonJobStatus.FAILED),
            'queue_size': self.queue.qsize()
        }
        return stats

# Global button queue instance
button_queue = ButtonQueue(max_concurrent_jobs=3)