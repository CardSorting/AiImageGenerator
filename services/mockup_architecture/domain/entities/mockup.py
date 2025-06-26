"""
Mockup Entity - Core business object representing a generated mockup
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

from ..value_objects.mockup_status import MockupStatus
from ..value_objects.mockup_type import MockupType


@dataclass
class Mockup:
    """
    Mockup entity representing a generated product mockup in the domain layer
    Contains core business logic for mockup lifecycle management
    """
    
    id: str
    product_id: str
    mockup_type: MockupType
    status: MockupStatus
    image_data: Optional[bytes]
    generation_prompt: str
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: REDACTED_SECRET
    metadata: Optional[Dict[str, Any]]
    priority: int
    
    def __post_init__(self):
        """Validate business rules after initialization"""
        self._validate_business_rules()
    
    def _validate_business_rules(self):
        """Enforce domain business rules for mockups"""
        if not self.product_id:
            raise ValueError("Mockup must be associated with a product")
        
        if not self.generation_prompt or len(self.generation_prompt.strip()) == 0:
            raise ValueError("Mockup must have a generation prompt")
        
        if self.priority < 0:
            raise ValueError("Mockup priority cannot be negative")
        
        # Status-specific validations
        if self.status.is_successful() and not self.image_data:
            raise ValueError("Completed mockup must have image data")
        
        if self.status.status_type.value == "failed" and not self.error_message:
            raise ValueError("Failed mockup must have an error message")
    
    @classmethod
    def create_new(cls,
                   product_id: str,
                   mockup_type: MockupType,
                   generation_prompt: str,
                   priority: int = 5,
                   metadata: Optional[Dict[str, Any]] = None) -> 'Mockup':
        """
        Factory method to create a new mockup request
        """
        return cls(
            id=str(uuid.uuid4()),
            product_id=product_id,
            mockup_type=mockup_type,
            status=MockupStatus.pending(),
            image_data=None,
            generation_prompt=generation_prompt,
            created_at=datetime.utcnow(),
            completed_at=None,
            error_message=None,
            metadata=metadata or {},
            priority=priority
        )
    
    def start_processing(self):
        """Mark mockup as being processed"""
        if not self.status.can_transition_to(MockupStatus.processing()):
            raise ValueError(f"Cannot start processing mockup in status: {self.status}")
        self.status = MockupStatus.processing()
    
    def complete_successfully(self, image_data: bytes, completion_metadata: Optional[Dict[str, Any]] = None):
        """Mark mockup as completed successfully"""
        if not self.status.can_transition_to(MockupStatus.completed()):
            raise ValueError(f"Cannot complete mockup in status: {self.status}")
        
        self.status = MockupStatus.completed()
        self.image_data = image_data
        self.completed_at = datetime.utcnow()
        
        if completion_metadata:
            if self.metadata is None:
                self.metadata = {}
            self.metadata.update(completion_metadata)
    
    def fail_with_error(self, error_message: str):
        """Mark mockup as failed with error message"""
        if not self.status.can_transition_to(MockupStatus.failed()):
            raise ValueError(f"Cannot fail mockup in status: {self.status}")
        
        self.status = MockupStatus.failed()
        self.error_message = error_message
        self.completed_at = datetime.utcnow()
    
    def retry(self):
        """Reset mockup for retry"""
        if not self.status.can_transition_to(MockupStatus.pending()):
            raise ValueError("Can only retry failed mockups")
        
        self.status = MockupStatus.pending()
        self.error_message = None
        self.completed_at = None
        self.image_data = None
    
    def is_completed(self) -> bool:
        """Check if mockup is completed (successfully or failed)"""
        return self.status.is_terminal()
    
    def is_successful(self) -> bool:
        """Check if mockup completed successfully"""
        return self.status.is_successful()
    
    def get_processing_duration(self) -> Optional[float]:
        """Get processing duration in seconds"""
        if not self.completed_at:
            return None
        return (self.completed_at - self.created_at).total_seconds()
    
    def __eq__(self, other) -> bool:
        """Compare mockups by ID"""
        if not isinstance(other, Mockup):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on mockup ID"""
        return hash(self.id)
    
    def __lt__(self, other) -> bool:
        """Compare mockups by priority for queue ordering"""
        if not isinstance(other, Mockup):
            return NotImplemented
        # Lower priority number = higher priority in queue
        return self.priority < other.priority