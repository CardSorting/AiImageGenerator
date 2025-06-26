"""
WordPress Upload Queue - Dedicated queue for WordPress media uploads
Prevents collisions and implements proper concurrency control for image uploads
"""
import asyncio
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional, List
import hashlib

logger = logging.getLogger(__name__)

@dataclass
class UploadJob:
    """Data class for WordPress upload jobs"""
    job_id: str
    image_bytes: bytes
    filename: str
    alt_text: REDACTED_SECRET
    title: REDACTED_SECRET
    user_id: int
    user_name: str
    upload_type: str  # "original", "mockup", "product"
    created_at: datetime
    retries: int = 0
    max_retries: int = 3
    priority: int = 1  # Lower number = higher priority

class WordPressUploadQueue:
    """
    Dedicated queue for WordPress media uploads with collision prevention
    Implements proper concurrency control and deduplication
    """
    
    def __init__(self, wordpress_media_service, max_concurrent_uploads: int = 2):
        """
        Initialize WordPress upload queue
        
        Args:
            wordpress_media_service: WordPress media service instance
            max_concurrent_uploads: Maximum concurrent upload operations
        """
        self.wordpress_service = wordpress_media_service
        self.max_concurrent_uploads = max_concurrent_uploads
        self.queue = asyncio.PriorityQueue()
        self.running = False
        self.workers = []
        self.active_uploads: Dict[str, UploadJob] = {}
        self.completed_uploads: Dict[str, Dict[str, Any]] = {}
        self.upload_semaphore = asyncio.Semaphore(max_concurrent_uploads)
        self.upload_hashes: Dict[str, str] = {}  # Hash -> job_id mapping for deduplication
        
        logger.info(f"WordPress upload queue initialized with max {max_concurrent_uploads} concurrent uploads")
    
    async def start(self):
        """Start the upload queue workers"""
        if self.running:
            return
        
        self.running = True
        
        # Start worker tasks
        for i in range(self.max_concurrent_uploads):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self.workers.append(worker)
        
        logger.info("WordPress upload queue workers started")
    
    async def stop(self):
        """Stop the upload queue workers"""
        self.running = False
        
        # Cancel all workers
        for worker in self.workers:
            worker.cancel()
        
        # Wait for workers to finish
        await asyncio.gather(*self.workers, return_exceptions=True)
        self.workers.clear()
        
        logger.info("WordPress upload queue workers stopped")
    
    async def add_upload_job(self, image_bytes: bytes, filename: str, 
                           user_id: int, user_name: str, upload_type: str = "original",
                           alt_text: REDACTED_SECRET = None, title: REDACTED_SECRET = None,
                           priority: int = 1) -> str:
        """
        Add upload job to queue with deduplication
        
        Args:
            image_bytes: Image data
            filename: Desired filename
            user_id: Discord user ID
            user_name: Discord user name
            upload_type: Type of upload (original, mockup, product)
            alt_text: Alt text for accessibility
            title: Image title
            priority: Upload priority (lower = higher priority)
            
        Returns:
            Job ID for tracking
        """
        # Generate hash for deduplication
        image_hash = hashlib.sha256(image_bytes).hexdigest()
        
        # Check if identical image is already uploaded or in progress
        if image_hash in self.upload_hashes:
            existing_job_id = self.upload_hashes[image_hash]
            logger.info(f"Duplicate image detected, returning existing job: {existing_job_id}")
            return existing_job_id
        
        # Create unique job ID
        job_id = f"wp_upload_{uuid.uuid4().hex[:8]}"
        
        # Create upload job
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
            priority=priority
        )
        
        # Add to deduplication tracking
        self.upload_hashes[image_hash] = job_id
        
        # Add to priority queue (priority, timestamp, job)
        await self.queue.put((priority, datetime.now().timestamp(), job))
        
        logger.info(f"Added {upload_type} upload job to queue: {job_id}")
        return job_id
    
    async def _worker(self, worker_name: str):
        """Background worker to process upload jobs"""
        logger.info(f"WordPress upload worker {worker_name} started")
        
        while self.running:
            try:
                # Wait for job with timeout
                priority, timestamp, job = await asyncio.wait_for(
                    self.queue.get(), timeout=1.0
                )
                
                # Acquire semaphore to limit concurrent uploads
                async with self.upload_semaphore:
                    # Add to active uploads
                    self.active_uploads[job.job_id] = job
                    
                    # Process the upload
                    await self._process_upload_job(job, worker_name)
                    
                    # Remove from active uploads
                    if job.job_id in self.active_uploads:
                        del self.active_uploads[job.job_id]
                
            except asyncio.TimeoutError:
                # No job available, continue
                continue
            except Exception as e:
                logger.error(f"Error in WordPress upload worker {worker_name}: {e}")
                await asyncio.sleep(1)
        
        logger.info(f"WordPress upload worker {worker_name} stopped")
    
    async def _process_upload_job(self, job: UploadJob, worker_name: str):
        """Process a single upload job"""
        try:
            logger.info(f"[{worker_name}] Processing upload job: {job.job_id} ({job.upload_type})")
            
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
                self.completed_uploads[job.job_id] = {
                    'status': 'success',
                    'result': result,
                    'upload_type': job.upload_type,
                    'completed_at': datetime.now(),
                    'worker': worker_name
                }
                logger.info(f"[{worker_name}] Successfully uploaded {job.upload_type}: {result.get('id')}")
            else:
                # Failed - handle retry or mark as failed
                await self._handle_upload_failure(job, "WordPress upload failed", worker_name)
                
        except Exception as e:
            await self._handle_upload_failure(job, str(e), worker_name)
    
    async def _handle_upload_failure(self, job: UploadJob, error: str, worker_name: str):
        """Handle upload failure with retry logic"""
        job.retries += 1
        
        if job.retries < job.max_retries:
            REDACTED_SECRETf"[{worker_name}] Upload job {job.job_id} failed (attempt {job.retries}), retrying: {error}")
            
            # Exponential backoff
            await asyncio.sleep(2 ** job.retries)
            
            # Re-queue with lower priority
            await self.queue.put((job.priority + job.retries, datetime.now().timestamp(), job))
        else:
            # Max retries reached
            self.completed_uploads[job.job_id] = {
                'status': 'failed',
                'error': error,
                'upload_type': job.upload_type,
                'completed_at': datetime.now(),
                'retries': job.retries,
                'worker': worker_name
            }
            logger.error(f"[{worker_name}] Upload job {job.job_id} failed after {job.retries} retries: {error}")
    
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