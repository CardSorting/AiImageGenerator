"""
Mockup Request DTO - Data Transfer Object for mockup generation requests
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class MockupRequestDTO:
    """
    Data Transfer Object for mockup generation requests
    Represents the input data for mockup generation use case
    """
    
    product_id: str
    mockup_type_id: str
    user_id: int
    async_processing: bool = True
    priority: Optional[int] = None
    urgent: bool = False
    user_tier: str = "free"
    context_metadata: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        """Validate DTO after initialization"""
        if not self.product_id or not self.product_id.strip():
            raise ValueError("Product ID is required")
        
        if not self.mockup_type_id or not self.mockup_type_id.strip():
            raise ValueError("Mockup type ID is required")
        
        if self.user_id <= 0:
            raise ValueError("User ID must be positive")
        
        valid_tiers = ["free", "premium", "pro"]
        if self.user_tier not in valid_tiers:
            raise ValueError(f"Invalid user tier: {self.user_tier}")
        
        if self.priority is not None and (self.priority < 1 or self.priority > 10):
            raise ValueError("Priority must be between 1 and 10")
    
    @classmethod
    def create_standard(cls,
                       product_id: str,
                       user_id: int,
                       mockup_type_id: str = "product_showcase") -> 'MockupRequestDTO':
        """
        Create a standard mockup request with default settings
        
        Args:
            product_id: Product identifier
            user_id: User identifier
            mockup_type_id: Type of mockup to generate
            
        Returns:
            Standard mockup request DTO
        """
        return cls(
            product_id=product_id,
            mockup_type_id=mockup_type_id,
            user_id=user_id,
            async_processing=True
        )
    
    @classmethod
    def create_urgent(cls,
                     product_id: str,
                     user_id: int,
                     mockup_type_id: str,
                     user_tier: str = "pro") -> 'MockupRequestDTO':
        """
        Create an urgent mockup request with high priority
        
        Args:
            product_id: Product identifier
            user_id: User identifier
            mockup_type_id: Type of mockup to generate
            user_tier: User subscription tier
            
        Returns:
            Urgent mockup request DTO
        """
        return cls(
            product_id=product_id,
            mockup_type_id=mockup_type_id,
            user_id=user_id,
            async_processing=False,  # Process immediately
            urgent=True,
            user_tier=user_tier,
            priority=1
        )
    
    @classmethod
    def create_with_context(cls,
                          product_id: str,
                          user_id: int,
                          mockup_type_id: str,
                          context: Dict[str, Any]) -> 'MockupRequestDTO':
        """
        Create a mockup request with context metadata
        
        Args:
            product_id: Product identifier
            user_id: User identifier
            mockup_type_id: Type of mockup to generate
            context: Context metadata for generation
            
        Returns:
            Context-aware mockup request DTO
        """
        return cls(
            product_id=product_id,
            mockup_type_id=mockup_type_id,
            user_id=user_id,
            context_metadata=context
        )
    
    def with_priority(self, priority: int) -> 'MockupRequestDTO':
        """
        Create a copy with updated priority
        
        Args:
            priority: New priority value (1-10)
            
        Returns:
            New DTO with updated priority
        """
        return MockupRequestDTO(
            product_id=self.product_id,
            mockup_type_id=self.mockup_type_id,
            user_id=self.user_id,
            async_processing=self.async_processing,
            priority=priority,
            urgent=self.urgent,
            user_tier=self.user_tier,
            context_metadata=self.context_metadata,
            metadata=self.metadata
        )
    
    def with_metadata(self, metadata: Dict[str, Any]) -> 'MockupRequestDTO':
        """
        Create a copy with additional metadata
        
        Args:
            metadata: Additional metadata to include
            
        Returns:
            New DTO with merged metadata
        """
        merged_metadata = {}
        if self.metadata:
            merged_metadata.update(self.metadata)
        merged_metadata.update(metadata)
        
        return MockupRequestDTO(
            product_id=self.product_id,
            mockup_type_id=self.mockup_type_id,
            user_id=self.user_id,
            async_processing=self.async_processing,
            priority=self.priority,
            urgent=self.urgent,
            user_tier=self.user_tier,
            context_metadata=self.context_metadata,
            metadata=merged_metadata
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert DTO to dictionary representation
        
        Returns:
            Dictionary representation of the DTO
        """
        return {
            "product_id": self.product_id,
            "mockup_type_id": self.mockup_type_id,
            "user_id": self.user_id,
            "async_processing": self.async_processing,
            "priority": self.priority,
            "urgent": self.urgent,
            "user_tier": self.user_tier,
            "context_metadata": self.context_metadata,
            "metadata": self.metadata
        }