# Extensible Product Factory - Strategy Pattern Implementation

## Overview

The ProductFactory has been completely refactored to use the Strategy Pattern, making it extremely easy to add new product types without modifying existing code. This follows the Open/Closed Principle - open for extension, closed for modification.

## Architecture

### Core Components

1. **BaseProductFactory** - Abstract base class defining the product creation interface
2. **Specialized Factories** - Product-specific implementations (PlaymatFactory, ATCFactory)
3. **ExtensibleProductFactory** - Main factory using Strategy Pattern
4. **ProductFactory** - Backward-compatible wrapper maintaining existing interface

### Key Benefits

- **Easy Extensibility**: Add new product types by creating new factory classes
- **Single Responsibility**: Each factory handles one product type
- **Strategy Pattern**: Product creation logic is encapsulated and interchangeable
- **Template Method**: Common product structure with customizable components
- **Backward Compatibility**: Existing code continues working unchanged

## Adding New Product Types

### Step 1: Create Specialized Factory

```python
# Example: Creating a new Sticker product type
from services.woocommerce.product_types.base_product import BaseProductFactory, ProductConfiguration

class StickerFactory(BaseProductFactory):
    @property
    def product_configuration(self) -> ProductConfiguration:
        return ProductConfiguration(
            name="Custom Vinyl Sticker",
            price="2.99",
            category="Stickers",
            filename_prefix="sticker",
            sku_prefix="STK",
            description_template="Weather-resistant vinyl sticker: '{prompt}'",
            short_description_template="Durable {category} featuring: '{prompt}'",
            max_name_length=35,
            stock_quantity=5,
            shipping_class="standard"
        )
    
    def get_product_type_key(self) -> str:
        return "sticker"
    
    def customize_product_data(self, product_data, prompt, enhanced_metadata):
        # Add sticker-specific attributes
        product_data["attributes"] = [
            {"name": "Material", "options": ["Vinyl"]},
            {"name": "Size", "options": ["3\" x 3\""]},
            {"name": "Finish", "options": ["Glossy", "Matte"]}
        ]
        
        # Add sticker-specific metadata
        product_data["meta_data"].extend([
            {"key": "_waterproof", "value": "true"},
            {"key": "_uv_resistant", "value": "true"}
        ])
        
        return product_data
```

### Step 2: Register the New Product Type

```python
# Option 1: Programmatically register
from services.woocommerce.product_factory import ProductFactory

factory = ProductFactory()
factory.add_custom_product_type(
    product_type="sticker",
    factory_class=StickerFactory,
    aspect_ratios=["1:1", "4:3"]  # Map aspect ratios to this product type
)

# Option 2: Automatic registration in ExtensibleProductFactory
# Add to _register_default_factories() method in extensible_product_factory.py
```

### Step 3: Use the New Product Type

```python
# The new product type is immediately available
product_data = factory.create_product_data(
    product_type="sticker",
    prompt="Cool skateboard sticker design",
    user_name="StickerLover",
    user_id=54321,
    description="Custom vinyl sticker with skateboard theme",
    tags=[{"name": "skateboard"}, {"name": "sticker"}]
)
```

## Current Product Types

### Playmat Factory
- **Product**: Custom Art Playmat
- **Price**: $34.99
- **Category**: Playmats
- **Features**: Gaming-specific attributes, material specifications
- **Aspect Ratios**: 16:9, 1:1

### ATC Factory
- **Product**: Custom Artist Trading Card
- **Price**: $8.99
- **Category**: Artist Trading Cards
- **Features**: Collectible attributes, art style categorization
- **Aspect Ratios**: 9:16

## Customization Options

### Product Configuration
Each factory can customize:
- Product name and pricing
- Category and metadata
- SKU generation patterns
- Description templates
- Stock quantities
- Shipping classes

### Product Attributes
Add product-specific attributes:
- Materials and dimensions
- Finish options
- Special features
- Technical specifications

### Meta Data Enhancement
Customize metadata based on:
- Enhanced image analysis
- Style detection
- Color analysis
- Mood detection
- User preferences

## Testing New Product Types

```python
# Test script for new product types
from services.woocommerce.extensible_product_factory import ExtensibleProductFactory

def test_new_product_type():
    factory = ExtensibleProductFactory()
    
    # Register new type
    factory.add_custom_product_type("sticker", StickerFactory, ["1:1"])
    
    # Test creation
    product_data = factory.create_product_data(
        product_type="sticker",
        prompt="Test sticker design",
        user_name="TestUser",
        user_id=123,
        description="Test description",
        tags=[]
    )
    
    # Verify product structure
    assert product_data["name"].startswith("Custom Vinyl Sticker")
    assert product_data["sku"].startswith("STK_")
    assert product_data["regular_price"] == "2.99"
    
    print("New product type tested successfully!")
```

## Integration Points

### WooCommerce Orchestrator
The orchestrator automatically uses the new product types:
```python
# No changes needed - automatically supports new types
product_type = self.product_factory.determine_product_type(aspect_ratio)
product_data = self.product_factory.create_product_data(...)
```

### Aspect Ratio Mapping
New aspect ratios can be mapped to product types:
```python
factory.register_aspect_ratio_mapping("2:3", "sticker")
factory.register_aspect_ratio_mapping("3:2", "poster")
```

### Statistics and Monitoring
Get insights about registered product types:
```python
stats = factory.get_factory_statistics()
# Returns: total types, registered types, aspect mappings, factory classes

available_types = factory.get_available_product_types()
# Returns: ["playmat", "atc", "sticker", ...]

type_info = factory.get_product_types_info()
# Returns: detailed configuration for each type
```

## Best Practices

### Factory Design
1. Inherit from BaseProductFactory
2. Implement required abstract methods
3. Use ProductConfiguration for type data
4. Override customize_product_data for specialization

### Naming Conventions
- Factory classes: `{ProductType}Factory`
- Product type keys: lowercase with underscores
- SKU prefixes: 3-letter uppercase codes
- Filename prefixes: lowercase descriptive names

### Error Handling
- Validate product type registration
- Handle unknown product types gracefully
- Provide clear error messages for missing configurations

### Performance Considerations
- Factories are cached after registration
- Product creation is optimized for high volume
- Minimal memory overhead per product type

## Migration Benefits

### Before (Monolithic)
- Hard-coded product types in single factory
- Difficult to add new products
- Mixed responsibilities
- Tight coupling between product logic

### After (Strategy Pattern)
- Dynamic product type registration
- Easy extensibility through inheritance
- Clear separation of concerns
- Loose coupling with dependency injection

The new architecture makes it trivial to add new product types like stickers, posters, mugs, t-shirts, or any other custom products without touching existing code.