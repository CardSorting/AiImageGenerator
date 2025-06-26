"""
Mockup Repository Interface - Domain layer data access abstraction
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from ..entities.mockup import Mockup
from ..value_objects.mockup_status import MockupStatus
from ..value_objects.mockup_type import MockupType


class MockupRepository(ABC):
    """
    Abstract repository interface for Mockup entities
    Defines data access operations without implementation details
    """
    
    @abstractmethod
    async def save(self, mockup: Mockup) -> Mockup:
        """
        Save a mockup entity
        
        Args:
            mockup: Mockup entity to save
            
        Returns:
            Saved mockup entity with updated metadata
        """
        pass
    
    @abstractmethod
    async def find_by_id(self, mockup_id: str) -> Optional[Mockup]:
        """
        Find a mockup by its ID
        
        Args:
            mockup_id: Unique mockup identifier
            
        Returns:
            Mockup entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def find_by_product_id(self, product_id: str) -> List[Mockup]:
        """
        Find all mockups for a product
        
        Args:
            product_id: Product identifier
            
        Returns:
            List of mockup entities for the product
        """
        pass
    
    @abstractmethod
    async def find_by_status(self, status: MockupStatus, limit: int = 50) -> List[Mockup]:
        """
        Find mockups by status
        
        Args:
            status: Mockup status
            limit: Maximum number of mockups to return
            
        Returns:
            List of mockup entities with the specified status
        """
        pass
    
    @abstractmethod
    async def find_pending_by_priority(self, limit: int = 10) -> List[Mockup]:
        """
        Find pending mockups ordered by priority
        
        Args:
            limit: Maximum number of mockups to return
            
        Returns:
            List of pending mockup entities ordered by priority
        """
        pass
    
    @abstractmethod
    async def find_by_type(self, mockup_type: MockupType, limit: int = 50) -> List[Mockup]:
        """
        Find mockups by type
        
        Args:
            mockup_type: Mockup type
            limit: Maximum number of mockups to return
            
        Returns:
            List of mockup entities of the specified type
        """
        pass
    
    @abstractmethod
    async def find_failed_for_retry(self, 
                                  max_retry_attempts: int = 3,
                                  limit: int = 20) -> List[Mockup]:
        """
        Find failed mockups eligible for retry
        
        Args:
            max_retry_attempts: Maximum retry attempts allowed
            limit: Maximum number of mockups to return
            
        Returns:
            List of failed mockup entities eligible for retry
        """
        pass
    
    @abstractmethod
    async def get_processing_statistics(self) -> Dict[str, Any]:
        """
        Get mockup processing statistics
        
        Returns:
            Dictionary containing processing statistics
        """
        pass
    
    @abstractmethod
    async def get_user_mockup_count(self, user_id: int) -> int:
        """
        Get total mockup count for a user
        
        Args:
            user_id: User identifier
            
        Returns:
            Total number of mockups for the user
        """
        pass
    
    @abstractmethod
    async def delete(self, mockup_id: str) -> bool:
        """
        Delete a mockup by ID
        
        Args:
            mockup_id: Mockup identifier
            
        Returns:
            True if deleted successfully, False otherwise
        """
        pass
    
    @abstractmethod
    async def cleanup_old_mockups(self, days_old: int = 30) -> int:
        """
        Clean up old completed/failed mockups
        
        Args:
            days_old: Age threshold in days
            
        Returns:
            Number of mockups cleaned up
        """
        pass
    
    @abstractmethod
    async def update_status(self, mockup_id: str, new_status: MockupStatus) -> bool:
        """
        Update mockup status
        
        Args:
            mockup_id: Mockup identifier
            new_status: New status to set
            
        Returns:
            True if updated successfully, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_average_processing_time(self, 
                                        mockup_type: Optional[MockupType] = None) -> float:
        """
        Get average processing time for mockups
        
        Args:
            mockup_type: Optional type filter
            
        Returns:
            Average processing time in seconds
        """
        pass
    
    @abstractmethod
    async def find_by_date_range(self, 
                               start_date: Any,
                               end_date: Any,
                               limit: int = 100) -> List[Mockup]:
        """
        Find mockups within date range
        
        Args:
            start_date: Start date
            end_date: End date
            limit: Maximum number of mockups to return
            
        Returns:
            List of mockup entities within the date range
        """
        pass