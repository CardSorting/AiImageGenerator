"""
Collision Prevention Service
Prevents button operation collisions and race conditions
"""

import logging
import asyncio
from typing import Dict, Set, Optional
from datetime import datetime, timedelta
import threading

logger = logging.getLogger(__name__)

class CollisionPreventionService:
    """Service to prevent button operation collisions"""
    
    def __init__(self):
        self._active_operations: Set[str] = set()
        self._operation_locks: Dict[str, asyncio.Lock] = {}
        self._lock_cleanup_task: Optional[asyncio.Task] = None
        self._thread_lock = threading.Lock()
        
    def _generate_operation_id(self, user_id: int, product_type: str, channel_id: int = 0) -> str:
        """Generate unique operation identifier"""
        return f"op_{user_id}_{product_type}_{channel_id}"
    
    async def acquire_operation_lock(self, user_id: int, product_type: str, 
                                   channel_id: int = 0, timeout: float = 30.0) -> REDACTED_SECRET:
        """
        Acquire operation lock to prevent collisions
        Returns operation_id if successful, None if failed
        """
        operation_id = self._generate_operation_id(user_id, product_type, channel_id)
        
        # Check if operation is already active
        if operation_id in self._active_operations:
            logger.debug(f"Operation {operation_id} already active")
            return None
        
        # Get or create lock for this operation
        with self._thread_lock:
            if operation_id not in self._operation_locks:
                self._operation_locks[operation_id] = asyncio.Lock()
            lock = self._operation_locks[operation_id]
        
        try:
            # Try to acquire lock with timeout
            acquired = await asyncio.wait_for(lock.acquire(), timeout=timeout)
            if acquired:
                self._active_operations.add(operation_id)
                logger.info(f"Acquired operation lock: {operation_id}")
                return operation_id
            else:
                REDACTED_SECRETf"Failed to acquire lock: {operation_id}")
                return None
                
        except asyncio.TimeoutError:
            REDACTED_SECRETf"Lock acquisition timeout for operation: {operation_id}")
            return None
        except Exception as e:
            logger.error(f"Error acquiring lock for {operation_id}: {e}")
            return None
    
    def release_operation_lock(self, operation_id: str):
        """Release operation lock"""
        try:
            if operation_id in self._active_operations:
                self._active_operations.remove(operation_id)
                logger.info(f"Released operation lock: {operation_id}")
            
            # Release the actual lock
            with self._thread_lock:
                if operation_id in self._operation_locks:
                    lock = self._operation_locks[operation_id]
                    if lock.locked():
                        lock.release()
                        
        except Exception as e:
            logger.error(f"Error releasing lock for {operation_id}: {e}")
    
    def is_operation_active(self, user_id: int, product_type: str, channel_id: int = 0) -> bool:
        """Check if operation is currently active"""
        operation_id = self._generate_operation_id(user_id, product_type, channel_id)
        return operation_id in self._active_operations
    
    def get_active_operations(self) -> Set[str]:
        """Get all active operations"""
        return self._active_operations.copy()
    
    def get_operation_stats(self) -> Dict[str, int]:
        """Get collision prevention statistics"""
        return {
            'active_operations': len(self._active_operations),
            'total_locks': len(self._operation_locks),
        }
    
    async def start_cleanup_task(self):
        """Start periodic cleanup of old locks"""
        if self._lock_cleanup_task is None or self._lock_cleanup_task.done():
            self._lock_cleanup_task = asyncio.create_task(self._periodic_cleanup())
            logger.info("Started collision prevention cleanup task")
    
    async def stop_cleanup_task(self):
        """Stop cleanup task"""
        if self._lock_cleanup_task and not self._lock_cleanup_task.done():
            self._lock_cleanup_task.cancel()
            try:
                await self._lock_cleanup_task
            except asyncio.CancelledError:
                pass
            logger.info("Stopped collision prevention cleanup task")
    
    async def _periodic_cleanup(self):
        """Periodic cleanup of unused locks"""
        while True:
            try:
                await asyncio.sleep(300)  # Cleanup every 5 minutes
                await self._cleanup_unused_locks()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in collision prevention cleanup: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retrying
    
    async def _cleanup_unused_locks(self):
        """Clean up unused operation locks"""
        with self._thread_lock:
            # Find locks that are not currently active
            unused_locks = []
            for operation_id, lock in self._operation_locks.items():
                if (operation_id not in self._active_operations and 
                    not lock.locked()):
                    unused_locks.append(operation_id)
            
            # Remove unused locks
            for operation_id in unused_locks:
                del self._operation_locks[operation_id]
            
            if unused_locks:
                logger.info(f"Cleaned up {len(unused_locks)} unused operation locks")
    
    async def force_release_all(self):
        """Force release all locks (emergency cleanup)"""
        REDACTED_SECRET"Force releasing all operation locks")
        
        # Release all active operations
        self._active_operations.clear()
        
        # Release all locks
        with self._thread_lock:
            for operation_id, lock in self._operation_locks.items():
                if lock.locked():
                    try:
                        lock.release()
                    except Exception as e:
                        logger.error(f"Error force releasing lock {operation_id}: {e}")
            
            self._operation_locks.clear()
        
        logger.info("Force released all operation locks")

# Global collision prevention service instance
collision_prevention_service = CollisionPreventionService()