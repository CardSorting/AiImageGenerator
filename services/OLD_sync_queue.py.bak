"""
Asynchronous queue service for WooCommerce syncing with intelligent load balancing
Prevents race conditions and separates SEO optimization from WooCommerce sync
Now uses ProductCategoryMappingService for proper product type handling
Integrated with Job Flow Controller to prevent queue loops
Features adaptive load balancing and priority-based processing
"""
import asyncio
import logging
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from .woocommerce.product_category_mapping_service import ProductCategoryMappingService
from .job_flow_controller import get_job_flow_controller, JobType

logger = logging.getLogger(__name__)

class SyncJobPriority(Enum):
    """Priority levels for sync jobs"""
    LOW = 3
    NORMAL = 2
    HIGH = 1
    URGENT = 0

class SyncJobStatus(Enum):
    """Status of sync jobs"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"

@dataclass
class SyncJob:
    """Represents a WooCommerce sync job with load balancing support"""
    job_id: str
    image_bytes: bytes
    prompt: str
    user_name: str
    user_id: int
    created_at: datetime
    aspect_ratio: REDACTED_SECRET = None
    product_type: REDACTED_SECRET = None  # For mockup variants like 'playmat_product_showcase'
    priority: SyncJobPriority = SyncJobPriority.NORMAL
    status: SyncJobStatus = SyncJobStatus.PENDING
    retries: int = 0
    max_retries: int = 3
    processing_started_at: Optional[datetime] = None
    estimated_duration: float = 30.0  # Default 30 seconds
    complexity_score: int = 1  # 1-5 complexity rating

    def __post_init__(self):
        """Calculate complexity and estimated duration"""
        self.complexity_score = self._calculate_complexity()
        self.estimated_duration = self._estimate_duration()
    
    def _calculate_complexity(self) -> int:
        """Calculate job complexity based on various factors"""
        complexity = 1
        
        # Image size factor
        if len(self.image_bytes) > 5 * 1024 * 1024:  # > 5MB
            complexity += 2
        elif len(self.image_bytes) > 2 * 1024 * 1024:  # > 2MB
            complexity += 1
        
        # Product type complexity
        complex_types = ['playmat', 'poster', 'canvas']
        if self.product_type and any(ct in self.product_type.lower() for ct in complex_types):
            complexity += 1
        
        # Prompt length (affects metadata generation)
        if len(self.prompt) > 200:
            complexity += 1
            
        return min(complexity, 5)  # Cap at 5
    
    def _estimate_duration(self) -> float:
        """Estimate processing duration based on complexity"""
        base_duration = 20.0  # Base 20 seconds
        complexity_multiplier = {1: 1.0, 2: 1.3, 3: 1.6, 4: 2.0, 5: 2.5}
        return base_duration * complexity_multiplier.get(self.complexity_score, 1.0)

class SyncQueue:
    """Asynchronous queue for WooCommerce product sync operations with intelligent load balancing"""
    
    def __init__(self, woocommerce_service=None, max_concurrent_workers: int = 3):
        """
        Initialize sync queue with load balancing
        
        Args:
            woocommerce_service: WooCommerce service instance
            max_concurrent_workers: Maximum concurrent sync operations
        """
        self.woocommerce_service = woocommerce_service
        self.product_mapping_service = ProductCategoryMappingService()
        self.max_concurrent_workers = max_concurrent_workers
        
        # Priority-based queuing
        self.priority_queue = asyncio.PriorityQueue()
        self.running = False
        self.worker_tasks = []
        self.processed_jobs = {}  # Track completed jobs
        self.active_jobs: Dict[str, SyncJob] = {}  # Currently processing jobs
        
        # Load balancing metrics
        self.worker_stats = {}  # worker_id -> stats
        self.queue_stats = {
            'jobs_queued': 0,
            'jobs_completed': 0,
            'jobs_failed': 0,
            'total_processing_time': 0.0,
            'average_processing_time': 0.0,
            'current_load': 0,
            'peak_load': 0
        }
        
        # Adaptive parameters
        self.load_threshold_high = 0.8  # 80% capacity
        self.load_threshold_medium = 0.5  # 50% capacity
        
        logger.info(f"Sync queue initialized with {max_concurrent_workers} concurrent workers")
        
    async def start_workers(self):
        """Start multiple queue workers for load balancing"""
        if not self.running:
            self.running = True
            
            # Start worker tasks
            for i in range(self.max_concurrent_workers):
                worker_id = f"sync_worker_{i}"
                task = asyncio.create_task(self._worker(worker_id))
                self.worker_tasks.append(task)
                
                # Initialize worker stats
                self.worker_stats[worker_id] = {
                    'jobs_processed': 0,
                    'total_processing_time': 0.0,
                    'average_processing_time': 0.0,
                    'last_job_completed': None,
                    'current_job': None
                }
            
            logger.info(f"Started {self.max_concurrent_workers} sync queue workers")
    
    async def stop_workers(self):
        """Stop all queue workers"""
        self.running = False
        
        # Cancel all worker tasks
        for task in self.worker_tasks:
            task.cancel()
        
        # Wait for all workers to complete
        if self.worker_tasks:
            try:
                await asyncio.gather(*self.worker_tasks, return_exceptions=True)
            except Exception as e:
                REDACTED_SECRETf"Exception during worker shutdown: {e}")
        
        self.worker_tasks.clear()
        self.worker_stats.clear()
        logger.info("All sync queue workers stopped")
    
    # Backwards compatibility
    async def start_worker(self):
        """Backwards compatibility - start workers"""
        await self.start_workers()
    
    async def stop_worker(self):
        """Backwards compatibility - stop workers"""
        await self.stop_workers()
    
    async def add_sync_job(self, image_bytes: bytes, prompt: str, user_name: str, user_id: int, 
                          aspect_ratio: REDACTED_SECRET = None, product_type: REDACTED_SECRET = None,
                          priority: SyncJobPriority = SyncJobPriority.NORMAL) -> str:
        """
        Add a sync job to the queue with load balancing and loop prevention
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio for product categorization
            product_type: Product type for mockup variants (e.g., 'playmat_product_showcase')
            priority: Job priority level
            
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
        
        # Adaptive priority adjustment based on current load
        current_load = self._calculate_current_load()
        adjusted_priority = self._adjust_priority_for_load(priority, current_load)
        
        job_id = f"sync_{user_id}_{int(time.time() * 1000)}"  # Use milliseconds for uniqueness
        
        job = SyncJob(
            job_id=job_id,
            image_bytes=image_bytes,
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            created_at=datetime.now(),
            aspect_ratio=aspect_ratio,
            product_type=product_type,
            priority=adjusted_priority
        )
        
        # Use priority queue for intelligent scheduling
        await self.priority_queue.put((adjusted_priority.value, time.time(), job))
        
        # Update queue statistics
        self.queue_stats['jobs_queued'] += 1
        self.queue_stats['current_load'] = len(self.active_jobs)
        self.queue_stats['peak_load'] = max(self.queue_stats['peak_load'], self.queue_stats['current_load'])
        
        logger.info(f"Added sync job to priority queue: {job_id} "
                   f"(priority: {adjusted_priority.name}, complexity: {job.complexity_score}, "
                   f"estimated: {job.estimated_duration:.1f}s, load: {current_load:.2f})")
        
        return job_id
    
    def _calculate_current_load(self) -> float:
        """Calculate current system load as a ratio (0.0 to 1.0)"""
        if self.max_concurrent_workers == 0:
            return 0.0
        return len(self.active_jobs) / self.max_concurrent_workers
    
    def _adjust_priority_for_load(self, priority: SyncJobPriority, current_load: float) -> SyncJobPriority:
        """Adjust job priority based on current system load"""
        # Under high load, only urgent jobs get priority
        if current_load >= self.load_threshold_high:
            if priority == SyncJobPriority.HIGH:
                return SyncJobPriority.URGENT
            elif priority == SyncJobPriority.NORMAL:
                return SyncJobPriority.LOW
        
        # Under medium load, boost high priority jobs
        elif current_load >= self.load_threshold_medium:
            if priority == SyncJobPriority.HIGH:
                return SyncJobPriority.URGENT
        
        return priority
    
    async def _worker(self, worker_id: str):
        """Background worker to process sync jobs with load balancing"""
        logger.info(f"Sync worker {worker_id} started")
        
        while self.running:
            try:
                # Wait for priority job with timeout to allow graceful shutdown
                priority, timestamp, job = await asyncio.wait_for(
                    self.priority_queue.get(), timeout=1.0
                )
                
                if not self.woocommerce_service:
                    REDACTED_SECRETf"No WooCommerce service available for job {job.job_id}")
                    continue
                
                # Mark job as active and update worker stats
                self.active_jobs[job.job_id] = job
                self.worker_stats[worker_id]['current_job'] = job.job_id
                job.status = SyncJobStatus.PROCESSING
                job.processing_started_at = datetime.now()
                
                # Process the sync job with timing
                start_time = time.time()
                await self._process_sync_job(job, worker_id)
                processing_time = time.time() - start_time
                
                # Update worker statistics
                worker_stats = self.worker_stats[worker_id]
                worker_stats['jobs_processed'] += 1
                worker_stats['total_processing_time'] += processing_time
                worker_stats['average_processing_time'] = (
                    worker_stats['total_processing_time'] / worker_stats['jobs_processed']
                )
                worker_stats['last_job_completed'] = datetime.now()
                worker_stats['current_job'] = None
                
                # Remove from active jobs
                if job.job_id in self.active_jobs:
                    del self.active_jobs[job.job_id]
                
                # Update global queue stats
                self.queue_stats['current_load'] = len(self.active_jobs)
                
            except asyncio.TimeoutError:
                # No job available, continue loop
                continue
            except Exception as e:
                logger.error(f"Error in sync queue worker {worker_id}: {e}")
                
                # Clean up active job if it exists
                if 'job' in locals() and job.job_id in self.active_jobs:
                    del self.active_jobs[job.job_id]
                    self.worker_stats[worker_id]['current_job'] = None
                
                await asyncio.sleep(1)  # Brief pause before retrying
        
        logger.info(f"Sync worker {worker_id} stopped")
    
    async def _process_sync_job(self, job: SyncJob, worker_id: str):
        """Process a single sync job"""
        try:
            logger.info(f"[{worker_id}] Processing sync job: {job.job_id} "
                       f"(priority: {job.priority.name}, complexity: {job.complexity_score})")
            
            # Attempt WooCommerce sync
            if self.woocommerce_service:
                # Use specific product type if provided (for button mockups)
                if job.product_type:
                    logger.info(f"[{worker_id}] Syncing with explicit product type: {job.product_type}")
                    result = await self.woocommerce_service.sync_image_as_product_with_type(
                        job.image_bytes, job.prompt, job.user_name, job.user_id, job.product_type
                    )
                else:
                    # Fall back to aspect ratio-based product determination
                    logger.info(f"[{worker_id}] Syncing with aspect ratio determination: {job.aspect_ratio}")
                    result = await self.woocommerce_service.sync_image_as_product(
                        job.image_bytes, job.prompt, job.user_name, job.user_id, job.aspect_ratio
                    )
            else:
                result = None
            
            if result:
                # Success
                job.status = SyncJobStatus.COMPLETED
                self.processed_jobs[job.job_id] = {
                    'status': 'success',
                    'result': result,
                    'completed_at': datetime.now(),
                    'processing_time': (datetime.now() - job.processing_started_at).total_seconds(),
                    'worker_id': worker_id,
                    'complexity': job.complexity_score
                }
                
                # Update global stats
                self.queue_stats['jobs_completed'] += 1
                processing_time = (datetime.now() - job.processing_started_at).total_seconds()
                self.queue_stats['total_processing_time'] += processing_time
                if self.queue_stats['jobs_completed'] > 0:
                    self.queue_stats['average_processing_time'] = (
                        self.queue_stats['total_processing_time'] / self.queue_stats['jobs_completed']
                    )
                
                logger.info(f"[{worker_id}] Successfully processed sync job {job.job_id}: "
                           f"Product ID {result.get('product_id')} (took {processing_time:.1f}s)")
                
                # Notify job flow controller of successful completion
                flow_controller = get_job_flow_controller()
                flow_controller.mark_job_completed(
                    job.image_bytes, job.user_id, JobType.WOOCOMMERCE_SYNC,
                    success=True,
                    context={'job_id': job.job_id, 'product_id': result.get('product_id'), 'worker_id': worker_id}
                )
            else:
                # Failed but don't retry (API issues)
                job.status = SyncJobStatus.FAILED
                self.processed_jobs[job.job_id] = {
                    'status': 'failed',
                    'error': 'WooCommerce API not accessible',
                    'completed_at': datetime.now(),
                    'processing_time': (datetime.now() - job.processing_started_at).total_seconds(),
                    'worker_id': worker_id,
                    'complexity': job.complexity_score
                }
                
                # Update global stats
                self.queue_stats['jobs_failed'] += 1
                
                logger.info(f"[{worker_id}] Sync job {job.job_id} failed - API not accessible")
                
                # Notify job flow controller of failure
                flow_controller = get_job_flow_controller()
                flow_controller.mark_job_completed(
                    job.image_bytes, job.user_id, JobType.WOOCOMMERCE_SYNC,
                    success=False,
                    context={'job_id': job.job_id, 'error': 'WooCommerce API not accessible', 'worker_id': worker_id}
                )
                
        except Exception as e:
            # Handle retries with load-aware backoff
            job.retries += 1
            job.status = SyncJobStatus.RETRYING
            
            if job.retries < job.max_retries:
                # Exponential backoff with load consideration
                current_load = self._calculate_current_load()
                base_delay = 2 ** job.retries
                load_multiplier = 1 + current_load  # Higher load = longer delay
                retry_delay = min(base_delay * load_multiplier, 60.0)  # Cap at 60 seconds
                
                REDACTED_SECRETf"[{worker_id}] Sync job {job.job_id} failed (attempt {job.retries}), "
                              f"retrying in {retry_delay:.1f}s (load: {current_load:.2f}): {e}")
                
                await asyncio.sleep(retry_delay)
                # Re-queue with slightly lower priority to give fresh jobs a chance
                retry_priority = min(job.priority.value + 1, SyncJobPriority.LOW.value)
                await self.priority_queue.put((retry_priority, time.time(), job))
            else:
                job.status = SyncJobStatus.FAILED
                self.processed_jobs[job.job_id] = {
                    'status': 'failed',
                    'error': str(e),
                    'completed_at': datetime.now(),
                    'processing_time': (datetime.now() - job.processing_started_at).total_seconds() if job.processing_started_at else 0,
                    'worker_id': worker_id,
                    'complexity': job.complexity_score,
                    'retries': job.retries
                }
                
                # Update global stats
                self.queue_stats['jobs_failed'] += 1
                
                # Notify job flow controller of final failure
                flow_controller = get_job_flow_controller()
                flow_controller.mark_job_completed(
                    job.image_bytes, job.user_id, JobType.WOOCOMMERCE_SYNC,
                    success=False,
                    context={'job_id': job.job_id, 'error': str(e), 'worker_id': worker_id, 'retries': job.retries}
                )
                
                logger.error(f"[{worker_id}] Sync job {job.job_id} failed after {job.max_retries} attempts: {e}")
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a sync job
        
        Args:
            job_id: Job ID to check
            
        Returns:
            Job status dict or None if not found
        """
        return self.processed_jobs.get(job_id)
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get comprehensive queue status and load balancing metrics"""
        return {
            'queue_info': {
                'max_workers': self.max_concurrent_workers,
                'active_workers': len([w for w in self.worker_stats.values() if w['current_job']]),
                'total_workers': len(self.worker_tasks),
                'running': self.running
            },
            'load_metrics': {
                'current_load': self._calculate_current_load(),
                'active_jobs': len(self.active_jobs),
                'queue_size': self.priority_queue.qsize(),
                'load_threshold_high': self.load_threshold_high,
                'load_threshold_medium': self.load_threshold_medium
            },
            'job_statistics': self.queue_stats.copy(),
            'worker_performance': {
                worker_id: {
                    'jobs_processed': stats['jobs_processed'],
                    'average_time': stats['average_processing_time'],
                    'current_job': stats['current_job'],
                    'last_completed': stats['last_job_completed'].isoformat() if stats['last_job_completed'] else None
                }
                for worker_id, stats in self.worker_stats.items()
            },
            'active_job_details': [
                {
                    'job_id': job.job_id,
                    'priority': job.priority.name,
                    'complexity': job.complexity_score,
                    'estimated_duration': job.estimated_duration,
                    'processing_time': (datetime.now() - job.processing_started_at).total_seconds(),
                    'user_id': job.user_id,
                    'product_type': job.product_type
                }
                for job in self.active_jobs.values()
            ]
        }
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            'queue_size': self.queue.qsize(),
            'running': self.running,
            'processed_jobs': len(self.processed_jobs),
            'successful_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'success']),
            'failed_jobs': len([j for j in self.processed_jobs.values() if j['status'] == 'failed'])
        }