"""
Async Button Queue
High-performance asynchronous queue for button operations with collision prevention
"""

import asyncio
import logging
from typing import Dict, Any, Optional, Callable
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

class QueueJobStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class ButtonQueueJob:
    """Button queue job with comprehensive tracking"""
    job_id: str
    user_id: int
    username: str
    channel_id: int
    product_type: str
    product_name: str
    original_prompt: str
    image_bytes: bytes
    status: QueueJobStatus = QueueJobStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: REDACTED_SECRET = None
    retry_count: int = 0
    max_retries: int = 2

class AsyncButtonQueue:
    """Asynchronous button queue with collision prevention and retry logic"""
    
    def __init__(self, max_concurrent_jobs: int = 3, max_queue_size: int = 50):
        self.max_concurrent_jobs = max_concurrent_jobs
        self.max_queue_size = max_queue_size
        
        # Job management
        self.jobs: Dict[str, ButtonQueueJob] = {}
        self.pending_queue = asyncio.Queue(maxsize=max_queue_size)
        self.active_jobs: Dict[str, asyncio.Task] = {}
        
        # Worker management
        self.workers: list[asyncio.Task] = []
        self.running = False
        
        # Operation callback
        self.operation_callback: Optional[Callable] = None
        
    def set_operation_callback(self, callback: Callable):
        """Set the callback for processing operations"""
        self.operation_callback = callback
        
    async def start_queue(self):
        """Start the queue workers"""
        if self.running:
            return
            
        self.running = True
        
        # Start worker tasks
        for i in range(self.max_concurrent_jobs):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self.workers.append(worker)
            
        logger.info(f"Started async button queue with {len(self.workers)} workers")
        
    async def stop_queue(self):
        """Stop the queue workers"""
        self.running = False
        
        # Cancel all workers
        for worker in self.workers:
            worker.cancel()
            
        # Wait for workers to finish
        if self.workers:
            await asyncio.gather(*self.workers, return_exceptions=True)
            
        self.workers.clear()
        logger.info("Stopped async button queue")
        
    async def submit_job(self, user_id: int, username: str, channel_id: int,
                        product_type: str, product_name: str, 
                        original_prompt: str, image_bytes: bytes) -> str:
        """Submit a job to the queue"""
        
        # Check queue capacity
        if self.pending_queue.qsize() >= self.max_queue_size:
            raise Exception("Queue is full, please try again later")
            
        # Create job
        job_id = str(uuid.uuid4())
        job = ButtonQueueJob(
            job_id=job_id,
            user_id=user_id,
            username=username,
            channel_id=channel_id,
            product_type=product_type,
            product_name=product_name,
            original_prompt=original_prompt,
            image_bytes=image_bytes
        )
        
        # Store and queue job
        self.jobs[job_id] = job
        await self.pending_queue.put(job_id)
        
        logger.info(f"Submitted button job {job_id} for user {user_id}, product {product_type}")
        return job_id
        
    async def get_job_result(self, job_id: str, timeout: float = 30.0) -> Optional[Dict[str, Any]]:
        """Wait for job completion and return result"""
        try:
            start_time = asyncio.get_event_loop().time()
            
            while asyncio.get_event_loop().time() - start_time < timeout:
                job = self.jobs.get(job_id)
                if not job:
                    return {'success': False, 'error': 'job_not_found'}
                    
                if job.status == QueueJobStatus.COMPLETED:
                    return job.result
                elif job.status in [QueueJobStatus.FAILED, QueueJobStatus.CANCELLED]:
                    return {'success': False, 'error': job.error or 'job_failed'}
                    
                await asyncio.sleep(0.1)
                
            # Timeout reached
            return {'success': False, 'error': 'timeout'}
            
        except Exception as e:
            logger.error(f"Error waiting for job {job_id}: {e}")
            return {'success': False, 'error': str(e)}
            
    def get_job_status(self, job_id: str) -> Optional[ButtonQueueJob]:
        """Get job status"""
        return self.jobs.get(job_id)
        
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        job = self.jobs.get(job_id)
        if not job:
            return False
            
        if job.status == QueueJobStatus.PENDING:
            job.status = QueueJobStatus.CANCELLED
            return True
        elif job.status == QueueJobStatus.PROCESSING:
            # Cancel active task
            if job_id in self.active_jobs:
                self.active_jobs[job_id].cancel()
                job.status = QueueJobStatus.CANCELLED
                return True
                
        return False
        
    async def _worker(self, worker_name: str):
        """Queue worker that processes jobs"""
        logger.info(f"Button queue worker {worker_name} started")
        
        while self.running:
            try:
                # Get next job with timeout
                try:
                    job_id = await asyncio.wait_for(self.pending_queue.get(), timeout=1.0)
                except asyncio.TimeoutError:
                    continue
                    
                job = self.jobs.get(job_id)
                if not job or job.status != QueueJobStatus.PENDING:
                    continue
                    
                # Process the job
                await self._process_job(job, worker_name)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in button queue worker {worker_name}: {e}")
                await asyncio.sleep(1.0)
                
        logger.info(f"Button queue worker {worker_name} stopped")
        
    async def _process_job(self, job: ButtonQueueJob, worker_name: str):
        """Process a single job"""
        job.status = QueueJobStatus.PROCESSING
        job.started_at = datetime.now()
        
        # Create task for this job
        task = asyncio.create_task(self._execute_job(job))
        self.active_jobs[job.job_id] = task
        
        try:
            logger.info(f"Worker {worker_name} processing job {job.job_id}")
            
            # Wait for job completion
            await task
            
            logger.info(f"Worker {worker_name} completed job {job.job_id}")
            
        except asyncio.CancelledError:
            job.status = QueueJobStatus.CANCELLED
            job.error = "Job was cancelled"
            logger.info(f"Job {job.job_id} was cancelled")
        except Exception as e:
            job.status = QueueJobStatus.FAILED
            job.error = str(e)
            logger.error(f"Job {job.job_id} failed: {e}")
        finally:
            # Clean up active job tracking
            if job.job_id in self.active_jobs:
                del self.active_jobs[job.job_id]
            job.completed_at = datetime.now()
            
    async def _execute_job(self, job: ButtonQueueJob):
        """Execute the actual job operation"""
        if not self.operation_callback:
            raise Exception("No operation callback set")
            
        try:
            # Execute the operation
            result = await self.operation_callback(
                user_id=job.user_id,
                username=job.username,
                product_type=job.product_type,
                product_name=job.product_name,
                original_prompt=job.original_prompt,
                image_bytes=job.image_bytes
            )
            
            job.result = result
            if result.get('success'):
                job.status = QueueJobStatus.COMPLETED
            else:
                job.status = QueueJobStatus.FAILED
                job.error = result.get('error', 'Operation failed')
                
        except Exception as e:
            job.status = QueueJobStatus.FAILED
            job.error = str(e)
            
            # Retry logic
            if job.retry_count < job.max_retries:
                job.retry_count += 1
                job.status = QueueJobStatus.PENDING
                await self.pending_queue.put(job.job_id)
                logger.info(f"Retrying job {job.job_id}, attempt {job.retry_count}")
            else:
                logger.error(f"Job {job.job_id} failed after {job.retry_count} retries")
                
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get comprehensive queue statistics"""
        total_jobs = len(self.jobs)
        pending_jobs = self.pending_queue.qsize()
        active_jobs = len(self.active_jobs)
        
        completed_jobs = sum(1 for job in self.jobs.values() 
                           if job.status == QueueJobStatus.COMPLETED)
        failed_jobs = sum(1 for job in self.jobs.values() 
                         if job.status == QueueJobStatus.FAILED)
        
        return {
            'total_jobs': total_jobs,
            'pending_jobs': pending_jobs,
            'active_jobs': active_jobs,
            'completed_jobs': completed_jobs,
            'failed_jobs': failed_jobs,
            'success_rate': (completed_jobs / max(total_jobs, 1)) * 100,
            'queue_running': self.running,
            'worker_count': len(self.workers)
        }
        
    async def cleanup_old_jobs(self, max_age_hours: int = 24):
        """Clean up old completed jobs"""
        cutoff_time = datetime.now() - asyncio.to_thread(
            lambda: datetime.timedelta(hours=max_age_hours)
        )
        
        to_remove = []
        for job_id, job in self.jobs.items():
            if (job.status in [QueueJobStatus.COMPLETED, QueueJobStatus.FAILED, QueueJobStatus.CANCELLED] 
                and job.completed_at and job.completed_at < cutoff_time):
                to_remove.append(job_id)
                
        for job_id in to_remove:
            del self.jobs[job_id]
            
        if to_remove:
            logger.info(f"Cleaned up {len(to_remove)} old button queue jobs")