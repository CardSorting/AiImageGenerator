"""
Mockup Type Value Object
Immutable representation of different mockup generation types
"""

from enum import Enum
from dataclasses import dataclass
from typing import Set


class MockupTypeCategory(Enum):
    """Enumeration of mockup type categories"""
    PRODUCT_SHOWCASE = "product_showcase"
    LIFESTYLE = "lifestyle"
    COLLECTION = "collection"
    CONTEXT = "context"
    PROFESSIONAL = "professional"
    ARTISTIC = "artistic"


@dataclass(frozen=True)
class MockupType:
    """
    Value object representing a specific type of mockup generation
    Immutable and contains type-specific business logic
    """
    
    type_id: str
    display_name: str
    category: MockupTypeCategory
    description: str
    
    def __post_init__(self):
        """Validate the mockup type"""
        if not self.type_id or not self.type_id.strip():
            raise ValueError("Mockup type ID cannot be empty")
        
        if not self.display_name or not self.display_name.strip():
            raise ValueError("Display name cannot be empty")
        
        if not isinstance(self.category, MockupTypeCategory):
            raise ValueError(f"Invalid category: {self.category}")
        
        if not self.description or not self.description.strip():
            raise ValueError("Description cannot be empty")
    
    @classmethod
    def product_showcase(cls) -> 'MockupType':
        """Create product showcase mockup type"""
        return cls(
            type_id="product_showcase",
            display_name="Product Showcase",
            category=MockupTypeCategory.PRODUCT_SHOWCASE,
            description="Professional product photography with studio lighting"
        )
    
    @classmethod
    def lifestyle(cls) -> 'MockupType':
        """Create lifestyle mockup type"""
        return cls(
            type_id="lifestyle",
            display_name="Lifestyle Photo",
            category=MockupTypeCategory.LIFESTYLE,
            description="Product shown in real-world usage context"
        )
    
    @classmethod
    def collection_display(cls) -> 'MockupType':
        """Create collection display mockup type"""
        return cls(
            type_id="collection_display",
            display_name="Collection Display",
            category=MockupTypeCategory.COLLECTION,
            description="Multiple products arranged in an elegant collection"
        )
    
    @classmethod
    def context_usage(cls) -> 'MockupType':
        """Create context usage mockup type"""
        return cls(
            type_id="context_usage",
            display_name="Context Usage",
            category=MockupTypeCategory.CONTEXT,
            description="Product demonstrated in specific use context"
        )
    
    @classmethod
    def professional_flat(cls) -> 'MockupType':
        """Create professional flat lay mockup type"""
        return cls(
            type_id="professional_flat",
            display_name="Professional Flat Lay",
            category=MockupTypeCategory.PROFESSIONAL,
            description="Clean flat lay photography with minimal styling"
        )
    
    @classmethod
    def artistic_composition(cls) -> 'MockupType':
        """Create artistic composition mockup type"""
        return cls(
            type_id="artistic_composition",
            display_name="Artistic Composition",
            category=MockupTypeCategory.ARTISTIC,
            description="Creative artistic arrangement with visual appeal"
        )
    
    def is_professional_grade(self) -> bool:
        """Check if mockup type is professional grade"""
        professional_categories = {
            MockupTypeCategory.PRODUCT_SHOWCASE,
            MockupTypeCategory.PROFESSIONAL
        }
        return self.category in professional_categories
    
    def requires_context(self) -> bool:
        """Check if mockup type requires contextual information"""
        context_categories = {
            MockupTypeCategory.LIFESTYLE,
            MockupTypeCategory.CONTEXT
        }
        return self.category in context_categories
    
    def supports_multiple_products(self) -> bool:
        """Check if mockup type supports multiple products"""
        multi_product_categories = {
            MockupTypeCategory.COLLECTION,
            MockupTypeCategory.ARTISTIC
        }
        return self.category in multi_product_categories
    
    def get_typical_processing_time(self) -> int:
        """Get typical processing time in seconds"""
        processing_times = {
            MockupTypeCategory.PRODUCT_SHOWCASE: 30,
            MockupTypeCategory.LIFESTYLE: 45,
            MockupTypeCategory.COLLECTION: 60,
            MockupTypeCategory.CONTEXT: 40,
            MockupTypeCategory.PROFESSIONAL: 35,
            MockupTypeCategory.ARTISTIC: 50
        }
        return processing_times.get(self.category, 40)
    
    def get_complexity_score(self) -> int:
        """Get complexity score (1-10, higher = more complex)"""
        complexity_scores = {
            MockupTypeCategory.PRODUCT_SHOWCASE: 3,
            MockupTypeCategory.LIFESTYLE: 6,
            MockupTypeCategory.COLLECTION: 8,
            MockupTypeCategory.CONTEXT: 7,
            MockupTypeCategory.PROFESSIONAL: 4,
            MockupTypeCategory.ARTISTIC: 9
        }
        return complexity_scores.get(self.category, 5)
    
    def get_compatible_categories(self) -> Set[MockupTypeCategory]:
        """Get categories that work well together"""
        compatibility_map = {
            MockupTypeCategory.PRODUCT_SHOWCASE: {
                MockupTypeCategory.PROFESSIONAL,
                MockupTypeCategory.COLLECTION
            },
            MockupTypeCategory.LIFESTYLE: {
                MockupTypeCategory.CONTEXT,
                MockupTypeCategory.ARTISTIC
            },
            MockupTypeCategory.COLLECTION: {
                MockupTypeCategory.PRODUCT_SHOWCASE,
                MockupTypeCategory.ARTISTIC
            },
            MockupTypeCategory.CONTEXT: {
                MockupTypeCategory.LIFESTYLE
            },
            MockupTypeCategory.PROFESSIONAL: {
                MockupTypeCategory.PRODUCT_SHOWCASE
            },
            MockupTypeCategory.ARTISTIC: {
                MockupTypeCategory.COLLECTION,
                MockupTypeCategory.LIFESTYLE
            }
        }
        return compatibility_map.get(self.category, set())
    
    def get_style_keywords(self) -> Set[str]:
        """Get style keywords for prompt generation"""
        style_keywords = {
            MockupTypeCategory.PRODUCT_SHOWCASE: {
                "professional", "studio lighting", "clean", "minimal", "high-end"
            },
            MockupTypeCategory.LIFESTYLE: {
                "authentic", "real-world", "casual", "natural", "everyday"
            },
            MockupTypeCategory.COLLECTION: {
                "curated", "arranged", "elegant", "sophisticated", "coordinated"
            },
            MockupTypeCategory.CONTEXT: {
                "in-use", "demonstration", "practical", "functional", "application"
            },
            MockupTypeCategory.PROFESSIONAL: {
                "corporate", "business", "polished", "premium", "quality"
            },
            MockupTypeCategory.ARTISTIC: {
                "creative", "artistic", "expressive", "unique", "innovative"
            }
        }
        return style_keywords.get(self.category, set())
    
    def __str__(self) -> str:
        """String representation"""
        return self.display_name
    
    def __eq__(self, other) -> bool:
        """Compare mockup types"""
        if not isinstance(other, MockupType):
            return False
        return self.type_id == other.type_id
    
    def __hash__(self) -> int:
        """Hash for use in sets and dictionaries"""
        return hash(self.type_id)