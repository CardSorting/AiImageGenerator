"""
Product Category Value Object
Immutable representation of product categories with business rules
"""

from enum import Enum
from typing import List, Set
from dataclasses import dataclass


class ProductCategoryType(Enum):
    """Enumeration of all supported product categories"""
    PLAYMAT = "playmat"
    ATC = "atc"
    POSTER = "poster"
    STICKER = "sticker"
    CANVAS = "canvas"
    SHIRT = "shirt"
    PINBACK_BUTTON = "pinback_button"
    SWEATSHIRT = "sweatshirt"
    PHONE_CASE = "phone_case"
    NOTEBOOK = "notebook"
    MUG = "mug"
    HOODIE = "hoodie"
    BUSINESS_CARD = "business_card"
    INSTANT_FILM = "instant_film"
    GENERAL = "general"


@dataclass(frozen=True)
class ProductCategory:
    """
    Value object representing a product category with business rules
    Immutable and contains category-specific business logic
    """
    
    category_type: ProductCategoryType
    
    def __post_init__(self):
        """Validate the category type"""
        if not isinstance(self.category_type, ProductCategoryType):
            raise ValueError(f"Invalid category type: {self.category_type}")
    
    @classmethod
    def from_string(cls, category_str: str) -> 'ProductCategory':
        """Create ProductCategory from string value"""
        try:
            category_type = ProductCategoryType(category_str.lower())
            return cls(category_type)
        except ValueError:
            raise ValueError(f"Unknown product category: {category_str}")
    
    def get_display_name(self) -> str:
        """Get human-readable display name"""
        display_names = {
            ProductCategoryType.PLAYMAT: "Gaming Playmat",
            ProductCategoryType.ATC: "Artist Trading Card",
            ProductCategoryType.POSTER: "Poster Print",
            ProductCategoryType.STICKER: "Vinyl Sticker",
            ProductCategoryType.CANVAS: "Canvas Print",
            ProductCategoryType.SHIRT: "T-Shirt",
            ProductCategoryType.PINBACK_BUTTON: "Pinback Button",
            ProductCategoryType.SWEATSHIRT: "Sweatshirt",
            ProductCategoryType.PHONE_CASE: "Phone Case",
            ProductCategoryType.NOTEBOOK: "Notebook",
            ProductCategoryType.MUG: "Coffee Mug",
            ProductCategoryType.HOODIE: "Hoodie",
            ProductCategoryType.BUSINESS_CARD: "Business Card",
            ProductCategoryType.INSTANT_FILM: "Instant Film Print",
            ProductCategoryType.GENERAL: "General Product"
        }
        return display_names.get(self.category_type, self.category_type.value.title())
    
    def is_apparel(self) -> bool:
        """Check if category is apparel/clothing"""
        apparel_categories = {
            ProductCategoryType.SHIRT,
            ProductCategoryType.SWEATSHIRT,
            ProductCategoryType.HOODIE
        }
        return self.category_type in apparel_categories
    
    def is_print_media(self) -> bool:
        """Check if category is print media"""
        print_categories = {
            ProductCategoryType.POSTER,
            ProductCategoryType.CANVAS,
            ProductCategoryType.BUSINESS_CARD,
            ProductCategoryType.INSTANT_FILM
        }
        return self.category_type in print_categories
    
    def is_accessory(self) -> bool:
        """Check if category is an accessory"""
        accessory_categories = {
            ProductCategoryType.PINBACK_BUTTON,
            ProductCategoryType.PHONE_CASE,
            ProductCategoryType.STICKER
        }
        return self.category_type in accessory_categories
    
    def is_home_office(self) -> bool:
        """Check if category is home/office item"""
        home_office_categories = {
            ProductCategoryType.NOTEBOOK,
            ProductCategoryType.MUG
        }
        return self.category_type in home_office_categories
    
    def is_gaming_related(self) -> bool:
        """Check if category is gaming-related"""
        gaming_categories = {
            ProductCategoryType.PLAYMAT,
            ProductCategoryType.ATC
        }
        return self.category_type in gaming_categories
    
    def get_typical_price_range(self) -> tuple[float, float]:
        """Get typical price range for this category"""
        price_ranges = {
            ProductCategoryType.PLAYMAT: (30.0, 40.0),
            ProductCategoryType.ATC: (5.0, 15.0),
            ProductCategoryType.POSTER: (15.0, 30.0),
            ProductCategoryType.STICKER: (2.0, 8.0),
            ProductCategoryType.CANVAS: (25.0, 60.0),
            ProductCategoryType.SHIRT: (20.0, 35.0),
            ProductCategoryType.PINBACK_BUTTON: (3.0, 8.0),
            ProductCategoryType.SWEATSHIRT: (30.0, 45.0),
            ProductCategoryType.PHONE_CASE: (15.0, 25.0),
            ProductCategoryType.NOTEBOOK: (12.0, 20.0),
            ProductCategoryType.MUG: (15.0, 25.0),
            ProductCategoryType.HOODIE: (35.0, 50.0),
            ProductCategoryType.BUSINESS_CARD: (25.0, 40.0),
            ProductCategoryType.INSTANT_FILM: (10.0, 18.0),
            ProductCategoryType.GENERAL: (10.0, 50.0)
        }
        return price_ranges.get(self.category_type, (10.0, 50.0))
    
    def get_compatible_categories(self) -> Set['ProductCategory']:
        """Get categories that are compatible for cross-promotion"""
        compatibility_map = {
            ProductCategoryType.PLAYMAT: {ProductCategoryType.ATC},
            ProductCategoryType.ATC: {ProductCategoryType.PLAYMAT, ProductCategoryType.STICKER},
            ProductCategoryType.SHIRT: {ProductCategoryType.HOODIE, ProductCategoryType.SWEATSHIRT},
            ProductCategoryType.HOODIE: {ProductCategoryType.SHIRT, ProductCategoryType.SWEATSHIRT},
            ProductCategoryType.SWEATSHIRT: {ProductCategoryType.SHIRT, ProductCategoryType.HOODIE},
            ProductCategoryType.STICKER: {ProductCategoryType.PHONE_CASE, ProductCategoryType.NOTEBOOK},
            ProductCategoryType.PHONE_CASE: {ProductCategoryType.STICKER},
            ProductCategoryType.NOTEBOOK: {ProductCategoryType.MUG, ProductCategoryType.STICKER},
            ProductCategoryType.MUG: {ProductCategoryType.NOTEBOOK}
        }
        
        compatible_types = compatibility_map.get(self.category_type, set())
        return {ProductCategory(cat_type) for cat_type in compatible_types}
    
    @property
    def value(self) -> str:
        """Get string value of the category"""
        return self.category_type.value
    
    def __str__(self) -> str:
        """String representation"""
        return self.get_display_name()
    
    def __eq__(self, other) -> bool:
        """Compare categories"""
        if not isinstance(other, ProductCategory):
            return False
        return self.category_type == other.category_type
    
    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries"""
        return hash(self.category_type)