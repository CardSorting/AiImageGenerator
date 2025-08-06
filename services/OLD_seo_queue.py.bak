"""
SEO Queue Service - Dedicated queue for SEO processing
Handles SEO optimization with separation of concerns from WooCommerce sync
"""
import asyncio
import logging
import time
import uuid
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from .seo_optimization_service import SEOOptimizationService

logger = logging.getLogger(__name__)

@dataclass
class SEOJob:
    """SEO processing job with metadata"""
    job_id: str
    product_type: str
    original_prompt: str
    user_name: str
    user_id: int
    enhanced_metadata: Optional[Dict[str, Any]] = None
    created_at: float = field(default_factory=time.time)
    priority: int = 0  # Higher = more important
    status: str = "pending"  # pending, processing, completed, failed
    result: Optional[Dict[str, Any]] = None
    error: REDACTED_SECRET = None
    retries: int = 0
    max_retries: int = 3

class SEOQueue:
    """
    Dedicated SEO processing queue with separation of concerns
    Single Responsibility: SEO job queuing and processing management
    """
    
    def __init__(self, max_workers: int = 3):
        """Initialize SEO queue with thread pool"""
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.seo_service = SEOOptimizationService()
        
        # Thread-safe job management
        self.jobs: Dict[str, SEOJob] = {}
        self.job_lock = Lock()
        self.processing_jobs: Dict[str, SEOJob] = {}
        
        # Queue management
        self.job_queue = asyncio.Queue()
        self.is_running = False
        self.worker_tasks = []
        
        logger.info(f"SEO queue initialized with {max_workers} workers")
    
    async def start(self):
        """Start the SEO queue workers"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start worker tasks
        for i in range(self.max_workers):
            task = asyncio.create_task(self._worker(f"seo_worker_{i}"))
            self.worker_tasks.append(task)
        
        logger.info(f"SEO queue started with {len(self.worker_tasks)} workers")
    
    async def stop(self):
        """Stop the SEO queue workers"""
        self.is_running = False
        
        # Cancel all worker tasks
        for task in self.worker_tasks:
            task.cancel()
        
        # Wait for tasks to complete
        if self.worker_tasks:
            await asyncio.gather(*self.worker_tasks, return_exceptions=True)
        
        self.worker_tasks.clear()
        self.executor.shutdown(wait=True)
        
        logger.info("SEO queue stopped")
    
    def enqueue_seo_job(self, product_type: str, original_prompt: str, 
                       user_name: str, user_id: int,
                       enhanced_metadata: Optional[Dict[str, Any]] = None,
                       priority: int = 0) -> str:
        """
        Enqueue SEO optimization job
        Returns job ID for tracking
        """
        job_id = f"seo_{user_id}_{int(time.time() * 1000)}"
        
        job = SEOJob(
            job_id=job_id,
            product_type=product_type,
            original_prompt=original_prompt,
            user_name=user_name,
            user_id=user_id,
            enhanced_metadata=enhanced_metadata,
            priority=priority
        )
        
        with self.job_lock:
            self.jobs[job_id] = job
        
        # Add to async queue (non-blocking)
        try:
            self.job_queue.put_nowait(job)
            logger.info(f"SEO job enqueued: {job_id} for {product_type}")
        except asyncio.QueueFull:
            REDACTED_SECRETf"SEO queue full, job {job_id} may be delayed")
            # Still track the job for processing
        
        return job_id
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get status of SEO job"""
        with self.job_lock:
            job = self.jobs.get(job_id)
            if not job:
                return None
            
            return {
                "job_id": job.job_id,
                "status": job.status,
                "product_type": job.product_type,
                "created_at": job.created_at,
                "retries": job.retries,
                "error": job.error
            }
    
    def get_seo_result(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get completed SEO result"""
        with self.job_lock:
            job = self.jobs.get(job_id)
            if not job or job.status != "completed":
                return None
            
            return job.result
    
    def has_completed_seo(self, job_id: str) -> bool:
        """Check if SEO job is completed"""
        with self.job_lock:
            job = self.jobs.get(job_id)
            return job is not None and job.status == "completed"
    
    async def wait_for_seo_completion(self, job_id: str, timeout: float = 30.0) -> Optional[Dict[str, Any]]:
        """
        Wait for SEO job completion with timeout
        Returns SEO result or None if timeout/failed
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            with self.job_lock:
                job = self.jobs.get(job_id)
                if not job:
                    return None
                
                if job.status == "completed":
                    return job.result
                elif job.status == "failed":
                    logger.error(f"SEO job {job_id} failed: {job.error}")
                    return None
            
            # Wait before checking again
            await asyncio.sleep(0.5)
        
        REDACTED_SECRETf"SEO job {job_id} timed out after {timeout}s")
        return None
    
    async def _worker(self, worker_name: str):
        """SEO queue worker process"""
        logger.info(f"SEO worker {worker_name} started")
        
        while self.is_running:
            try:
                # Get job from queue with timeout
                job = await asyncio.wait_for(self.job_queue.get(), timeout=1.0)
                
                # Process job
                await self._process_seo_job(job, worker_name)
                
                # Mark task done
                self.job_queue.task_done()
                
            except asyncio.TimeoutError:
                # Continue loop if no jobs available
                continue
            except Exception as e:
                logger.error(f"SEO worker {worker_name} error: {e}")
                await asyncio.sleep(1.0)
        
        logger.info(f"SEO worker {worker_name} stopped")
    
    async def _process_seo_job(self, job: SEOJob, worker_name: str):
        """Process individual SEO job"""
        try:
            # Update job status
            with self.job_lock:
                job.status = "processing"
                self.processing_jobs[job.job_id] = job
            
            logger.info(f"Processing SEO job {job.job_id} on {worker_name}")
            
            # Run SEO optimization in thread pool (it's synchronous)
            loop = asyncio.get_event_loop()
            seo_result = await loop.run_in_executor(
                self.executor,
                self._run_seo_optimization,
                job
            )
            
            # Update job with result
            with self.job_lock:
                job.status = "completed"
                job.result = seo_result
                self.processing_jobs.pop(job.job_id, None)
            
            logger.info(f"SEO job {job.job_id} completed successfully")
            
        except Exception as e:
            logger.error(f"SEO job {job.job_id} failed: {e}")
            
            # Handle retry logic
            with self.job_lock:
                job.retries += 1
                job.error = str(e)
                
                if job.retries < job.max_retries:
                    job.status = "pending"
                    # Re-queue with exponential backoff
                    asyncio.create_task(self._requeue_job_with_delay(job))
                else:
                    job.status = "failed"
                
                self.processing_jobs.pop(job.job_id, None)
    
    def _run_seo_optimization(self, job: SEOJob) -> Dict[str, Any]:
        """Run SEO optimization synchronously"""
        return self.seo_service.optimize_product_seo(
            product_type=job.product_type,
            original_prompt=job.original_prompt,
            enhanced_metadata=job.enhanced_metadata,
            price="0.00"  # Default price
        )
    
    async def _requeue_job_with_delay(self, job: SEOJob):
        """Re-queue failed job with exponential backoff"""
        delay = min(2 ** job.retries, 30)  # Max 30 second delay
        await asyncio.sleep(delay)
        
        try:
            await self.job_queue.put(job)
            logger.info(f"Re-queued SEO job {job.job_id} after {delay}s delay")
        except Exception as e:
            logger.error(f"Failed to re-queue SEO job {job.job_id}: {e}")
    
    def cleanup_old_jobs(self, max_age_hours: int = 24):
        """Clean up old completed/failed jobs"""
        current_time = time.time()
        cutoff_time = current_time - (max_age_hours * 3600)
        
        with self.job_lock:
            jobs_to_remove = []
            
            for job_id, job in self.jobs.items():
                if (job.created_at < cutoff_time and 
                    job.status in ["completed", "failed"]):
                    jobs_to_remove.append(job_id)
            
            for job_id in jobs_to_remove:
                del self.jobs[job_id]
            
            if jobs_to_remove:
                logger.info(f"Cleaned up {len(jobs_to_remove)} old SEO jobs")
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        with self.job_lock:
            stats = {
                "total_jobs": len(self.jobs),
                "pending": sum(1 for job in self.jobs.values() if job.status == "pending"),
                "processing": len(self.processing_jobs),
                "completed": sum(1 for job in self.jobs.values() if job.status == "completed"),
                "failed": sum(1 for job in self.jobs.values() if job.status == "failed"),
                "queue_size": self.job_queue.qsize(),
                "workers": len(self.worker_tasks),
                "is_running": self.is_running
            }
        
        return stats

# Global SEO queue instance
seo_queue = SEOQueue()