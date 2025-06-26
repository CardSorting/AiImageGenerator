"""
Aspect Ratio Value Object
Immutable representation of image aspect ratios with calculations
"""

from dataclasses import dataclass
from enum import Enum
from typing import Tuple
import math


class AspectRatioType(Enum):
    """Enumeration of supported aspect ratios"""
    WIDESCREEN = "16:9"
    PORTRAIT = "9:16"
    SQUARE = "1:1"
    ULTRAWIDE = "21:9"
    STANDARD = "4:3"


@dataclass(frozen=True)
class AspectRatio:
    """
    Value object representing an aspect ratio with mathematical operations
    Immutable and contains ratio-specific calculations
    """
    
    ratio_type: AspectRatioType
    
    def __post_init__(self):
        """Validate the aspect ratio type"""
        if not isinstance(self.ratio_type, AspectRatioType):
            raise ValueError(f"Invalid aspect ratio type: {self.ratio_type}")
    
    @classmethod
    def from_string(cls, ratio_str: str) -> 'AspectRatio':
        """Create AspectRatio from string value like '16:9'"""
        try:
            ratio_type = AspectRatioType(ratio_str)
            return cls(ratio_type)
        except ValueError:
            raise ValueError(f"Unknown aspect ratio: {ratio_str}")
    
    @classmethod
    def from_dimensions(cls, width: int, height: int) -> 'AspectRatio':
        """Create AspectRatio from width and height dimensions"""
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive")
        
        # Calculate ratio and find closest match
        calculated_ratio = width / height
        
        # Define tolerance for matching
        tolerance = 0.1
        
        ratio_values = {
            AspectRatioType.WIDESCREEN: 16/9,
            AspectRatioType.PORTRAIT: 9/16,
            AspectRatioType.SQUARE: 1/1,
            AspectRatioType.ULTRAWIDE: 21/9,
            AspectRatioType.STANDARD: 4/3
        }
        
        # Find closest match
        closest_ratio = None
        closest_diff = float('inf')
        
        for ratio_type, ratio_value in ratio_values.items():
            diff = abs(calculated_ratio - ratio_value)
            if diff < closest_diff and diff <= tolerance:
                closest_diff = diff
                closest_ratio = ratio_type
        
        if closest_ratio is None:
            raise ValueError(f"No matching aspect ratio found for {width}x{height}")
        
        return cls(closest_ratio)
    
    def get_ratio_tuple(self) -> Tuple[int, int]:
        """Get the ratio as a tuple of integers (width, height)"""
        ratio_tuples = {
            AspectRatioType.WIDESCREEN: (16, 9),
            AspectRatioType.PORTRAIT: (9, 16),
            AspectRatioType.SQUARE: (1, 1),
            AspectRatioType.ULTRAWIDE: (21, 9),
            AspectRatioType.STANDARD: (4, 3)
        }
        return ratio_tuples[self.ratio_type]
    
    def get_decimal_ratio(self) -> float:
        """Get the ratio as a decimal value (width/height)"""
        width, height = self.get_ratio_tuple()
        return width / height
    
    def calculate_dimensions(self, target_width: int) -> Tuple[int, int]:
        """Calculate height given target width while maintaining ratio"""
        if target_width <= 0:
            raise ValueError("Target width must be positive")
        
        ratio = self.get_decimal_ratio()
        height = int(target_width / ratio)
        return (target_width, height)
    
    def calculate_width_from_height(self, target_height: int) -> Tuple[int, int]:
        """Calculate width given target height while maintaining ratio"""
        if target_height <= 0:
            raise ValueError("Target height must be positive")
        
        ratio = self.get_decimal_ratio()
        width = int(target_height * ratio)
        return (width, target_height)
    
    def is_landscape(self) -> bool:
        """Check if aspect ratio is landscape (width > height)"""
        return self.get_decimal_ratio() > 1.0
    
    def is_portrait(self) -> bool:
        """Check if aspect ratio is portrait (height > width)"""
        return self.get_decimal_ratio() < 1.0
    
    def is_square(self) -> bool:
        """Check if aspect ratio is square (width == height)"""
        return abs(self.get_decimal_ratio() - 1.0) < 0.001
    
    def get_display_name(self) -> str:
        """Get human-readable display name"""
        display_names = {
            AspectRatioType.WIDESCREEN: "Widescreen (16:9)",
            AspectRatioType.PORTRAIT: "Portrait (9:16)",
            AspectRatioType.SQUARE: "Square (1:1)",
            AspectRatioType.ULTRAWIDE: "Ultrawide (21:9)",
            AspectRatioType.STANDARD: "Standard (4:3)"
        }
        return display_names.get(self.ratio_type, self.ratio_type.value)
    
    def get_orientation_description(self) -> str:
        """Get description of the orientation"""
        if self.is_landscape():
            return "Landscape"
        elif self.is_portrait():
            return "Portrait"
        else:
            return "Square"
    
    def is_compatible_with_category(self, category_type) -> bool:
        """Check if this aspect ratio is suitable for a product category"""
        from .product_category import ProductCategoryType
        
        # Define compatibility rules
        compatibility_map = {
            ProductCategoryType.PLAYMAT: {AspectRatioType.WIDESCREEN, AspectRatioType.ULTRAWIDE},
            ProductCategoryType.ATC: {AspectRatioType.PORTRAIT},
            ProductCategoryType.POSTER: {AspectRatioType.PORTRAIT, AspectRatioType.STANDARD, AspectRatioType.WIDESCREEN},
            ProductCategoryType.STICKER: {AspectRatioType.SQUARE, AspectRatioType.STANDARD},
            ProductCategoryType.CANVAS: {AspectRatioType.WIDESCREEN, AspectRatioType.STANDARD, AspectRatioType.SQUARE},
            ProductCategoryType.SHIRT: {AspectRatioType.SQUARE, AspectRatioType.PORTRAIT},
            ProductCategoryType.PINBACK_BUTTON: {AspectRatioType.SQUARE},
            ProductCategoryType.SWEATSHIRT: {AspectRatioType.SQUARE, AspectRatioType.PORTRAIT},
            ProductCategoryType.PHONE_CASE: {AspectRatioType.PORTRAIT, AspectRatioType.SQUARE},
            ProductCategoryType.NOTEBOOK: {AspectRatioType.STANDARD, AspectRatioType.PORTRAIT},
            ProductCategoryType.MUG: {AspectRatioType.WIDESCREEN, AspectRatioType.STANDARD},
            ProductCategoryType.HOODIE: {AspectRatioType.SQUARE, AspectRatioType.PORTRAIT},
            ProductCategoryType.BUSINESS_CARD: {AspectRatioType.WIDESCREEN, AspectRatioType.STANDARD},
            ProductCategoryType.INSTANT_FILM: {AspectRatioType.SQUARE, AspectRatioType.PORTRAIT},
            ProductCategoryType.GENERAL: set(AspectRatioType)  # All ratios supported
        }
        
        compatible_ratios = compatibility_map.get(category_type, set())
        return self.ratio_type in compatible_ratios
    
    @property
    def value(self) -> str:
        """Get string value of the aspect ratio"""
        return self.ratio_type.value
    
    def __str__(self) -> str:
        """String representation"""
        return self.get_display_name()
    
    def __eq__(self, other) -> bool:
        """Compare aspect ratios"""
        if not isinstance(other, AspectRatio):
            return False
        return self.ratio_type == other.ratio_type
    
    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries"""
        return hash(self.ratio_type)