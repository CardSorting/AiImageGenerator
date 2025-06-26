"""
Product Repository Interface - Domain layer data access abstraction
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from ..entities.product import Product
from ..value_objects.product_category import ProductCategory
from ..value_objects.aspect_ratio import AspectRatio


class ProductRepository(ABC):
    """
    Abstract repository interface for Product entities
    Defines data access operations without implementation details
    """
    
    @abstractmethod
    async def save(self, product: Product) -> Product:
        """
        Save a product entity
        
        Args:
            product: Product entity to save
            
        Returns:
            Saved product entity with updated metadata
        """
        pass
    
    @abstractmethod
    async def find_by_id(self, product_id: str) -> Optional[Product]:
        """
        Find a product by its ID
        
        Args:
            product_id: Unique product identifier
            
        Returns:
            Product entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def find_by_user_id(self, user_id: int, limit: int = 50) -> List[Product]:
        """
        Find products by user ID
        
        Args:
            user_id: User identifier
            limit: Maximum number of products to return
            
        Returns:
            List of product entities
        """
        pass
    
    @abstractmethod
    async def find_by_category(self, category: ProductCategory, limit: int = 50) -> List[Product]:
        """
        Find products by category
        
        Args:
            category: Product category
            limit: Maximum number of products to return
            
        Returns:
            List of product entities
        """
        pass
    
    @abstractmethod
    async def find_by_aspect_ratio(self, aspect_ratio: AspectRatio, limit: int = 50) -> List[Product]:
        """
        Find products by aspect ratio
        
        Args:
            aspect_ratio: Aspect ratio value object
            limit: Maximum number of products to return
            
        Returns:
            List of product entities
        """
        pass
    
    @abstractmethod
    async def find_compatible_products(self, 
                                     target_category: ProductCategory,
                                     user_id: Optional[int] = None,
                                     limit: int = 20) -> List[Product]:
        """
        Find products compatible with target category
        
        Args:
            target_category: Target product category
            user_id: Optional user ID to filter by
            limit: Maximum number of products to return
            
        Returns:
            List of compatible product entities
        """
        pass
    
    @abstractmethod
    async def search_by_prompt(self, 
                             search_terms: str,
                             user_id: Optional[int] = None,
                             limit: int = 20) -> List[Product]:
        """
        Search products by prompt text
        
        Args:
            search_terms: Search terms to match against prompts
            user_id: Optional user ID to filter by
            limit: Maximum number of products to return
            
        Returns:
            List of matching product entities
        """
        pass
    
    @abstractmethod
    async def get_user_statistics(self, user_id: int) -> Dict[str, Any]:
        """
        Get statistics for a user's products
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary containing user product statistics
        """
        pass
    
    @abstractmethod
    async def delete(self, product_id: str) -> bool:
        """
        Delete a product by ID
        
        Args:
            product_id: Product identifier
            
        Returns:
            True if deleted successfully, False otherwise
        """
        pass
    
    @abstractmethod
    async def exists(self, product_id: str) -> bool:
        """
        Check if a product exists
        
        Args:
            product_id: Product identifier
            
        Returns:
            True if product exists, False otherwise
        """
        pass
    
    @abstractmethod
    async def count_by_user(self, user_id: int) -> int:
        """
        Count total products for a user
        
        Args:
            user_id: User identifier
            
        Returns:
            Total number of products for the user
        """
        pass
    
    @abstractmethod
    async def get_recent_products(self, 
                                days: int = 7, 
                                limit: int = 50) -> List[Product]:
        """
        Get recently created products
        
        Args:
            days: Number of days to look back
            limit: Maximum number of products to return
            
        Returns:
            List of recent product entities
        """
        pass