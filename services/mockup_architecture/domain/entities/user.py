"""
User Entity - Core business object representing a user in the domain
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class User:
    """
    User entity representing a user in the domain layer
    Contains user-specific business logic and behavior tracking
    """
    
    id: int
    name: str
    created_at: datetime
    last_active: datetime
    total_generations: int
    total_mockups: int
    preferences: Optional[Dict[str, Any]]
    subscription_tier: str
    
    def __post_init__(self):
        """Validate business rules after initialization"""
        self._validate_business_rules()
    
    def _validate_business_rules(self):
        """Enforce domain business rules for users"""
        if self.id <= 0:
            raise ValueError("User ID must be positive")
        
        if not self.name or len(self.name.strip()) == 0:
            raise ValueError("User name cannot be empty")
        
        if self.total_generations < 0:
            raise ValueError("Total generations cannot be negative")
        
        if self.total_mockups < 0:
            raise ValueError("Total mockups cannot be negative")
        
        valid_tiers = ["free", "premium", "pro"]
        if self.subscription_tier not in valid_tiers:
            raise ValueError(f"Invalid subscription tier: {self.subscription_tier}")
    
    @classmethod
    def create_new(cls, 
                   user_id: int,
                   name: str,
                   subscription_tier: str = "free",
                   preferences: Optional[Dict[str, Any]] = None) -> 'User':
        """
        Factory method to create a new user
        """
        now = datetime.utcnow()
        return cls(
            id=user_id,
            name=name,
            created_at=now,
            last_active=now,
            total_generations=0,
            total_mockups=0,
            preferences=preferences or {},
            subscription_tier=subscription_tier
        )
    
    def record_generation(self):
        """Record a new image generation"""
        self.total_generations += 1
        self.last_active = datetime.utcnow()
    
    def record_mockup(self):
        """Record a new mockup generation"""
        self.total_mockups += 1
        self.last_active = datetime.utcnow()
    
    def update_preferences(self, new_preferences: Dict[str, Any]):
        """Update user preferences"""
        if self.preferences is None:
            self.preferences = {}
        self.preferences.update(new_preferences)
    
    def upgrade_subscription(self, new_tier: str):
        """Upgrade user subscription tier"""
        valid_tiers = ["free", "premium", "pro"]
        if new_tier not in valid_tiers:
            raise ValueError(f"Invalid subscription tier: {new_tier}")
        
        tier_hierarchy = {"free": 0, "premium": 1, "pro": 2}
        if tier_hierarchy[new_tier] <= tier_hierarchy[self.subscription_tier]:
            raise ValueError(f"Cannot downgrade from {self.subscription_tier} to {new_tier}")
        
        self.subscription_tier = new_tier
    
    def get_generation_rate_limit(self) -> int:
        """Get rate limit based on subscription tier"""
        limits = {
            "free": 3,
            "premium": 10,
            "pro": 50
        }
        return limits.get(self.subscription_tier, 3)
    
    def get_mockup_rate_limit(self) -> int:
        """Get mockup rate limit based on subscription tier"""
        limits = {
            "free": 2,
            "premium": 5,
            "pro": 20
        }
        return limits.get(self.subscription_tier, 2)
    
    def can_access_premium_features(self) -> bool:
        """Check if user can access premium features"""
        return self.subscription_tier in ["premium", "pro"]
    
    def get_priority_boost(self) -> int:
        """Get priority boost for queue processing"""
        boosts = {
            "free": 0,
            "premium": -2,  # Higher priority (lower number)
            "pro": -5
        }
        return boosts.get(self.subscription_tier, 0)
    
    def is_active_user(self, days_threshold: int = 30) -> bool:
        """Check if user is considered active"""
        if not self.last_active:
            return False
        
        days_since_active = (datetime.utcnow() - self.last_active).days
        return days_since_active <= days_threshold
    
    def __eq__(self, other) -> bool:
        """Compare users by ID"""
        if not isinstance(other, User):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on user ID"""
        return hash(self.id)