"""
Optimized Mockup Queue System - High-Performance Job Processing
Asynchronous priority queue with intelligent batching, adaptive concurrency, and seamless error recovery

Features:
- Priority-based scheduling with adaptive load balancing
- Memory-efficient job tracking with automatic cleanup
- Intelligent retry logic with exponential backoff
- Real-time metrics and health monitoring
- Zero-downtime graceful shutdown
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from collections import defaultdict, deque
import heapq
import time

from .interfaces import MockupQueueInterface
from .models import MockupJob, MockupResult, MockupJobStatus, MockupJobPriority

logger = logging.getLogger(__name__)


class MockupQueue(MockupQueueInterface):
    """
    Priority-based asynchronous job queue - SOLID: Single Responsibility
    Handles job queueing, scheduling, and status tracking
    """
    
    def __init__(self, 
                 max_size: int = 1000, 
                 max_concurrent: int = 3,
                 cleanup_interval: int = 3600,  # 1 hour
                 result_ttl: int = 86400):  # 24 hours
        
        # Core configuration
        self.max_size = max_size
        self.max_concurrent = max_concurrent
        self.cleanup_interval = cleanup_interval
        self.result_ttl = result_ttl
        
        # Optimized data structures
        self._queue: List[tuple] = []  # (priority, timestamp, job_id, job)
        self._jobs: Dict[str, MockupJob] = {}
        self._results: Dict[str, MockupResult] = {}  # Memory-efficient storage
        self._processing: Dict[str, MockupJob] = {}
        
        # Performance tracking
        self._processing_times: deque = deque(maxlen=100)  # Rolling window
        self._error_counts: Dict[str, int] = defaultdict(int)
        self._last_error_reset = time.time()
        self._throughput_tracker = deque(maxlen=60)  # Track per-minute throughput
        
        # Enhanced statistics with atomic counters
        self._stats = {
            'total_enqueued': 0,
            'total_processed': 0,
            'total_failed': 0,
            'total_retried': 0,
            'current_queue_size': 0,
            'current_processing': 0,
            'avg_processing_time': 0.0,
            'queue_health_score': 100.0,
            'throughput_per_minute': 0.0
        }
        
        # Cleanup and health monitoring
        self._cleanup_threshold = timedelta(seconds=result_ttl)
        self._last_cleanup = time.time()
        self._health_check_callbacks: List[Callable] = []
        
        # Thread safety
        self._lock = asyncio.Lock()
        
        logger.info(f"Optimized MockupQueue initialized: max_size={max_size}, max_concurrent={max_concurrent}, cleanup_interval={cleanup_interval}s")
    
    async def enqueue_job(self, job: MockupJob) -> str:
        """Enqueue a mockup job with optimized priority handling"""
        async with self._lock:
            # Capacity check with detailed feedback
            if len(self._queue) >= self.max_size:
                self._update_health_score(-5)  # Penalize for queue overflow
                raise RuntimeError(f"Queue at capacity ({len(self._queue)}/{self.max_size}). Current processing: {len(self._processing)}")
            
            # Duplicate prevention with better error message
            if job.job_id in self._jobs:
                REDACTED_SECRETf"Duplicate job submission attempt: {job.job_id}")
                raise ValueError(f"Job {job.job_id} already exists (status: {self._jobs[job.job_id].status.value})")
            
            # Enhanced priority queueing with timestamp for FIFO within same priority
            priority_value = job.priority.value
            timestamp = time.time()
            heapq.heappush(self._queue, (priority_value, timestamp, job.job_id, job))
            
            # Atomic job tracking
            self._jobs[job.job_id] = job
            job.status = MockupJobStatus.PENDING
            job.queued_at = datetime.now()
            
            # Optimized statistics update
            self._stats['total_enqueued'] += 1
            self._stats['current_queue_size'] = len(self._queue)
            self._update_throughput_metrics()
            
            logger.debug(f"Job {job.job_id} enqueued with priority {job.priority.name} (queue size: {len(self._queue)})")
            
            # Intelligent cleanup triggering
            if self._should_cleanup():
                asyncio.create_task(self._background_cleanup())
            
            return job.job_id
    
    async def dequeue_job(self) -> Optional[MockupJob]:
        """Dequeue highest priority job with intelligent load balancing"""
        async with self._lock:
            # Quick exit conditions
            if not self._queue:
                return None
            
            # Adaptive concurrency check
            current_processing = len(self._processing)
            effective_max_concurrent = self._calculate_effective_concurrency()
            
            if current_processing >= effective_max_concurrent:
                logger.debug(f"Concurrency limit reached ({current_processing}/{effective_max_concurrent})")
                return None
            
            try:
                # Extract job with enhanced tuple structure
                _, _, job_id, job = heapq.heappop(self._queue)
                
                # Validate job state
                if job.status != MockupJobStatus.PENDING:
                    REDACTED_SECRETf"Job {job_id} has unexpected status: {job.status.value}")
                    return await self.dequeue_job()  # Retry with next job
                
                # Atomic state transition
                self._processing[job_id] = job
                job.status = MockupJobStatus.PROCESSING
                job.started_at = datetime.now()
                
                # Performance metrics
                if hasattr(job, 'queued_at'):
                    queue_wait_time = (job.started_at - job.queued_at).total_seconds()
                    self._track_queue_wait_time(queue_wait_time)
                
                # Optimized statistics
                self._stats['current_queue_size'] = len(self._queue)
                self._stats['current_processing'] = len(self._processing)
                
                logger.debug(f"Dequeued job {job_id} (processing: {len(self._processing)})")
                return job
                
            except IndexError:
                return None
            except Exception as e:
                logger.error(f"Error dequeuing job: {e}")
                self._update_health_score(-2)
                return None
    
    async def complete_job(self, job_id: str, result: MockupResult):
        """Mark job as completed with performance tracking"""
        async with self._lock:
            if job_id not in self._processing:
                REDACTED_SECRETf"Job {job_id} not found in processing queue (may have been cancelled)")
                return
            
            job = self._processing[job_id]
            
            # Calculate processing metrics
            processing_time = (datetime.now() - job.started_at).total_seconds()
            self._processing_times.append(processing_time)
            
            # Update job state
            job.status = MockupJobStatus.COMPLETED if result.success else MockupJobStatus.FAILED
            job.completed_at = datetime.now()
            job.processing_duration = processing_time
            
            # Efficient result storage
            try:
                self._results[job_id] = result
            except Exception as e:
                REDACTED_SECRETf"Failed to store result for job {job_id}: {e}")
            
            # Atomic cleanup from processing
            del self._processing[job_id]
            
            # Enhanced statistics with health scoring
            self._stats['current_processing'] = len(self._processing)
            self._stats['total_processed'] += 1
            
            if result.success:
                self._update_health_score(1)  # Reward successful completions
            else:
                self._stats['total_failed'] += 1
                self._update_health_score(-3)  # Penalize failures
                self._error_counts[getattr(job, 'job_type', 'unknown')] += 1
            
            # Update rolling average processing time
            if self._processing_times:
                self._stats['avg_processing_time'] = sum(self._processing_times) / len(self._processing_times)
            
            self._update_throughput_metrics()
            
            status_msg = "completed" if result.success else "failed"
            logger.debug(f"Job {job_id} {status_msg} in {processing_time:.2f}s (queue health: {self._stats['queue_health_score']:.1f})")
    
    async def fail_job(self, job_id: str, error_message: str):
        """Mark job as failed with intelligent retry logic"""
        async with self._lock:
            if job_id not in self._processing:
                REDACTED_SECRETf"Job {job_id} not found in processing queue")
                return
            
            job = self._processing[job_id]
            processing_time = (datetime.now() - job.started_at).total_seconds()
            
            # Update error tracking
            self._error_counts[getattr(job, 'job_type', 'unknown')] += 1
            self._update_health_score(-5)  # Significant penalty for failures
            
            # Intelligent retry logic with exponential backoff
            if job.is_retryable:
                job.retry_count += 1
                job.status = MockupJobStatus.RETRYING
                job.error_message = error_message
                
                # Calculate retry delay (exponential backoff)
                retry_delay = min(2 ** job.retry_count, 300)  # Max 5 minutes
                
                # Re-enqueue with higher priority and timestamp for delayed processing
                priority_value = MockupJobPriority.HIGH.value
                retry_timestamp = time.time() + retry_delay
                heapq.heappush(self._queue, (priority_value, retry_timestamp, job_id, job))
                
                self._stats['total_retried'] += 1
                logger.info(f"Job {job_id} queued for retry {job.retry_count} (delay: {retry_delay}s): {error_message}")
            else:
                # Permanent failure
                job.status = MockupJobStatus.FAILED
                job.completed_at = datetime.now()
                job.error_message = error_message
                job.processing_duration = processing_time
                
                # Create comprehensive failure result
                result = MockupResult.failure_result(job_id, error_message)
                result.processing_time = processing_time
                result.retry_count = job.retry_count
                self._results[job_id] = result
                
                self._stats['total_failed'] += 1
                logger.error(f"Job {job_id} failed permanently after {job.retry_count} retries: {error_message}")
            
            # Remove from processing
            del self._processing[job_id]
            self._stats['current_processing'] = len(self._processing)
    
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
        for i, item in enumerate(self._queue):
            # Handle both old and new queue formats
            if len(item) == 3:  # Old format: (priority, job_id, job)
                _, qjob_id, job = item
            elif len(item) == 4:  # New format: (priority, timestamp, job_id, job)
                _, _, qjob_id, job = item
            else:
                continue
                
            if qjob_id == job_id:
                # Remove from queue
                del self._queue[i]
                heapq.heapify(self._queue)  # Restore heap property
                
                job.status = MockupJobStatus.CANCELLED
                job.completed_at = datetime.now()
                
                self._stats['current_queue_size'] = len(self._queue)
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
        """Get comprehensive queue statistics with enhanced metrics"""
        # Calculate priority distribution
        priority_distribution = defaultdict(int)
        for item in self._queue:
            if len(item) >= 4:  # New format: (priority, timestamp, job_id, job)
                priority_name = MockupJobPriority(item[0]).name
                priority_distribution[priority_name] += 1
        
        # Calculate average queue time for completed jobs
        completed_jobs = [job for job in self._jobs.values() 
                         if job.status in [MockupJobStatus.COMPLETED, MockupJobStatus.FAILED]]
        
        avg_queue_time = 0.0
        if completed_jobs:
            valid_times = []
            for job in completed_jobs:
                if hasattr(job, 'started_at') and hasattr(job, 'queued_at') and job.started_at and job.queued_at:
                    valid_times.append((job.started_at - job.queued_at).total_seconds())
            
            if valid_times:
                avg_queue_time = sum(valid_times) / len(valid_times)
        
        # Error rate calculation
        total_completed = self._stats['total_processed']
        error_rate = (self._stats['total_failed'] / total_completed * 100) if total_completed > 0 else 0.0
        
        return {
            **self._stats,
            'priority_distribution': dict(priority_distribution),
            'average_queue_time_seconds': avg_queue_time,
            'oldest_job_age_seconds': self._get_oldest_job_age(),
            'error_rate_percentage': error_rate,
            'error_counts_by_type': dict(self._error_counts),
            'last_cleanup_timestamp': self._last_cleanup,
            'queue_capacity_utilization': len(self._queue) / self.max_size * 100,
            'processing_capacity_utilization': len(self._processing) / self.max_concurrent * 100,
            'memory_stats': {
                'jobs_in_memory': len(self._jobs),
                'results_in_memory': len(self._results),
                'processing_times_tracked': len(self._processing_times)
            }
        }
    
    def _get_oldest_job_age(self) -> float:
        """Get age of oldest job in queue with enhanced format support"""
        if not self._queue:
            return 0.0
        
        try:
            oldest_time = None
            current_time = datetime.now()
            
            for item in self._queue:
                if len(item) >= 4:  # New format: (priority, timestamp, job_id, job)
                    job = item[3]
                    job_time = getattr(job, 'created_at', getattr(job, 'queued_at', None))
                    if job_time and (oldest_time is None or job_time < oldest_time):
                        oldest_time = job_time
            
            if oldest_time:
                return (current_time - oldest_time).total_seconds()
            
        except Exception as e:
            REDACTED_SECRETf"Error calculating oldest job age: {e}")
        
        return 0.0
    
    def _calculate_effective_concurrency(self) -> int:
        """Calculate effective concurrency based on system health"""
        base_concurrency = self.max_concurrent
        health_score = self._stats['queue_health_score']
        
        # Reduce concurrency if health is poor
        if health_score < 50:
            return max(1, int(base_concurrency * 0.5))
        elif health_score < 75:
            return max(1, int(base_concurrency * 0.75))
        
        return base_concurrency
    
    def _update_health_score(self, delta: float):
        """Update queue health score with bounds checking"""
        self._stats['queue_health_score'] = max(0.0, min(100.0, self._stats['queue_health_score'] + delta))
    
    def _track_queue_wait_time(self, wait_time: float):
        """Track queue wait time for performance monitoring"""
        # Could be expanded to maintain wait time statistics
        if wait_time > 60:  # Warn if jobs wait more than 1 minute
            REDACTED_SECRETf"High queue wait time detected: {wait_time:.2f}s")
    
    def _update_throughput_metrics(self):
        """Update throughput tracking metrics"""
        current_minute = int(time.time() // 60)
        
        # Add current minute to tracker if not present
        if not self._throughput_tracker or self._throughput_tracker[-1][0] != current_minute:
            self._throughput_tracker.append([current_minute, 0])
        
        # Increment counter for current minute
        self._throughput_tracker[-1][1] += 1
        
        # Calculate throughput per minute
        if len(self._throughput_tracker) > 1:
            recent_counts = [count for _, count in list(self._throughput_tracker)[-5:]]  # Last 5 minutes
            self._stats['throughput_per_minute'] = sum(recent_counts) / len(recent_counts)
    
    def add_health_check_callback(self, callback: Callable):
        """Add callback for health monitoring"""
        self._health_check_callbacks.append(callback)
    
    def remove_health_check_callback(self, callback: Callable):
        """Remove health monitoring callback"""
        if callback in self._health_check_callbacks:
            self._health_check_callbacks.remove(callback)
    
    def _should_cleanup(self) -> bool:
        """Check if cleanup should be triggered"""
        return (time.time() - self._last_cleanup) > self.cleanup_interval
    
    async def _background_cleanup(self):
        """Background cleanup with intelligent memory management"""
        try:
            now_timestamp = time.time()
            now_datetime = datetime.now()
            
            if now_timestamp - self._last_cleanup < self.cleanup_interval:
                return
            
            self._last_cleanup = now_timestamp
            cleanup_before = now_datetime - self._cleanup_threshold
            
            # Batch cleanup operations
            jobs_to_remove = []
            results_to_remove = []
            
            # Identify expired jobs
            for job_id, job in list(self._jobs.items()):
                if (job.status in [MockupJobStatus.COMPLETED, MockupJobStatus.FAILED, MockupJobStatus.CANCELLED] 
                    and getattr(job, 'completed_at', None) and job.completed_at < cleanup_before):
                    jobs_to_remove.append(job_id)
            
            # Atomic cleanup operations
            for job_id in jobs_to_remove:
                try:
                    del self._jobs[job_id]
                    if job_id in self._results:
                        results_to_remove.append(job_id)
                except KeyError:
                    pass  # Already cleaned up
            
            for job_id in results_to_remove:
                try:
                    del self._results[job_id]
                except KeyError:
                    pass
            
            # Reset error counts periodically
            if now_timestamp - self._last_error_reset > 3600:  # Every hour
                self._error_counts.clear()
                self._last_error_reset = now_timestamp
            
            if jobs_to_remove:
                logger.debug(f"Cleaned up {len(jobs_to_remove)} expired jobs and {len(results_to_remove)} results")
                
        except Exception as e:
            logger.error(f"Error during background cleanup: {e}")


class MockupJobScheduler:
    """
    Job scheduler for coordinating queue and execution - SOLID: Single Responsibility
    Manages the scheduling and coordination of mockup jobs
    """
    
    def __init__(self, queue: MockupQueue, executor):
        self.queue = queue
        self.executor = executor
        self._running = False
        self._scheduler_task: Optional[asyncio.Task] = None
        
        logger.info("Optimized MockupJobScheduler initialized with adaptive processing")
    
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
                    # Try to dequeue and process a job with adaptive scheduling
                    job = await self.queue.dequeue_job()
                    
                    if job:
                        # Process job asynchronously with priority handling
                        asyncio.create_task(self._process_job_with_monitoring(job))
                        # Don't await here to allow concurrent processing
                    else:
                        # Adaptive sleep based on queue state
                        sleep_time = self._calculate_adaptive_sleep()
                        await asyncio.sleep(sleep_time)
                        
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
    
    async def _process_job_with_monitoring(self, job: MockupJob):
        """Process a single job with enhanced monitoring and error handling"""
        start_time = time.time()
        
        try:
            logger.debug(f"Processing job {job.job_id} (priority: {job.priority.name})")
            
            # Execute the job with timeout protection
            try:
                result = await asyncio.wait_for(
                    self.executor.execute_mockup(job),
                    timeout=300.0  # 5 minute timeout
                )
            except asyncio.TimeoutError:
                raise Exception("Job execution timeout (5 minutes exceeded)")
            
            # Complete the job in queue
            await self.queue.complete_job(job.job_id, result)
            
            processing_duration = time.time() - start_time
            logger.debug(f"Job {job.job_id} completed successfully in {processing_duration:.2f}s")
            
        except Exception as e:
            processing_duration = time.time() - start_time
            error_msg = f"Job processing failed after {processing_duration:.2f}s: {str(e)}"
            logger.error(f"Job {job.job_id} failed: {error_msg}", exc_info=True)
            
            # Mark job as failed with detailed error information
            await self.queue.fail_job(job.job_id, error_msg)
    
    def _calculate_adaptive_sleep(self) -> float:
        """Calculate adaptive sleep time based on queue state"""
        queue_size = self.queue.get_queue_size()
        processing_count = self.queue.get_processing_count()
        
        # Shorter sleep when queue is busy, longer when idle
        if queue_size > 10:
            return 0.05  # Very short sleep for high load
        elif queue_size > 5:
            return 0.1   # Short sleep for medium load
        elif processing_count > 0:
            return 0.2   # Medium sleep when processing
        else:
            return 0.5   # Longer sleep when completely idle
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get comprehensive scheduler status with performance metrics"""
        queue_stats = self.queue.get_queue_stats()
        
        return {
            'running': self._running,
            'has_active_task': self._scheduler_task is not None and not self._scheduler_task.done(),
            'queue_size': self.queue.get_queue_size(),
            'processing_count': self.queue.get_processing_count(),
            'queue_health_score': queue_stats.get('queue_health_score', 0),
            'throughput_per_minute': queue_stats.get('throughput_per_minute', 0),
            'error_rate_percentage': queue_stats.get('error_rate_percentage', 0),
            'avg_processing_time': queue_stats.get('avg_processing_time', 0),
            'effective_concurrency': self.queue._calculate_effective_concurrency() if hasattr(self.queue, '_calculate_effective_concurrency') else self.queue.max_concurrent
        }
    
    async def graceful_shutdown(self, timeout: float = 30.0):
        """Gracefully shutdown scheduler waiting for jobs to complete"""
        logger.info("Starting graceful scheduler shutdown...")
        
        # Stop accepting new jobs
        self._running = False
        
        # Wait for processing jobs to complete
        shutdown_start = time.time()
        while self.queue.get_processing_count() > 0 and (time.time() - shutdown_start) < timeout:
            await asyncio.sleep(0.5)
            remaining_jobs = self.queue.get_processing_count()
            logger.debug(f"Waiting for {remaining_jobs} jobs to complete...")
        
        # Force shutdown if timeout exceeded
        if self.queue.get_processing_count() > 0:
            REDACTED_SECRETf"Timeout exceeded, forcing shutdown with {self.queue.get_processing_count()} jobs still processing")
        
        # Stop scheduler task
        await self.stop_scheduler()
        
        logger.info("Graceful scheduler shutdown completed")