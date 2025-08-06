"""
Enhanced Mockup Queue System with Batch Processing and Collision Prevention
Prevents API flooding and manages concurrent requests efficiently
Now integrated with Job Flow Controller to prevent queue loops
"""

import asyncio
import logging
import time
import hashlib
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum

from .job_flow_controller import get_job_flow_controller, JobType

logger = logging.getLogger(__name__)


class BatchJobStatus(Enum):
    """Status of batch jobs"""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BatchJobPriority(Enum):
    """Priority levels for batch jobs"""
    LOW = 3
    NORMAL = 2
    HIGH = 1
    URGENT = 0


@dataclass
class MockupRequest:
    """Individual mockup request within a batch"""
    request_id: str
    user_id: int
    user_name: str
    product_category: str
    base_image_bytes: bytes
    original_prompt: str
    aspect_ratio: str = "1:1"
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def get_request_hash(self) -> str:
        """Generate hash for deduplication"""
        content = f"{self.user_id}_{self.product_category}_{hashlib.md5(self.base_image_bytes).hexdigest()}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


@dataclass
class BatchJob:
    """Batch of mockup requests to process together"""
    batch_id: str
    user_id: int
    requests: List[MockupRequest]
    priority: BatchJobPriority = BatchJobPriority.NORMAL
    status: BatchJobStatus = BatchJobStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 2
    results: Dict[str, Any] = field(default_factory=dict)
    errors: Dict[str, str] = field(default_factory=dict)
    
    def get_batch_size(self) -> int:
        """Get number of requests in batch"""
        return len(self.requests)
    
    def is_retryable(self) -> bool:
        """Check if batch can be retried"""
        return self.retry_count < self.max_retries


class EnhancedMockupQueue:
    """
    Enhanced queue system with batch processing and collision prevention
    Prevents API flooding by intelligently batching and rate limiting requests
    """
    
    def __init__(self, 
                 max_concurrent_batches: int = 2,
                 max_requests_per_batch: int = 5,
                 max_queue_size: int = 100,
                 api_rate_limit_per_minute: int = 30,
                 batch_timeout_seconds: int = 5):
        
        self.max_concurrent_batches = max_concurrent_batches
        self.max_requests_per_batch = max_requests_per_batch
        self.max_queue_size = max_queue_size
        self.api_rate_limit_per_minute = api_rate_limit_per_minute
        self.batch_timeout_seconds = batch_timeout_seconds
        
        # Queue management
        self._pending_requests: Dict[int, List[MockupRequest]] = defaultdict(list)  # user_id -> requests
        self._batch_queue: deque = deque()  # Priority queue of BatchJob objects
        self._processing_batches: Dict[str, BatchJob] = {}
        self._completed_batches: Dict[str, BatchJob] = {}
        
        # Collision prevention
        self._active_request_hashes: Set[str] = set()
        self._user_processing_lock: Dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
        
        # Rate limiting
        self._api_request_times: deque = deque()  # Track API request timestamps
        self._last_batch_creation = datetime.utcnow()
        
        # Worker management
        self._workers: List[asyncio.Task] = []
        self._batch_creator_task: Optional[asyncio.Task] = None
        self._cleanup_task: Optional[asyncio.Task] = None
        self._health_monitor_task: Optional[asyncio.Task] = None
        self._running = False
        
        # Enhanced worker coordination
        self._worker_states: Dict[str, Dict[str, Any]] = {}  # worker_id -> state info
        self._job_assignment_lock = asyncio.Lock()  # Atomic job assignment
        self._worker_heartbeats: Dict[str, datetime] = {}  # Track worker health
        self._failed_workers: Set[str] = set()  # Track failed workers
        self._job_progress: Dict[str, Dict[str, Any]] = {}  # Track job progress
        
        # Cleanup configuration
        self.max_completed_batches = 50  # Keep max 50 completed batches in memory
        self.completed_batch_ttl_hours = 2  # Remove completed batches after 2 hours
        
        # Statistics
        self._stats = {
            'total_requests_received': 0,
            'total_batches_created': 0,
            'total_batches_processed': 0,
            'total_requests_completed': 0,
            'total_requests_failed': 0,
            'duplicate_requests_rejected': 0,
            'api_requests_made': 0,
            'average_batch_size': 0.0,
            'average_processing_time': 0.0
        }
        
        logger.info(f"Enhanced mockup queue initialized: max_concurrent={max_concurrent_batches}, "
                   f"batch_size={max_requests_per_batch}, rate_limit={api_rate_limit_per_minute}/min")
    
    async def start_queue_system(self):
        """Start the queue processing system"""
        if self._running:
            REDACTED_SECRET"Queue system already running")
            return
        
        self._running = True
        
        # Start batch creator
        self._batch_creator_task = asyncio.create_task(self._batch_creator_loop())
        
        # Start cleanup task
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        
        # Start health monitor
        self._health_monitor_task = asyncio.create_task(self._health_monitor_loop())
        
        # Start worker tasks with enhanced coordination
        for i in range(self.max_concurrent_batches):
            worker_id = f"worker_{i}"
            worker = asyncio.create_task(self._enhanced_worker_loop(worker_id))
            self._workers.append(worker)
            
            # Initialize worker state
            self._worker_states[worker_id] = {
                'status': 'idle',
                'current_job': None,
                'jobs_completed': 0,
                'jobs_failed': 0,
                'last_activity': datetime.utcnow(),
                'avg_processing_time': 0.0
            }
            self._worker_heartbeats[worker_id] = datetime.utcnow()
        
        logger.info(f"Enhanced queue system started with {self.max_concurrent_batches} workers, health monitor, and cleanup task")
    
    async def stop_queue_system(self):
        """Stop the queue processing system"""
        if not self._running:
            return
        
        self._running = False
        
        # Cancel batch creator
        if self._batch_creator_task:
            self._batch_creator_task.cancel()
            try:
                await self._batch_creator_task
            except asyncio.CancelledError:
                pass
        
        # Cancel cleanup task
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        # Cancel health monitor task
        if self._health_monitor_task:
            self._health_monitor_task.cancel()
            try:
                await self._health_monitor_task
            except asyncio.CancelledError:
                pass
        
        # Cancel workers
        for worker in self._workers:
            worker.cancel()
        
        # Wait for workers to finish
        if self._workers:
            await asyncio.gather(*self._workers, return_exceptions=True)
        
        self._workers.clear()
        logger.info("Queue system stopped")
    
    async def submit_mockup_request(self, 
                                  user_id: int,
                                  user_name: str,
                                  product_category: str,
                                  base_image_bytes: bytes,
                                  original_prompt: str,
                                  aspect_ratio: str = "1:1",
                                  priority: BatchJobPriority = BatchJobPriority.NORMAL) -> str:
        """
        Submit a mockup request to the queue with loop prevention
        
        Returns:
            request_id: Unique identifier for tracking the request
        """
        # Check with job flow controller first to prevent loops
        flow_controller = get_job_flow_controller()
        can_process, reason = flow_controller.can_process_job(
            base_image_bytes, user_id, JobType.MOCKUP_GENERATION,
            context={'product_category': product_category, 'aspect_ratio': aspect_ratio}
        )
        
        if not can_process:
            REDACTED_SECRETf"Mockup request blocked by flow controller: {reason}")
            raise ValueError(f"Cannot process mockup request: {reason}")
        
        if not self._running:
            await self.start_queue_system()
        
        # Create request
        request_id = f"{user_id}_{product_category}_{int(time.time() * 1000)}"
        request = MockupRequest(
            request_id=request_id,
            user_id=user_id,
            user_name=user_name,
            product_category=product_category,
            base_image_bytes=base_image_bytes,
            original_prompt=original_prompt,
            aspect_ratio=aspect_ratio
        )
        
        # Check for duplicates
        request_hash = request.get_request_hash()
        if request_hash in self._active_request_hashes:
            self._stats['duplicate_requests_rejected'] += 1
            REDACTED_SECRETf"Duplicate request rejected: {request_id}")
            raise ValueError(f"Duplicate request for user {user_id}, product {product_category}")
        
        # Check queue capacity
        total_pending = sum(len(reqs) for reqs in self._pending_requests.values())
        if total_pending >= self.max_queue_size:
            raise RuntimeError(f"Queue is full (max size: {self.max_queue_size})")
        
        # Add to pending requests
        async with self._user_processing_lock[user_id]:
            self._pending_requests[user_id].append(request)
            self._active_request_hashes.add(request_hash)
        
        self._stats['total_requests_received'] += 1
        logger.info(f"Submitted mockup request: {request_id} for user {user_id}")
        
        return request_id
    
    async def get_request_status(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific request"""
        # Check pending requests
        for user_id, requests in self._pending_requests.items():
            for request in requests:
                if request.request_id == request_id:
                    return {
                        'status': 'pending',
                        'queued_at': request.created_at.isoformat(),
                        'estimated_wait_time': self._estimate_wait_time()
                    }
        
        # Check processing batches
        for batch in self._processing_batches.values():
            for request in batch.requests:
                if request.request_id == request_id:
                    return {
                        'status': 'processing',
                        'batch_id': batch.batch_id,
                        'started_at': batch.started_at.isoformat() if batch.started_at else None,
                        'progress': len(batch.results) / len(batch.requests) * 100
                    }
        
        # Check completed batches
        for batch in self._completed_batches.values():
            for request in batch.requests:
                if request.request_id == request_id:
                    result = batch.results.get(request_id)
                    error = batch.errors.get(request_id)
                    
                    return {
                        'status': 'completed' if result else 'failed',
                        'batch_id': batch.batch_id,
                        'completed_at': batch.completed_at.isoformat() if batch.completed_at else None,
                        'result': result,
                        'error': error
                    }
        
        return None
    
    async def get_request_result(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get result of a completed request"""
        for batch in self._completed_batches.values():
            if request_id in batch.results:
                return batch.results[request_id]
        return None
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get comprehensive queue statistics with enhanced worker coordination metrics"""
        total_pending = sum(len(reqs) for reqs in self._pending_requests.values())
        
        # Calculate average batch size
        if self._stats['total_batches_created'] > 0:
            self._stats['average_batch_size'] = (
                self._stats['total_requests_completed'] / self._stats['total_batches_created']
            )
        
        # Enhanced worker coordination metrics
        worker_stats = {}
        total_jobs_completed = 0
        total_jobs_failed = 0
        active_workers = 0
        idle_workers = 0
        processing_workers = 0
        
        for worker_id, state in self._worker_states.items():
            worker_stats[worker_id] = {
                'status': state.get('status', 'unknown'),
                'current_job': state.get('current_job'),
                'jobs_completed': state.get('jobs_completed', 0),
                'jobs_failed': state.get('jobs_failed', 0),
                'avg_processing_time': state.get('avg_processing_time', 0.0),
                'last_activity': state.get('last_activity')
            }
            
            total_jobs_completed += state.get('jobs_completed', 0)
            total_jobs_failed += state.get('jobs_failed', 0)
            
            status = state.get('status', 'unknown')
            if status == 'idle':
                idle_workers += 1
                active_workers += 1
            elif status == 'processing':
                processing_workers += 1
                active_workers += 1
            elif status in ['error', 'recovering']:
                # Not counting as active
                pass
        
        # Health monitoring metrics
        now = datetime.utcnow()
        heartbeat_stats = {}
        unresponsive_workers = 0
        
        for worker_id, last_heartbeat in self._worker_heartbeats.items():
            time_since_heartbeat = (now - last_heartbeat).total_seconds()
            heartbeat_stats[worker_id] = {
                'last_heartbeat': last_heartbeat,
                'seconds_since_heartbeat': time_since_heartbeat,
                'responsive': time_since_heartbeat < 60
            }
            
            if time_since_heartbeat >= 60:
                unresponsive_workers += 1
        
        return {
            **self._stats,
            'current_pending_requests': total_pending,
            'current_batch_queue_size': len(self._batch_queue),
            'current_processing_batches': len(self._processing_batches),
            'completed_batches_cached': len(self._completed_batches),
            'active_request_hashes': len(self._active_request_hashes),
            'users_with_pending_requests': len(self._pending_requests),
            'system_running': self._running,
            'api_requests_last_minute': self._count_recent_api_requests(),
            
            # Enhanced worker coordination metrics
            'worker_coordination': {
                'total_workers': len(self._worker_states),
                'active_workers': active_workers,
                'idle_workers': idle_workers,
                'processing_workers': processing_workers,
                'failed_workers': len(self._failed_workers),
                'unresponsive_workers': unresponsive_workers,
                'total_jobs_completed_by_workers': total_jobs_completed,
                'total_jobs_failed_by_workers': total_jobs_failed,
                'worker_details': worker_stats,
                'heartbeat_status': heartbeat_stats,
                'active_job_progress': dict(self._job_progress),
                'health_monitor_running': self._health_monitor_task is not None and not self._health_monitor_task.done()
            }
        }
    
    async def _batch_creator_loop(self):
        """Main loop for creating batches from pending requests"""
        logger.info("Batch creator loop started")
        
        try:
            while self._running:
                try:
                    await self._create_batches_if_needed()
                    await asyncio.sleep(0.5)  # Check every 500ms
                    
                except Exception as e:
                    logger.error(f"Error in batch creator loop: {e}", exc_info=True)
                    await asyncio.sleep(1)
                    
        except asyncio.CancelledError:
            logger.info("Batch creator loop cancelled")
            raise
        except Exception as e:
            logger.error(f"Fatal error in batch creator loop: {e}", exc_info=True)
        finally:
            logger.info("Batch creator loop ended")
    
    async def _cleanup_loop(self):
        """Main loop for cleaning up old completed batches to prevent memory leaks"""
        logger.info("Cleanup loop started")
        
        try:
            while self._running:
                try:
                    await self._cleanup_old_batches()
                    # Run cleanup every 10 minutes
                    await asyncio.sleep(600)
                    
                except Exception as e:
                    logger.error(f"Error in cleanup loop: {e}", exc_info=True)
                    await asyncio.sleep(60)  # Wait 1 minute on error
                    
        except asyncio.CancelledError:
            logger.info("Cleanup loop cancelled")
            raise
        except Exception as e:
            logger.error(f"Fatal error in cleanup loop: {e}", exc_info=True)
        finally:
            logger.info("Cleanup loop ended")
    
    async def _cleanup_old_batches(self):
        """Clean up old completed batches to prevent memory leaks"""
        now = datetime.utcnow()
        ttl_delta = timedelta(hours=self.completed_batch_ttl_hours)
        
        # Track initial state
        initial_count = len(self._completed_batches)
        
        # Find batches to remove
        batches_to_remove = []
        
        for batch_id, batch in self._completed_batches.items():
            # Remove batches older than TTL
            if batch.completed_at and (now - batch.completed_at) > ttl_delta:
                batches_to_remove.append(batch_id)
        
        # If we're over the max limit, remove oldest batches regardless of TTL
        if len(self._completed_batches) > self.max_completed_batches:
            # Sort by completion time and remove oldest
            sorted_batches = sorted(
                self._completed_batches.items(),
                key=lambda x: x[1].completed_at or datetime.min
            )
            
            excess_count = len(self._completed_batches) - self.max_completed_batches
            for i in range(excess_count):
                batch_id = sorted_batches[i][0]
                if batch_id not in batches_to_remove:
                    batches_to_remove.append(batch_id)
        
        # Remove the batches
        for batch_id in batches_to_remove:
            del self._completed_batches[batch_id]
        
        # Log cleanup results
        if batches_to_remove:
            logger.info(f"Cleaned up {len(batches_to_remove)} old completed batches "
                       f"(was {initial_count}, now {len(self._completed_batches)})")
        
        # Also clean up old API request timestamps for rate limiting
        cutoff_time = time.time() - 300  # Keep 5 minutes of history
        while self._api_request_times and self._api_request_times[0] < cutoff_time:
            self._api_request_times.popleft()
    
    async def _create_batches_if_needed(self):
        """Create batches from pending requests when appropriate"""
        now = datetime.utcnow()
        
        # Check if we should create batches
        total_pending = sum(len(reqs) for reqs in self._pending_requests.values())
        should_create = (
            total_pending > 0 and  # Have pending requests
            len(self._batch_queue) < 5 and  # Don't over-queue
            (
                (now - self._last_batch_creation).total_seconds() >= self.batch_timeout_seconds or
                total_pending >= self.max_requests_per_batch  # Create batch when enough requests
            )
        )
        
        if not should_create:
            return
        
        # Collect requests for batching
        batches_to_create = []
        
        for user_id, requests in list(self._pending_requests.items()):
            if not requests:
                continue
            
            # Check rate limits
            if not self._can_make_api_request():
                logger.debug("Rate limit reached, delaying batch creation")
                break
            
            # Create batch for this user
            batch_requests = requests[:self.max_requests_per_batch]
            
            if batch_requests:
                batch_id = f"batch_{user_id}_{int(time.time() * 1000)}"
                batch = BatchJob(
                    batch_id=batch_id,
                    user_id=user_id,
                    requests=batch_requests,
                    priority=BatchJobPriority.NORMAL
                )
                
                batches_to_create.append(batch)
                
                # Remove batched requests from pending
                self._pending_requests[user_id] = requests[self.max_requests_per_batch:]
                if not self._pending_requests[user_id]:
                    del self._pending_requests[user_id]
        
        # Add batches to queue
        for batch in batches_to_create:
            self._batch_queue.append(batch)
            self._stats['total_batches_created'] += 1
            logger.info(f"Created batch {batch.batch_id} with {batch.get_batch_size()} requests")
        
        if batches_to_create:
            self._last_batch_creation = now
    
    async def _worker_loop(self, worker_id: str):
        """Worker loop for processing batches"""
        logger.info(f"Worker {worker_id} started")
        
        try:
            while self._running:
                try:
                    # Get next batch
                    batch = await self._get_next_batch()
                    
                    if batch:
                        await self._process_batch(batch, worker_id)
                    else:
                        # No work available, wait a bit
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    logger.error(f"Error in worker {worker_id}: {e}", exc_info=True)
                    await asyncio.sleep(1)
                    
        except asyncio.CancelledError:
            logger.info(f"Worker {worker_id} cancelled")
            raise
        except Exception as e:
            logger.error(f"Fatal error in worker {worker_id}: {e}", exc_info=True)
        finally:
            logger.info(f"Worker {worker_id} ended")
    
    async def _enhanced_worker_loop(self, worker_id: str):
        """Enhanced worker loop with better coordination and health tracking"""
        logger.info(f"Enhanced worker {worker_id} started")
        
        try:
            while self._running:
                try:
                    # Update heartbeat
                    self._worker_heartbeats[worker_id] = datetime.utcnow()
                    
                    # Get next batch with atomic coordination
                    batch = await self._get_next_batch_with_coordination(worker_id)
                    
                    if batch:
                        # Update worker state
                        self._worker_states[worker_id]['status'] = 'processing'
                        self._worker_states[worker_id]['current_job'] = batch.batch_id
                        self._worker_states[worker_id]['last_activity'] = datetime.utcnow()
                        
                        # Process batch with enhanced error handling
                        await self._process_batch_with_coordination(batch, worker_id)
                        
                        # Update worker stats
                        self._worker_states[worker_id]['jobs_completed'] += 1
                        self._worker_states[worker_id]['status'] = 'idle'
                        self._worker_states[worker_id]['current_job'] = None
                        
                    else:
                        # No work available, wait briefly
                        self._worker_states[worker_id]['status'] = 'idle'
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    # Enhanced error handling with recovery
                    self._worker_states[worker_id]['jobs_failed'] += 1
                    self._worker_states[worker_id]['status'] = 'error'
                    logger.error(f"Error in enhanced worker {worker_id}: {e}", exc_info=True)
                    
                    # Attempt recovery
                    await self._handle_worker_error(worker_id, e)
                    await asyncio.sleep(1)
                    
        except asyncio.CancelledError:
            logger.info(f"Enhanced worker {worker_id} cancelled")
            raise
        except Exception as e:
            logger.error(f"Fatal error in enhanced worker {worker_id}: {e}", exc_info=True)
            self._failed_workers.add(worker_id)
        finally:
            self._worker_states[worker_id]['status'] = 'stopped'
            logger.info(f"Enhanced worker {worker_id} ended")
    
    async def _health_monitor_loop(self):
        """Monitor worker health and handle recovery"""
        logger.info("Health monitor started")
        
        try:
            while self._running:
                now = datetime.utcnow()
                
                # Check worker heartbeats
                for worker_id, last_heartbeat in list(self._worker_heartbeats.items()):
                    time_since_heartbeat = (now - last_heartbeat).total_seconds()
                    
                    if time_since_heartbeat > 60:  # Worker unresponsive for 1 minute
                        REDACTED_SECRETf"Worker {worker_id} appears unresponsive (last heartbeat: {time_since_heartbeat:.1f}s ago)")
                        await self._handle_unresponsive_worker(worker_id)
                
                # Check for stuck jobs
                for batch_id, batch in list(self._processing_batches.items()):
                    if batch.started_at:
                        processing_time = (now - batch.started_at).total_seconds()
                        if processing_time > 300:  # Job running for more than 5 minutes
                            REDACTED_SECRETf"Batch {batch_id} has been processing for {processing_time:.1f}s - checking for issues")
                            await self._handle_stuck_job(batch)
                
                # Health check interval
                await asyncio.sleep(30)
                
        except asyncio.CancelledError:
            logger.info("Health monitor cancelled")
            raise
        except Exception as e:
            logger.error(f"Error in health monitor: {e}", exc_info=True)
        finally:
            logger.info("Health monitor ended")
    
    async def _get_next_batch_with_coordination(self, worker_id: str) -> Optional[BatchJob]:
        """Get next batch with atomic coordination and load balancing"""
        async with self._job_assignment_lock:
            if not self._batch_queue or len(self._processing_batches) >= self.max_concurrent_batches:
                return None
            
            # Get highest priority batch
            batch = self._batch_queue.popleft()
            batch.status = BatchJobStatus.PROCESSING
            batch.started_at = datetime.utcnow()
            
            # Assign to this worker
            self._processing_batches[batch.batch_id] = batch
            
            # Track job assignment
            self._job_progress[batch.batch_id] = {
                'worker_id': worker_id,
                'started_at': datetime.utcnow(),
                'requests_total': len(batch.requests),
                'requests_completed': 0,
                'requests_failed': 0
            }
            
            logger.info(f"Assigned batch {batch.batch_id} to worker {worker_id}")
            return batch
    
    async def _process_batch_with_coordination(self, batch: BatchJob, worker_id: str):
        """Process batch with enhanced coordination and progress tracking"""
        start_time = time.time()
        
        try:
            # Update job progress
            if batch.batch_id in self._job_progress:
                self._job_progress[batch.batch_id]['status'] = 'processing'
            
            # Process each request in the batch
            for i, request in enumerate(batch.requests):
                try:
                    # Process individual mockup request
                    result = await self._process_single_mockup_request(request)
                    batch.results[request.request_id] = result
                    
                    # Update progress
                    if batch.batch_id in self._job_progress:
                        self._job_progress[batch.batch_id]['requests_completed'] += 1
                    
                    logger.debug(f"Worker {worker_id} completed request {i+1}/{len(batch.requests)} in batch {batch.batch_id}")
                    
                except Exception as e:
                    logger.error(f"Failed to process request {request.request_id} in batch {batch.batch_id}: {e}")
                    batch.errors[request.request_id] = str(e)
                    
                    # Update progress
                    if batch.batch_id in self._job_progress:
                        self._job_progress[batch.batch_id]['requests_failed'] += 1
            
            # Mark batch as completed
            batch.status = BatchJobStatus.COMPLETED
            batch.completed_at = datetime.utcnow()
            
            # Update statistics
            processing_time = time.time() - start_time
            self._stats['total_batches_processed'] += 1
            self._stats['total_requests_completed'] += len([r for r in batch.results.values() if r.get('success', False)])
            self._stats['total_requests_failed'] += len(batch.errors)
            
            # Update worker average processing time
            worker_state = self._worker_states[worker_id]
            jobs_completed = worker_state['jobs_completed']
            current_avg = worker_state['avg_processing_time']
            worker_state['avg_processing_time'] = ((current_avg * jobs_completed) + processing_time) / (jobs_completed + 1)
            
            logger.info(f"Worker {worker_id} completed batch {batch.batch_id} in {processing_time:.2f}s")
            
        except Exception as e:
            batch.status = BatchJobStatus.FAILED
            batch.completed_at = datetime.utcnow()
            logger.error(f"Worker {worker_id} failed to process batch {batch.batch_id}: {e}", exc_info=True)
            raise
        
        finally:
            # Clean up processing state
            if batch.batch_id in self._processing_batches:
                del self._processing_batches[batch.batch_id]
            
            # Move to completed batches
            self._completed_batches[batch.batch_id] = batch
            
            # Clean up job progress
            if batch.batch_id in self._job_progress:
                del self._job_progress[batch.batch_id]
    
    async def _handle_worker_error(self, worker_id: str, error: Exception):
        """Handle worker errors with recovery strategies"""
        REDACTED_SECRETf"Handling error for worker {worker_id}: {error}")
        
        # Reset worker state
        if worker_id in self._worker_states:
            current_job = self._worker_states[worker_id].get('current_job')
            self._worker_states[worker_id]['status'] = 'recovering'
            
            # If worker was processing a job, retry it
            if current_job and current_job in self._processing_batches:
                batch = self._processing_batches[current_job]
                
                if batch.is_retryable():
                    logger.info(f"Retrying batch {current_job} after worker {worker_id} error")
                    batch.retry_count += 1
                    batch.status = BatchJobStatus.PENDING
                    batch.started_at = None
                    
                    # Put batch back in queue
                    self._batch_queue.appendleft(batch)
                    del self._processing_batches[current_job]
                else:
                    logger.error(f"Batch {current_job} exceeded retry limit, marking as failed")
                    batch.status = BatchJobStatus.FAILED
                    batch.completed_at = datetime.utcnow()
                    del self._processing_batches[current_job]
                    self._completed_batches[current_job] = batch
    
    async def _handle_unresponsive_worker(self, worker_id: str):
        """Handle unresponsive workers"""
        REDACTED_SECRETf"Handling unresponsive worker {worker_id}")
        
        # Mark worker as failed
        self._failed_workers.add(worker_id)
        
        # Handle any job the worker was processing
        if worker_id in self._worker_states:
            current_job = self._worker_states[worker_id].get('current_job')
            if current_job and current_job in self._processing_batches:
                await self._handle_worker_error(worker_id, Exception("Worker unresponsive"))
    
    async def _handle_stuck_job(self, batch: BatchJob):
        """Handle jobs that have been processing too long"""
        REDACTED_SECRETf"Handling stuck job {batch.batch_id}")
        
        # Find the worker processing this job
        worker_id = None
        for wid, state in self._worker_states.items():
            if state.get('current_job') == batch.batch_id:
                worker_id = wid
                break
        
        if worker_id:
            REDACTED_SECRETf"Job {batch.batch_id} stuck on worker {worker_id}, attempting recovery")
            await self._handle_worker_error(worker_id, Exception("Job processing timeout"))
    
    async def _get_next_batch(self) -> Optional[BatchJob]:
        """Get next batch from queue for processing (legacy method for compatibility)"""
        if not self._batch_queue or len(self._processing_batches) >= self.max_concurrent_batches:
            return None
        
        # Get highest priority batch
        batch = self._batch_queue.popleft()
        batch.status = BatchJobStatus.PROCESSING
        batch.started_at = datetime.utcnow()
        
        self._processing_batches[batch.batch_id] = batch
        return batch
    
    async def _process_batch(self, batch: BatchJob, worker_id: str):
        """Process a batch of mockup requests"""
        start_time = time.time()
        logger.info(f"Worker {worker_id} processing batch {batch.batch_id} with {batch.get_batch_size()} requests")
        
        try:
            # Import the simple mockup service to avoid circular imports
            from .simple_mockup_service import SimpleMockupService
            from .image_editing_service import ImageEditingService
            from config import Config
            
            # Get editing service for mockup system
            config = Config()
            editing_service = ImageEditingService(config.fal_api_key)
            
            # Get mockup system - using SimpleMockupService which integrates with existing SOLID architecture
            mockup_system = SimpleMockupService(editing_service)
            
            # Process each request in the batch with controlled concurrency
            semaphore = asyncio.Semaphore(2)  # Limit concurrent API calls within batch
            
            async def process_single_request(request: MockupRequest):
                async with semaphore:
                    return await self._process_single_mockup(mockup_system, request)
            
            # Process all requests concurrently but with rate limiting
            tasks = [process_single_request(request) for request in batch.requests]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Collect results
            for request, result in zip(batch.requests, results):
                request_hash = request.get_request_hash()
                self._active_request_hashes.discard(request_hash)
                
                if isinstance(result, Exception):
                    batch.errors[request.request_id] = str(result)
                    logger.error(f"Request {request.request_id} failed: {result}")
                    self._stats['total_requests_failed'] += 1
                else:
                    batch.results[request.request_id] = result
                    if result and isinstance(result, dict) and result.get('success'):
                        self._stats['total_requests_completed'] += 1
                    else:
                        self._stats['total_requests_failed'] += 1
            
            # Mark batch as completed
            batch.status = BatchJobStatus.COMPLETED
            batch.completed_at = datetime.utcnow()
            
            # Notify job flow controller of completion for each request
            flow_controller = get_job_flow_controller()
            for request in batch.requests:
                try:
                    success = request.request_id in batch.results and batch.results[request.request_id].get('success', False)
                    flow_controller.mark_job_completed(
                        request.base_image_bytes, request.user_id, JobType.MOCKUP_GENERATION,
                        success=success,
                        context={'product_category': request.product_category, 'batch_id': batch.batch_id}
                    )
                except Exception as e:
                    REDACTED_SECRETf"Failed to notify flow controller of completion for {request.request_id}: {e}")
            
            # Move to completed batches
            del self._processing_batches[batch.batch_id]
            self._completed_batches[batch.batch_id] = batch
            
            # Update statistics
            processing_time = time.time() - start_time
            self._stats['total_batches_processed'] += 1
            
            # Update average processing time
            if self._stats['total_batches_processed'] > 0:
                current_avg = self._stats.get('average_processing_time', 0.0)
                self._stats['average_processing_time'] = (
                    (current_avg * (self._stats['total_batches_processed'] - 1) + processing_time) /
                    self._stats['total_batches_processed']
                )
            
            logger.info(f"Worker {worker_id} completed batch {batch.batch_id} in {processing_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Batch {batch.batch_id} processing failed: {e}", exc_info=True)
            
            # Mark batch as failed
            batch.status = BatchJobStatus.FAILED
            batch.completed_at = datetime.utcnow()
            
            # Add error for all requests
            for request in batch.requests:
                batch.errors[request.request_id] = str(e)
                request_hash = request.get_request_hash()
                self._active_request_hashes.discard(request_hash)
                self._stats['total_requests_failed'] += 1
            
            # Handle retry logic
            if batch.is_retryable():
                batch.retry_count += 1
                batch.status = BatchJobStatus.PENDING
                batch.started_at = None
                
                # Re-queue for retry
                self._batch_queue.append(batch)
                logger.info(f"Batch {batch.batch_id} queued for retry (attempt {batch.retry_count})")
            else:
                # Move to completed batches (failed)
                del self._processing_batches[batch.batch_id]
                self._completed_batches[batch.batch_id] = batch
                logger.error(f"Batch {batch.batch_id} failed permanently after {batch.retry_count} retries")
    
    async def _process_single_mockup_request(self, request: MockupRequest) -> Dict[str, Any]:
        """Process a single mockup request with enhanced coordination"""
        try:
            # Record API request time for rate limiting
            self._api_request_times.append(time.time())
            self._stats['api_requests_made'] += 1
            
            # Get mockup system
            mockup_system = self._get_editing_service()
            
            # Generate mockup using SimpleMockupService
            result = await mockup_system.generate_mockup(
                image_bytes=request.base_image_bytes,
                product_category=request.product_category,
                user_prompt=request.original_prompt,
                user_id=request.user_id,
                user_name=request.user_name,
                aspect_ratio=request.aspect_ratio
            )
            
            # If mockup generation was successful, trigger WooCommerce product creation
            if result and result.get('success', False):
                await self._create_woocommerce_product_after_mockup(
                    request=request,
                    mockup_result=result
                )
            
            return {
                'success': result.get('success', False) if result else False,
                'image_bytes': result.get('image_bytes') if result else None,
                'mockup_result': result,
                'request_id': request.request_id,
                'product_creation_success': result.get('success', False) if result else False
            }
            
        except Exception as e:
            logger.error(f"Failed to process mockup request {request.request_id}: {e}")
            return {
                'success': False,
                'error': str(e),
                'request_id': request.request_id
            }
    
    async def _process_single_mockup(self, mockup_system, request: MockupRequest) -> Dict[str, Any]:
        """Process a single mockup request and handle WooCommerce product creation (legacy method)"""
        try:
            # Record API request time for rate limiting
            self._api_request_times.append(time.time())
            self._stats['api_requests_made'] += 1
            
            # Generate mockup using SimpleMockupService
            result = await mockup_system.generate_mockup(
                image_bytes=request.base_image_bytes,
                product_category=request.product_category,
                user_prompt=request.original_prompt,
                user_id=request.user_id,
                user_name=request.user_name,
                aspect_ratio=request.aspect_ratio
            )
            
            # If mockup generation was successful, trigger WooCommerce product creation
            if result and result.get('success', False):
                await self._create_woocommerce_product_after_mockup(
                    request=request,
                    mockup_result=result
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to process mockup for request {request.request_id}: {e}")
            raise
    
    def _can_make_api_request(self) -> bool:
        """Check if we can make an API request based on rate limits"""
        now = time.time()
        minute_ago = now - 60
        
        # Clean old timestamps
        while self._api_request_times and self._api_request_times[0] < minute_ago:
            self._api_request_times.popleft()
        
        return len(self._api_request_times) < self.api_rate_limit_per_minute
    
    def _count_recent_api_requests(self) -> int:
        """Count API requests in the last minute"""
        now = time.time()
        minute_ago = now - 60
        
        return sum(1 for timestamp in self._api_request_times if timestamp > minute_ago)
    
    def _estimate_wait_time(self) -> int:
        """Estimate wait time for new requests (in seconds)"""
        total_pending = sum(len(reqs) for reqs in self._pending_requests.values())
        
        if total_pending == 0:
            return 0
        
        # Estimate based on current processing rate
        avg_processing_time = self._stats.get('average_processing_time', 30.0)
        batches_ahead = (total_pending // self.max_requests_per_batch) + 1
        
        return int(batches_ahead * avg_processing_time / self.max_concurrent_batches)
    
    def _get_editing_service(self):
        """Get editing service instance - to be overridden or injected"""
        # This should be injected during initialization
        return None
    
    async def _create_woocommerce_product_after_mockup(self, request: MockupRequest, mockup_result: Dict[str, Any]):
        """
        Create WooCommerce product with both original image and mockup after mockup completion
        
        Args:
            request: Original mockup request containing user info and original image
            mockup_result: Result from mockup generation containing mockup image
        """
        try:
            from .woocommerce_service_v2 import WooCommerceService
            from config import Config
            
            # Get WooCommerce credentials
            config = Config()
            if not config.woocommerce_enabled:
                logger.info("WooCommerce not enabled, skipping product creation")
                return
            
            # Initialize WooCommerce service with WordPress credentials
            wc_service = WooCommerceService(
                store_url=config.woocommerce_store_url,
                consumer_key=config.woocommerce_consumer_key,
                consumer_secret=config.woocommerce_consumer_secret,
                wp_username=config.wp_username,
                wp_password=config.wp_password
            )
            
            # Extract mockup image from result
            mockup_image_bytes = None
            if mockup_result.get('image_bytes'):
                mockup_image_bytes = mockup_result['image_bytes']
            elif mockup_result.get('result', {}).get('image_bytes'):
                mockup_image_bytes = mockup_result['result']['image_bytes']
            
            if not mockup_image_bytes:
                logger.error(f"No mockup image bytes found in result for request {request.request_id}")
                return
            
            # Create WooCommerce product with product type specified
            product_result = await wc_service.sync_image_as_product_with_type(
                image_bytes=mockup_image_bytes,  # Use mockup image as main product image
                prompt=request.original_prompt,
                user_name=request.user_name,
                user_id=request.user_id,
                product_type=request.product_category
            )
            
            if product_result:
                logger.info(f"Successfully created WooCommerce product for {request.product_category} mockup: {product_result.get('product_name', 'Unknown')}")
                
                # Upload original image as additional gallery image
                await self._upload_original_image_to_gallery(
                    product_result.get('product_id'),
                    request.base_image_bytes,
                    wc_service
                )
            else:
                REDACTED_SECRETf"Failed to create WooCommerce product for {request.product_category} mockup")
                
        except Exception as e:
            logger.error(f"Error creating WooCommerce product after mockup completion: {e}")
    
    async def _upload_original_image_to_gallery(self, product_id: int, original_image_bytes: bytes, wc_service):
        """
        Upload original image as additional gallery image to WooCommerce product
        
        Args:
            product_id: WooCommerce product ID
            original_image_bytes: Original image bytes to upload
            wc_service: WooCommerce service instance
        """
        try:
            if not product_id:
                REDACTED_SECRET"No product ID provided for gallery image upload")
                return
            
            logger.info(f"Uploading original image to product {product_id} gallery")
            
            # Use the WooCommerce service's gallery image method
            success = await wc_service.add_gallery_image(
                product_id=product_id,
                image_bytes=original_image_bytes,
                image_title="Original Artwork Design",
                alt_text="Original AI-generated artwork design"
            )
            
            if success:
                logger.info(f"Successfully added original image to product {product_id} gallery")
            else:
                logger.info(f"Gallery image upload not available for product {product_id} - requires WordPress application password authentication")
            
        except Exception as e:
            logger.error(f"Error uploading original image to gallery: {e}")


# Global instance for the enhanced queue
_global_enhanced_queue: Optional[EnhancedMockupQueue] = None


async def get_enhanced_queue(editing_service=None) -> EnhancedMockupQueue:
    """Get or create global enhanced queue instance"""
    global _global_enhanced_queue
    
    if _global_enhanced_queue is None:
        _global_enhanced_queue = EnhancedMockupQueue()
        _global_enhanced_queue._get_editing_service = lambda: editing_service
        await _global_enhanced_queue.start_queue_system()
    
    return _global_enhanced_queue