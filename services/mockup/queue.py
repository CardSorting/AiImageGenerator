"""
Mockup Queue System - SOLID Principle: Single Responsibility
Asynchronous job queue with priority handling and concurrency control
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict
import heapq

from .interfaces import MockupQueueInterface
from .models import MockupJob, MockupResult, MockupJobStatus, MockupJobPriority

logger = logging.getLogger(__name__)


class MockupJobQueue(MockupQueueInterface):
    """
    Priority-based asynchronous job queue - SOLID: Single Responsibility
    Handles job queueing, scheduling, and status tracking
    """
    
    def __init__(self, max_size: int = 1000, max_concurrent: int = 3):
        self.max_size = max_size
        self.max_concurrent = max_concurrent
        
        # Priority queue (heapq) - lower priority number = higher priority
        self._queue: List[tuple] = []  # (priority, job_id, job)
        self._jobs: Dict[str, MockupJob] = {}
        self._results: Dict[str, MockupResult] = {}
        self._processing: Dict[str, MockupJob] = {}
        
        # Statistics
        self._queue_stats = {
            'total_enqueued': 0,
            'total_processed': 0,
            'total_failed': 0,
            'current_queue_size': 0,
            'current_processing': 0
        }
        
        # Cleanup tracking
        self._cleanup_threshold = timedelta(hours=24)
        self._last_cleanup = datetime.utcnow()
        
        logger.info(f"MockupJobQueue initialized (max_size: {max_size}, max_concurrent: {max_concurrent})")
    
    async def enqueue_job(self, job: MockupJob) -> str:
        """Enqueue a mockup job"""
        if len(self._queue) >= self.max_size:
            raise RuntimeError(f"Queue is full (max size: {self.max_size})")
        
        if job.job_id in self._jobs:
            raise ValueError(f"Job {job.job_id} already exists in queue")
        
        # Add to queue with priority
        priority_value = job.priority.value
        heapq.heappush(self._queue, (priority_value, job.job_id, job))
        
        # Track job
        self._jobs[job.job_id] = job
        job.status = MockupJobStatus.PENDING
        
        # Update stats
        self._queue_stats['total_enqueued'] += 1
        self._queue_stats['current_queue_size'] = len(self._queue)
        
        logger.info(f"Job {job.job_id} enqueued with priority {job.priority.name}")
        
        # Trigger cleanup if needed
        await self._cleanup_if_needed()
        
        return job.job_id
    
    async def dequeue_job(self) -> Optional[MockupJob]:
        """Dequeue highest priority job"""
        if not self._queue:
            return None
        
        if len(self._processing) >= self.max_concurrent:
            logger.debug(f"Max concurrent jobs reached ({self.max_concurrent})")
            return None
        
        try:
            # Get highest priority job
            priority_value, job_id, job = heapq.heappop(self._queue)
            
            # Move to processing
            self._processing[job_id] = job
            job.status = MockupJobStatus.PROCESSING
            job.started_at = datetime.utcnow()
            
            # Update stats
            self._queue_stats['current_queue_size'] = len(self._queue)
            self._queue_stats['current_processing'] = len(self._processing)
            
            logger.info(f"Dequeued job {job_id} for processing")
            return job
            
        except IndexError:
            return None
    
    async def complete_job(self, job_id: str, result: MockupResult):
        """Mark job as completed and store result"""
        if job_id not in self._processing:
            REDACTED_SECRETf"Job {job_id} not found in processing queue")
            return
        
        job = self._processing[job_id]
        job.status = MockupJobStatus.COMPLETED if result.success else MockupJobStatus.FAILED
        job.completed_at = datetime.utcnow()
        
        # Store result
        self._results[job_id] = result
        
        # Remove from processing
        del self._processing[job_id]
        
        # Update stats
        self._queue_stats['current_processing'] = len(self._processing)
        self._queue_stats['total_processed'] += 1
        if not result.success:
            self._queue_stats['total_failed'] += 1
        
        logger.info(f"Job {job_id} completed with status: {job.status.name}")
    
    async def fail_job(self, job_id: str, error_message: str):
        """Mark job as failed"""
        if job_id not in self._processing:
            REDACTED_SECRETf"Job {job_id} not found in processing queue")
            return
        
        job = self._processing[job_id]
        job.status = MockupJobStatus.FAILED
        job.completed_at = datetime.utcnow()
        job.error_message = error_message
        
        # Check if job can be retried
        if job.is_retryable:
            job.retry_count += 1
            job.status = MockupJobStatus.RETRYING
            
            # Re-enqueue for retry
            priority_value = MockupJobPriority.HIGH.value  # Retry with high priority
            heapq.heappush(self._queue, (priority_value, job_id, job))
            
            logger.info(f"Job {job_id} queued for retry (attempt {job.retry_count})")
        else:
            # Create failure result
            result = MockupResult.failure_result(job_id, error_message)
            self._results[job_id] = result
            
            logger.info(f"Job {job_id} failed permanently: {error_message}")
        
        # Remove from processing
        del self._processing[job_id]
        self._queue_stats['current_processing'] = len(self._processing)
    
    async def get_job_status(self, job_id: str) -> REDACTED_SECRET:
        """Get job status"""
        if job_id in self._jobs:
            return self._jobs[job_id].status.value
        return None
    
    async def get_job_result(self, job_id: str) -> Optional[MockupResult]:
        """Get job result if available"""
        return self._results.get(job_id)
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        # Check if job is in queue
        for i, (priority, qjob_id, job) in enumerate(self._queue):
            if qjob_id == job_id:
                # Remove from queue
                del self._queue[i]
                heapq.heapify(self._queue)  # Restore heap property
                
                job.status = MockupJobStatus.CANCELLED
                job.completed_at = datetime.utcnow()
                
                self._queue_stats['current_queue_size'] = len(self._queue)
                logger.info(f"Cancelled queued job {job_id}")
                return True
        
        # Check if job is processing (can't cancel processing jobs easily)
        if job_id in self._processing:
            job = self._processing[job_id]
            job.status = MockupJobStatus.CANCELLED
            REDACTED_SECRETf"Job {job_id} is processing and cannot be cancelled immediately")
            return False
        
        REDACTED_SECRETf"Job {job_id} not found for cancellation")
        return False
    
    def get_queue_size(self) -> int:
        """Get current queue size"""
        return len(self._queue)
    
    def get_processing_count(self) -> int:
        """Get number of jobs currently processing"""
        return len(self._processing)
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get comprehensive queue statistics"""
        # Calculate priority distribution
        priority_distribution = defaultdict(int)
        for priority, _, _ in self._queue:
            priority_name = MockupJobPriority(priority).name
            priority_distribution[priority_name] += 1
        
        # Calculate average queue time for completed jobs
        completed_jobs = [job for job in self._jobs.values() 
                         if job.status in [MockupJobStatus.COMPLETED, MockupJobStatus.FAILED]]
        
        avg_queue_time = 0.0
        if completed_jobs:
            total_time = sum((job.started_at - job.created_at).total_seconds() 
                           for job in completed_jobs if job.started_at)
            avg_queue_time = total_time / len(completed_jobs)
        
        return {
            **self._queue_stats,
            'priority_distribution': dict(priority_distribution),
            'average_queue_time_seconds': avg_queue_time,
            'oldest_job_age_seconds': self._get_oldest_job_age(),
            'last_cleanup': self._last_cleanup.isoformat()
        }
    
    def _get_oldest_job_age(self) -> float:
        """Get age of oldest job in queue"""
        if not self._queue:
            return 0.0
        
        oldest_time = min(job.created_at for _, _, job in self._queue)
        return (datetime.utcnow() - oldest_time).total_seconds()
    
    async def _cleanup_if_needed(self):
        """Cleanup old completed jobs if needed"""
        now = datetime.utcnow()
        if now - self._last_cleanup < timedelta(hours=1):  # Cleanup max once per hour
            return
        
        self._last_cleanup = now
        cleanup_before = now - self._cleanup_threshold
        
        # Cleanup old jobs and results
        jobs_to_remove = []
        results_to_remove = []
        
        for job_id, job in self._jobs.items():
            if (job.status in [MockupJobStatus.COMPLETED, MockupJobStatus.FAILED, MockupJobStatus.CANCELLED] 
                and job.completed_at and job.completed_at < cleanup_before):
                jobs_to_remove.append(job_id)
        
        for job_id in jobs_to_remove:
            del self._jobs[job_id]
            if job_id in self._results:
                results_to_remove.append(job_id)
        
        for job_id in results_to_remove:
            del self._results[job_id]
        
        if jobs_to_remove:
            logger.info(f"Cleaned up {len(jobs_to_remove)} old jobs")


class MockupJobScheduler:
    """
    Job scheduler for coordinating queue and execution - SOLID: Single Responsibility
    Manages the scheduling and coordination of mockup jobs
    """
    
    def __init__(self, queue: MockupJobQueue, executor):
        self.queue = queue
        self.executor = executor
        self._running = False
        self._scheduler_task: Optional[asyncio.Task] = None
        
        logger.info("MockupJobScheduler initialized")
    
    async def start_scheduler(self):
        """Start the job scheduler"""
        if self._running:
            REDACTED_SECRET"Scheduler is already running")
            return
        
        self._running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())
        logger.info("Job scheduler started")
    
    async def stop_scheduler(self):
        """Stop the job scheduler"""
        if not self._running:
            return
        
        self._running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Job scheduler stopped")
    
    async def _scheduler_loop(self):
        """Main scheduler loop"""
        logger.info("Scheduler loop started")
        
        try:
            while self._running:
                try:
                    # Try to dequeue and process a job
                    job = await self.queue.dequeue_job()
                    
                    if job:
                        # Process job asynchronously
                        asyncio.create_task(self._process_job(job))
                    else:
                        # No jobs available, wait a bit
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    logger.error(f"Error in scheduler loop: {e}", exc_info=True)
                    await asyncio.sleep(1)  # Wait before retrying
                    
        except asyncio.CancelledError:
            logger.info("Scheduler loop cancelled")
            raise
        except Exception as e:
            logger.error(f"Fatal error in scheduler loop: {e}", exc_info=True)
        finally:
            logger.info("Scheduler loop ended")
    
    async def _process_job(self, job: MockupJob):
        """Process a single job"""
        try:
            logger.info(f"Processing job {job.job_id}")
            
            # Execute the job
            result = await self.executor.execute_mockup(job)
            
            # Complete the job in queue
            await self.queue.complete_job(job.job_id, result)
            
        except Exception as e:
            error_msg = f"Job processing failed: {str(e)}"
            logger.error(f"Job {job.job_id} processing failed: {error_msg}", exc_info=True)
            
            # Mark job as failed
            await self.queue.fail_job(job.job_id, error_msg)
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get scheduler status"""
        return {
            'running': self._running,
            'has_active_task': self._scheduler_task is not None and not self._scheduler_task.done(),
            'queue_size': self.queue.get_queue_size(),
            'processing_count': self.queue.get_processing_count()
        }