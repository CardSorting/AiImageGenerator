"""
Content Safety Service using better-profanity library
"""
import logging
from typing import Tuple, Optional
from better_profanity import profanity

logger = logging.getLogger(__name__)

class ContentSafetyService:
    """Service for validating user prompts using better-profanity library"""
    
    def __init__(self):
        """Initialize the content safety service"""
        profanity.load_censor_words()
        
        # Add additional unsafe terms
        additional_unsafe_words = [
            "nude", "naked", "sex", "sexual", "porn", "erotic", "adult",
            "violence", "violent", "kill", "murder", "death", "suicide", "blood",
            "weapon", "gun", "bomb", "terrorist", "drug", "illegal"
        ]
        profanity.add_censor_words(additional_unsafe_words)
    
    def validate_prompt(self, prompt: str) -> Tuple[bool, REDACTED_SECRET]:
        """
        Validate prompt for safety
        
        Returns:
            (is_safe: bool, error_message: REDACTED_SECRET)
        """
        if not prompt or not prompt.strip():
            return False, "Prompt cannot be empty"
        
        if len(prompt) > 1000:
            return False, "Prompt too long (max 1000 characters)"
        
        if len(prompt.strip()) < 3:
            return False, "Prompt too short (minimum 3 characters)"
        
        if profanity.contains_profanity(prompt):
            return False, "Prompt contains inappropriate content"
        
        return True, None