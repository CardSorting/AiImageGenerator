"""
Base Product Factory - Abstract base class for all product types
Follows Strategy Pattern for extensible product creation
"""
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ProductConfiguration:
    """Product configuration data class"""
    name: str
    price: str
    category: str
    filename_prefix: str
    sku_prefix: str
    description_template: str
    short_description_template: str
    max_name_length: int = 50
    stock_quantity: int = 1
    shipping_class: str = "standard"

class BaseProductFactory(ABC):
    """
    Abstract base class for product factories
    Implements Template Method pattern with customizable behavior
    """
    
    def __init__(self):
        """Initialize base product factory"""
        self.sku_counters = {}  # Track SKU counters per user
    
    @property
    @abstractmethod
    def product_configuration(self) -> ProductConfiguration:
        """Return product configuration - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_product_type_key(self) -> str:
        """Return the product type key - must be implemented by subclasses"""
        pass
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Template method for creating product data
        Common structure with customizable components
        """
        config = self.product_configuration
        
        # Generate product components
        product_name = self.generate_product_name(prompt)
        product_sku = self.generate_sku(user_name)
        short_description = self.generate_short_description(prompt)
        meta_data = self.generate_meta_data(user_id, user_name, prompt, enhanced_metadata or {})
        
        # Create base product data structure
        product_data = {
            "name": product_name,
            "sku": product_sku,
            "type": "simple",
            "regular_price": config.price,
            "description": description,
            "short_description": short_description,
            "categories": [{"name": config.category}],
            "tags": tags,
            "images": images_data or [],
            "manage_stock": True,
            "stock_quantity": config.stock_quantity,
            "in_stock": True,
            "status": "publish",
            "shipping_class": config.shipping_class,
            "meta_data": meta_data
        }
        
        # Allow subclasses to customize the product data
        product_data = self.customize_product_data(product_data, prompt, enhanced_metadata)
        
        logger.info(f"Created {self.get_product_type_key()} product: {product_name}")
        return product_data
    
    def generate_product_name(self, prompt: str) -> str:
        """Generate product name - can be overridden by subclasses"""
        config = self.product_configuration
        max_length = config.max_name_length
        
        truncated_prompt = prompt[:max_length]
        if len(prompt) > max_length:
            truncated_prompt += "..."
        
        return f"{config.name} - {truncated_prompt}"
    
    def generate_sku(self, user_name: str) -> str:
        """Generate unique SKU for user"""
        config = self.product_configuration
        
        # Initialize counter for user if not exists
        if user_name not in self.sku_counters:
            self.sku_counters[user_name] = 0
        
        # Increment counter
        self.sku_counters[user_name] += 1
        
        # Generate SKU: PREFIX_USERNAME_001
        return f"{config.sku_prefix}_{user_name.upper()}_{self.sku_counters[user_name]:03d}"
    
    def generate_short_description(self, prompt: str) -> str:
        """Generate short description - can be overridden by subclasses"""
        config = self.product_configuration
        category_singular = config.category.rstrip('s').lower()
        
        truncated_prompt = prompt[:100]
        if len(prompt) > 100:
            truncated_prompt += "..."
        
        return config.short_description_template.format(
            category=category_singular,
            prompt=truncated_prompt
        )
    
    def generate_meta_data(self, user_id: int, user_name: str, prompt: str, 
                          enhanced_metadata: Dict[str, Any]) -> List[Dict[str, str]]:
        """Generate meta data - can be extended by subclasses"""
        meta_data = [
            {"key": "_discord_user_id", "value": str(user_id)},
            {"key": "_discord_user_name", "value": user_name},
            {"key": "_original_prompt", "value": prompt},
            {"key": "_creation_date", "value": datetime.now().isoformat()},
            {"key": "_product_type", "value": self.get_product_type_key()}
        ]
        
        # Add enhanced metadata if available
        if enhanced_metadata:
            if enhanced_metadata.get('detected_style'):
                meta_data.append({
                    "key": "_detected_style",
                    "value": enhanced_metadata['detected_style']
                })
            if enhanced_metadata.get('dominant_colors'):
                meta_data.append({
                    "key": "_dominant_colors",
                    "value": ','.join(enhanced_metadata['dominant_colors'])
                })
            if enhanced_metadata.get('mood'):
                meta_data.append({
                    "key": "_detected_mood",
                    "value": enhanced_metadata['mood']
                })
        
        return meta_data
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Hook for subclasses to customize product data
        Override this method to add product-specific customizations
        """
        return product_data
    
    def get_product_filename(self, sku: str) -> str:
        """Get filename for product image"""
        config = self.product_configuration
        return f"{config.filename_prefix}_{sku}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate product data - can be extended by subclasses"""
        required_fields = ['name', 'sku', 'regular_price', 'description']
        return all(field in product_data for field in required_fields)