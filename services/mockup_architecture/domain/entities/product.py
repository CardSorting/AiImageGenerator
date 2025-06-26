"""
Product Entity - Core business object representing a product in the domain
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

from ..value_objects.product_category import ProductCategory
from ..value_objects.aspect_ratio import AspectRatio


@dataclass
class Product:
    """
    Product entity representing a product in the domain layer
    Contains core business logic and invariants
    """
    
    id: str
    name: str
    category: ProductCategory
    aspect_ratio: AspectRatio
    image_data: bytes
    prompt: str
    user_id: int
    user_name: str
    price: float
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Validate business rules after initialization"""
        self._validate_business_rules()
    
    def _validate_business_rules(self):
        """Enforce domain business rules"""
        if not self.name or len(self.name.strip()) == 0:
            raise ValueError("Product name cannot be empty")
        
        if self.price < 0:
            raise ValueError("Product price cannot be negative")
        
        if not self.image_data:
            raise ValueError("Product must have image data")
        
        if not self.prompt or len(self.prompt.strip()) == 0:
            raise ValueError("Product must have a generation prompt")
    
    @classmethod
    def create_new(cls, 
                   name: str,
                   category: ProductCategory,
                   aspect_ratio: AspectRatio,
                   image_data: bytes,
                   prompt: str,
                   user_id: int,
                   user_name: str,
                   price: float,
                   metadata: Optional[Dict[str, Any]] = None) -> 'Product':
        """
        Factory method to create a new product with business validation
        """
        return cls(
            id=str(uuid.uuid4()),
            name=name,
            category=category,
            aspect_ratio=aspect_ratio,
            image_data=image_data,
            prompt=prompt,
            user_id=user_id,
            user_name=user_name,
            price=price,
            created_at=datetime.utcnow(),
            metadata=metadata or {}
        )
    
    def update_metadata(self, new_metadata: Dict[str, Any]):
        """Update product metadata while preserving existing data"""
        if self.metadata is None:
            self.metadata = {}
        self.metadata.update(new_metadata)
    
    def is_compatible_with_category(self, target_category: ProductCategory) -> bool:
        """Check if product can be used for target category"""
        return self.aspect_ratio.is_compatible_with_category(target_category.category_type)
    
    def get_display_name(self) -> str:
        """Get formatted display name for the product"""
        return f"{self.category.get_display_name()} - {self.name}"
    
    def __eq__(self, other) -> bool:
        """Compare products by ID"""
        if not isinstance(other, Product):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on product ID"""
        return hash(self.id)