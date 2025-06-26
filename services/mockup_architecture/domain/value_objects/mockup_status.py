"""
Mockup Status Value Object
Immutable representation of mockup processing status
"""

from enum import Enum
from dataclasses import dataclass


class MockupStatusType(Enum):
    """Enumeration of mockup processing statuses"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class MockupStatus:
    """
    Value object representing mockup processing status
    Immutable and contains status-specific business logic
    """
    
    status_type: MockupStatusType
    
    def __post_init__(self):
        """Validate the status type"""
        if not isinstance(self.status_type, MockupStatusType):
            raise ValueError(f"Invalid status type: {self.status_type}")
    
    @classmethod
    def pending(cls) -> 'MockupStatus':
        """Create pending status"""
        return cls(MockupStatusType.PENDING)
    
    @classmethod
    def processing(cls) -> 'MockupStatus':
        """Create processing status"""
        return cls(MockupStatusType.PROCESSING)
    
    @classmethod
    def completed(cls) -> 'MockupStatus':
        """Create completed status"""
        return cls(MockupStatusType.COMPLETED)
    
    @classmethod
    def failed(cls) -> 'MockupStatus':
        """Create failed status"""
        return cls(MockupStatusType.FAILED)
    
    @classmethod
    def cancelled(cls) -> 'MockupStatus':
        """Create cancelled status"""
        return cls(MockupStatusType.CANCELLED)
    
    def is_terminal(self) -> bool:
        """Check if status is terminal (no further transitions possible)"""
        terminal_statuses = {
            MockupStatusType.COMPLETED,
            MockupStatusType.FAILED,
            MockupStatusType.CANCELLED
        }
        return self.status_type in terminal_statuses
    
    def is_processing(self) -> bool:
        """Check if status indicates active processing"""
        return self.status_type == MockupStatusType.PROCESSING
    
    def is_successful(self) -> bool:
        """Check if status indicates successful completion"""
        return self.status_type == MockupStatusType.COMPLETED
    
    def can_transition_to(self, new_status: 'MockupStatus') -> bool:
        """Check if transition to new status is valid"""
        valid_transitions = {
            MockupStatusType.PENDING: {
                MockupStatusType.PROCESSING,
                MockupStatusType.CANCELLED
            },
            MockupStatusType.PROCESSING: {
                MockupStatusType.COMPLETED,
                MockupStatusType.FAILED,
                MockupStatusType.CANCELLED
            },
            MockupStatusType.FAILED: {
                MockupStatusType.PENDING  # Retry
            },
            # Terminal states cannot transition
            MockupStatusType.COMPLETED: set(),
            MockupStatusType.CANCELLED: set()
        }
        
        allowed_transitions = valid_transitions.get(self.status_type, set())
        return new_status.status_type in allowed_transitions
    
    def get_display_name(self) -> str:
        """Get human-readable display name"""
        display_names = {
            MockupStatusType.PENDING: "Pending",
            MockupStatusType.PROCESSING: "Processing",
            MockupStatusType.COMPLETED: "Completed",
            MockupStatusType.FAILED: "Failed",
            MockupStatusType.CANCELLED: "Cancelled"
        }
        return display_names.get(self.status_type, self.status_type.value.title())
    
    def get_color_code(self) -> str:
        """Get color code for UI display"""
        color_codes = {
            MockupStatusType.PENDING: "#FFA500",     # Orange
            MockupStatusType.PROCESSING: "#0066CC",  # Blue
            MockupStatusType.COMPLETED: "#00AA00",   # Green
            MockupStatusType.FAILED: "#CC0000",      # Red
            MockupStatusType.CANCELLED: "#888888"    # Gray
        }
        return color_codes.get(self.status_type, "#000000")
    
    @property
    def value(self) -> str:
        """Get string value of the status"""
        return self.status_type.value
    
    def __str__(self) -> str:
        """String representation"""
        return self.get_display_name()
    
    def __eq__(self, other) -> bool:
        """Compare statuses"""
        if not isinstance(other, MockupStatus):
            return False
        return self.status_type == other.status_type
    
    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries"""
        return hash(self.status_type)