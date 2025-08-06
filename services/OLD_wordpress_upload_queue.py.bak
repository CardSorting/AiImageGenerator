"""
WordPress Upload Queue - Dedicated queue for WordPress media uploads with intelligent load balancing
Prevents collisions and implements proper concurrency control for image uploads
Features adaptive load balancing, priority-based processing, and comprehensive monitoring
"""
import asyncio
import logging
import uuid
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from enum import Enum
import hashlib

logger = logging.getLogger(__name__)

class UploadPriority(Enum):
    """Priority levels for upload jobs"""
    URGENT = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3

class UploadStatus(Enum):
    """Status of upload jobs"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"

@dataclass
class UploadJob:
    """Data class for WordPress upload jobs with load balancing support"""
    job_id: str
    image_bytes: bytes
    filename: str
    alt_text: REDACTED_SECRET
    title: REDACTED_SECRET
    user_id: int
    user_name: str
    upload_type: str  # "original", "mockup", "product"
    created_at: datetime
    priority: UploadPriority = UploadPriority.NORMAL
    status: UploadStatus = UploadStatus.PENDING
    retries: int = 0
    max_retries: int = 3
    processing_started_at: Optional[datetime] = None
    estimated_duration: float = 15.0  # Default 15 seconds
    complexity_score: int = 1  # 1-5 complexity rating
    file_size: int = 0

    def __post_init__(self):
        """Calculate complexity and estimated duration"""
        self.file_size = len(self.image_bytes)
        self.complexity_score = self._calculate_complexity()
        self.estimated_duration = self._estimate_duration()
    
    def _calculate_complexity(self) -> int:
        """Calculate upload complexity based on various factors"""
        complexity = 1
        
        # File size factor
        if self.file_size > 10 * 1024 * 1024:  # > 10MB
            complexity += 3
        elif self.file_size > 5 * 1024 * 1024:  # > 5MB
            complexity += 2
        elif self.file_size > 2 * 1024 * 1024:  # > 2MB
            complexity += 1
        
        # Upload type complexity
        type_complexity = {
            'product': 2,  # Product images need more processing
            'mockup': 1,   # Mockups have metadata
            'original': 0  # Original images are simplest
        }
        complexity += type_complexity.get(self.upload_type, 0)
        
        # Filename complexity (special characters, length)
        if len(self.filename) > 100:
            complexity += 1
        if any(char in self.filename for char in ['#', '&', '?', ' ']):
            complexity += 1
            
        return min(complexity, 5)  # Cap at 5
    
    def _estimate_duration(self) -> float:
        """Estimate upload duration based on complexity and file size"""
        # Base duration based on file size (roughly 1MB per 2 seconds)
        base_duration = max(5.0, self.file_size / (512 * 1024))  # Minimum 5 seconds
        
        # Complexity multiplier
        complexity_multiplier = {1: 1.0, 2: 1.3, 3: 1.6, 4: 2.0, 5: 2.5}
        return base_duration * complexity_multiplier.get(self.complexity_score, 1.0)

class WordPressUploadQueue:
    """
    Dedicated queue for WordPress media uploads with intelligent load balancing
    Implements proper concurrency control, deduplication, and adaptive processing
    """
    
    def __init__(self, wordpress_media_service, max_concurrent_uploads: int = 3):
        """
        Initialize WordPress upload queue with load balancing
        
        Args:
            wordpress_media_service: WordPress media service instance
            max_concurrent_uploads: Maximum concurrent upload operations
        """
        self.wordpress_service = wordpress_media_service
        self.max_concurrent_uploads = max_concurrent_uploads
        
        # Priority-based queuing with load balancing
        self.priority_queue = asyncio.PriorityQueue()
        self.running = False
        self.worker_tasks = []
        self.active_uploads: Dict[str, UploadJob] = {}
        self.completed_uploads: Dict[str, Dict[str, Any]] = {}
        self.upload_hashes: Dict[str, str] = {}  # Hash -> job_id mapping for deduplication
        
        # Load balancing metrics
        self.worker_stats = {}  # worker_id -> stats
        self.queue_stats = {
            'jobs_queued': 0,
            'jobs_completed': 0,
            'jobs_failed': 0,
            'jobs_deduplicated': 0,
            'total_upload_time': 0.0,
            'total_bytes_uploaded': 0,
            'average_upload_time': 0.0,
            'average_upload_speed_mbps': 0.0,
            'current_load': 0,
            'peak_load': 0
        }
        
        # Adaptive load balancing parameters
        self.load_threshold_high = 0.8  # 80% capacity
        self.load_threshold_medium = 0.5  # 50% capacity
        
        logger.info(f"WordPress upload queue initialized with {max_concurrent_uploads} concurrent workers and load balancing")
    
    async def start(self):
        """Start multiple upload queue workers with load balancing"""
        if self.running:
            return
        
        self.running = True
        
        # Start worker tasks
        for i in range(self.max_concurrent_uploads):
            worker_id = f"upload_worker_{i}"
            task = asyncio.create_task(self._worker(worker_id))
            self.worker_tasks.append(task)
            
            # Initialize worker stats
            self.worker_stats[worker_id] = {
                'jobs_processed': 0,
                'total_upload_time': 0.0,
                'total_bytes_uploaded': 0,
                'average_upload_time': 0.0,
                'average_upload_speed_mbps': 0.0,
                'last_job_completed': None,
                'current_job': None
            }
        
        logger.info(f"Started {self.max_concurrent_uploads} WordPress upload queue workers with load balancing")
    
    async def stop(self):
        """Stop all upload queue workers"""
        self.running = False
        
        # Cancel all worker tasks
        for task in self.worker_tasks:
            task.cancel()
        
        # Wait for all workers to complete
        if self.worker_tasks:
            try:
                await asyncio.gather(*self.worker_tasks, return_exceptions=True)
            except Exception as e:
                REDACTED_SECRETf"Exception during upload worker shutdown: {e}")
        
        self.worker_tasks.clear()
        self.worker_stats.clear()
        logger.info("All WordPress upload queue workers stopped")
    
    async def add_upload_job(self, image_bytes: bytes, filename: str, 
                           user_id: int, user_name: str, upload_type: str = "original",
                           alt_text: REDACTED_SECRET = None, title: REDACTED_SECRET = None,
                           priority: UploadPriority = UploadPriority.NORMAL) -> str:
        """
        Add upload job to queue with load balancing and deduplication
        
        Args:
            image_bytes: Image data
            filename: Desired filename
            user_id: Discord user ID
            user_name: Discord user name
            upload_type: Type of upload (original, mockup, product)
            alt_text: Alt text for accessibility
            title: Image title
            priority: Upload priority level
            
        Returns:
            Job ID for tracking
        """
        # Generate hash for deduplication
        image_hash = hashlib.sha256(image_bytes).hexdigest()
        
        # Check if identical image is already uploaded or in progress
        if image_hash in self.upload_hashes:
            existing_job_id = self.upload_hashes[image_hash]
            self.queue_stats['jobs_deduplicated'] += 1
            logger.info(f"Duplicate image detected, returning existing job: {existing_job_id}")
            return existing_job_id
        
        # Adaptive priority adjustment based on current load
        current_load = self._calculate_current_load()
        adjusted_priority = self._adjust_priority_for_load(priority, current_load)
        
        # Create unique job ID
        job_id = f"wp_upload_{uuid.uuid4().hex[:8]}"
        
        # Create upload job with enhanced metadata
        job = UploadJob(
            job_id=job_id,
            image_bytes=image_bytes,
            filename=filename,
            alt_text=alt_text,
            title=title,
            user_id=user_id,
            user_name=user_name,
            upload_type=upload_type,
            created_at=datetime.now(),
            priority=adjusted_priority
        )
        
        # Add to deduplication tracking
        self.upload_hashes[image_hash] = job_id
        
        # Add to priority queue with load balancing
        await self.priority_queue.put((adjusted_priority.value, time.time(), job))
        
        # Update queue statistics
        self.queue_stats['jobs_queued'] += 1
        self.queue_stats['current_load'] = len(self.active_uploads)
        self.queue_stats['peak_load'] = max(self.queue_stats['peak_load'], self.queue_stats['current_load'])
        
        logger.info(f"Added upload job to priority queue: {job_id} "
                   f"(priority: {adjusted_priority.name}, complexity: {job.complexity_score}, "
                   f"size: {job.file_size / 1024:.1f}KB, estimated: {job.estimated_duration:.1f}s, load: {current_load:.2f})")
        
        return job_id
    
    def _calculate_current_load(self) -> float:
        """Calculate current system load as a ratio (0.0 to 1.0)"""
        if self.max_concurrent_uploads == 0:
            return 0.0
        return len(self.active_uploads) / self.max_concurrent_uploads
    
    def _adjust_priority_for_load(self, priority: UploadPriority, current_load: float) -> UploadPriority:
        """Adjust upload priority based on current system load"""
        # Under high load, prioritize smaller/simpler uploads
        if current_load >= self.load_threshold_high:
            if priority == UploadPriority.HIGH:
                return UploadPriority.URGENT
            elif priority == UploadPriority.NORMAL:
                return UploadPriority.LOW
        
        # Under medium load, boost high priority uploads
        elif current_load >= self.load_threshold_medium:
            if priority == UploadPriority.HIGH:
                return UploadPriority.URGENT
        
        return priority
    
    async def _worker(self, worker_id: str):
        """Background worker to process upload jobs with load balancing"""
        logger.info(f"WordPress upload worker {worker_id} started")
        
        while self.running:
            try:
                # Wait for priority job with timeout
                priority, timestamp, job = await asyncio.wait_for(
                    self.priority_queue.get(), timeout=1.0
                )
                
                # Mark job as active and update worker stats
                self.active_uploads[job.job_id] = job
                self.worker_stats[worker_id]['current_job'] = job.job_id
                job.status = UploadStatus.PROCESSING
                job.processing_started_at = datetime.now()
                
                # Process the upload job with timing
                start_time = time.time()
                await self._process_upload_job(job, worker_id)
                processing_time = time.time() - start_time
                
                # Update worker statistics
                worker_stats = self.worker_stats[worker_id]
                worker_stats['jobs_processed'] += 1
                worker_stats['total_upload_time'] += processing_time
                worker_stats['total_bytes_uploaded'] += job.file_size
                worker_stats['average_upload_time'] = (
                    worker_stats['total_upload_time'] / worker_stats['jobs_processed']
                )
                
                # Calculate upload speed in Mbps
                if processing_time > 0:
                    speed_mbps = (job.file_size * 8) / (processing_time * 1024 * 1024)
                    worker_stats['average_upload_speed_mbps'] = (
                        (worker_stats['average_upload_speed_mbps'] * (worker_stats['jobs_processed'] - 1) + speed_mbps) 
                        / worker_stats['jobs_processed']
                    )
                
                worker_stats['last_job_completed'] = datetime.now()
                worker_stats['current_job'] = None
                
                # Remove from active uploads
                if job.job_id in self.active_uploads:
                    del self.active_uploads[job.job_id]
                
                # Update global queue stats
                self.queue_stats['current_load'] = len(self.active_uploads)
                
            except asyncio.TimeoutError:
                # No job available, continue loop
                continue
            except Exception as e:
                logger.error(f"Error in upload worker {worker_id}: {e}")
                
                # Clean up active job if it exists
                if 'job' in locals() and job.job_id in self.active_uploads:
                    del self.active_uploads[job.job_id]
                    self.worker_stats[worker_id]['current_job'] = None
                
                await asyncio.sleep(1)  # Brief pause before retrying
        
        logger.info(f"WordPress upload worker {worker_id} stopped")
    
    async def _process_upload_job(self, job: UploadJob, worker_id: str):
        """Process a single upload job with load balancing metrics"""
        try:
            logger.info(f"[{worker_id}] Processing upload job: {job.job_id} "
                       f"(priority: {job.priority.name}, type: {job.upload_type}, "
                       f"size: {job.file_size / 1024:.1f}KB, complexity: {job.complexity_score})")
            
            # Generate unique filename with timestamp and type
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Include milliseconds
            unique_filename = f"{job.upload_type}_{timestamp}_{job.user_name}_{job.filename}"
            
            # Attempt upload to WordPress
            if self.wordpress_service:
                result = await self.wordpress_service.upload_image(
                    job.image_bytes, 
                    unique_filename,
                    job.alt_text,
                    job.title
                )
            else:
                result = None
            
            if result:
                # Success
                job.status = UploadStatus.COMPLETED
                self.completed_uploads[job.job_id] = {
                    'status': 'success',
                    'result': result,
                    'upload_type': job.upload_type,
                    'completed_at': datetime.now(),
                    'processing_time': (datetime.now() - job.processing_started_at).total_seconds(),
                    'worker_id': worker_id,
                    'file_size': job.file_size,
                    'complexity': job.complexity_score
                }
                
                # Update global stats
                self.queue_stats['jobs_completed'] += 1
                self.queue_stats['total_bytes_uploaded'] += job.file_size
                processing_time = (datetime.now() - job.processing_started_at).total_seconds()
                self.queue_stats['total_upload_time'] += processing_time
                if self.queue_stats['jobs_completed'] > 0:
                    self.queue_stats['average_upload_time'] = (
                        self.queue_stats['total_upload_time'] / self.queue_stats['jobs_completed']
                    )
                    # Calculate average upload speed in Mbps
                    if self.queue_stats['total_upload_time'] > 0:
                        total_bits = self.queue_stats['total_bytes_uploaded'] * 8
                        self.queue_stats['average_upload_speed_mbps'] = (
                            total_bits / (self.queue_stats['total_upload_time'] * 1024 * 1024)
                        )
                
                logger.info(f"[{worker_id}] Successfully uploaded {job.upload_type}: "
                           f"{result.get('id')} (took {processing_time:.1f}s, "
                           f"{job.file_size / 1024:.1f}KB)")
            else:
                # Failed - handle retry or mark as failed
                await self._handle_upload_failure(job, "WordPress upload failed", worker_id)
                
        except Exception as e:
            await self._handle_upload_failure(job, str(e), worker_id)
    
    async def _handle_upload_failure(self, job: UploadJob, error: str, worker_id: str):
        """Handle upload failure with load-aware retry logic"""
        job.retries += 1
        job.status = UploadStatus.RETRYING
        
        if job.retries < job.max_retries:
            # Load-aware exponential backoff
            current_load = self._calculate_current_load()
            base_delay = 2 ** job.retries
            load_multiplier = 1 + current_load  # Higher load = longer delay
            retry_delay = min(base_delay * load_multiplier, 120.0)  # Cap at 2 minutes
            
            REDACTED_SECRETf"[{worker_id}] Upload job {job.job_id} failed (attempt {job.retries}), "
                          f"retrying in {retry_delay:.1f}s (load: {current_load:.2f}): {error}")
            
            await asyncio.sleep(retry_delay)
            
            # Re-queue with lower priority to give fresh jobs a chance
            retry_priority = min(job.priority.value + job.retries, UploadPriority.LOW.value)
            await self.priority_queue.put((retry_priority, time.time(), job))
        else:
            # Max retries reached
            job.status = UploadStatus.FAILED
            self.completed_uploads[job.job_id] = {
                'status': 'failed',
                'error': error,
                'upload_type': job.upload_type,
                'completed_at': datetime.now(),
                'processing_time': (datetime.now() - job.processing_started_at).total_seconds() if job.processing_started_at else 0,
                'worker_id': worker_id,
                'file_size': job.file_size,
                'complexity': job.complexity_score,
                'retries': job.retries
            }
            
            # Update global stats
            self.queue_stats['jobs_failed'] += 1
            
            logger.error(f"[{worker_id}] Upload job {job.job_id} failed after {job.max_retries} attempts: {error}")
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get comprehensive upload queue status and load balancing metrics"""
        return {
            'queue_info': {
                'max_workers': self.max_concurrent_uploads,
                'active_workers': len([w for w in self.worker_stats.values() if w['current_job']]),
                'total_workers': len(self.worker_tasks),
                'running': self.running
            },
            'load_metrics': {
                'current_load': self._calculate_current_load(),
                'active_uploads': len(self.active_uploads),
                'queue_size': self.priority_queue.qsize(),
                'load_threshold_high': self.load_threshold_high,
                'load_threshold_medium': self.load_threshold_medium
            },
            'job_statistics': self.queue_stats.copy(),
            'worker_performance': {
                worker_id: {
                    'jobs_processed': stats['jobs_processed'],
                    'average_upload_time': stats['average_upload_time'],
                    'average_speed_mbps': stats['average_upload_speed_mbps'],
                    'total_bytes_uploaded': stats['total_bytes_uploaded'],
                    'current_job': stats['current_job'],
                    'last_completed': stats['last_job_completed'].isoformat() if stats['last_job_completed'] else None
                }
                for worker_id, stats in self.worker_stats.items()
            },
            'active_upload_details': [
                {
                    'job_id': job.job_id,
                    'priority': job.priority.name,
                    'complexity': job.complexity_score,
                    'file_size_kb': job.file_size / 1024,
                    'estimated_duration': job.estimated_duration,
                    'processing_time': (datetime.now() - job.processing_started_at).total_seconds(),
                    'upload_type': job.upload_type,
                    'user_id': job.user_id
                }
                for job in self.active_uploads.values()
            ]
        }
    
    def get_upload_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get status of an upload job"""
        if job_id in self.active_uploads:
            return {
                'status': 'in_progress',
                'job': self.active_uploads[job_id],
                'queue_position': self._get_queue_position(job_id)
            }
        elif job_id in self.completed_uploads:
            return self.completed_uploads[job_id]
        else:
            return None
    
    def _get_queue_position(self, job_id: str) -> int:
        """Get position of job in queue (approximation)"""
        # This is an approximation since PriorityQueue doesn't expose position
        return self.queue.qsize()
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            'queue_size': self.queue.qsize(),
            'active_uploads': len(self.active_uploads),
            'completed_uploads': len(self.completed_uploads),
            'max_concurrent': self.max_concurrent_uploads,
            'running': self.running,
            'workers': len(self.workers),
            'deduplication_cache_size': len(self.upload_hashes)
        }
    
    async def clear_old_completed_jobs(self, max_age_hours: int = 24):
        """Clear old completed jobs to prevent memory buildup"""
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        
        jobs_to_remove = []
        for job_id, job_data in self.completed_uploads.items():
            if job_data['completed_at'].timestamp() < cutoff_time:
                jobs_to_remove.append(job_id)
        
        for job_id in jobs_to_remove:
            del self.completed_uploads[job_id]
        
        # Also clear old hash entries
        hash_entries_to_remove = []
        for image_hash, job_id in self.upload_hashes.items():
            if job_id not in self.completed_uploads and job_id not in self.active_uploads:
                # Job is no longer tracked, safe to remove hash
                hash_entries_to_remove.append(image_hash)
        
        for image_hash in hash_entries_to_remove:
            del self.upload_hashes[image_hash]
        
        if jobs_to_remove or hash_entries_to_remove:
            logger.info(f"Cleared {len(jobs_to_remove)} old completed jobs and {len(hash_entries_to_remove)} hash entries")