"""
Content Safety Package

This package provides a scalable content safety system with configurable
word categories and pattern management for filtering user-generated content.

Components:
- WordCategories: Manages categorized word lists with JSON-based configuration
- PatternManager: Handles regex patterns, safe exceptions, and content rules
"""

from .word_categories import WordCategories
from .pattern_manager import PatternManager

__all__ = ['WordCategories', 'PatternManager']