"""
Product Factory - Creates WooCommerce product data structures
Follows Factory Pattern for product creation
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ProductType:
    """Product type configuration"""
    name: str
    price: str
    category: str
    filename_prefix: str
    sku_prefix: str

class ProductFactory:
    """
    Factory for creating WooCommerce product data structures
    Follows Single Responsibility Principle - only creates product data
    """
    
    # Product type configurations
    PRODUCT_TYPES = {
        "playmat": ProductType(
            name="Custom Art Playmat",
            price="34.99",
            category="Playmats",
            filename_prefix="playmat",
            sku_prefix="PLM"
        ),
        "atc": ProductType(
            name="Custom Artist Trading Card",
            price="8.99",
            category="Artist Trading Cards",
            filename_prefix="atc",
            sku_prefix="ATC"
        )
    }
    
    def __init__(self):
        """Initialize product factory"""
        self.sku_counters = {}  # Track SKU counters per user
    
    def create_product_data(self, 
                           product_type: str,
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create WooCommerce product data structure
        
        Args:
            product_type: Type of product (playmat, atc)
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            description: Product description
            tags: Product tags
            images_data: Optional image data
            enhanced_metadata: Optional enhanced metadata
            
        Returns:
            WooCommerce product data dictionary
        """
        if product_type not in self.PRODUCT_TYPES:
            raise ValueError(f"Unknown product type: {product_type}")
        
        product_config = self.PRODUCT_TYPES[product_type]
        
        # Generate product name
        product_name = self._generate_product_name(product_config, prompt)
        
        # Generate SKU
        product_sku = self._generate_sku(user_name, product_config.sku_prefix)
        
        # Create base product data
        product_data = {
            "name": product_name,
            "sku": product_sku,
            "type": "simple",
            "regular_price": product_config.price,
            "description": description,
            "short_description": self._generate_short_description(product_config, prompt),
            "categories": [{"name": product_config.category}],
            "tags": tags,
            "images": images_data or [],
            "manage_stock": True,
            "stock_quantity": 1,
            "in_stock": True,
            "status": "publish",
            "shipping_class": "standard",
            "meta_data": self._generate_meta_data(user_id, user_name, prompt, enhanced_metadata or {})
        }
        
        logger.info(f"Created product data for {product_type}: {product_name}")
        return product_data
    
    def _generate_product_name(self, product_config: ProductType, prompt: str) -> str:
        """Generate product name based on type and prompt"""
        max_prompt_length = 50 if product_config.name == "Custom Art Playmat" else 40
        truncated_prompt = prompt[:max_prompt_length]
        if len(prompt) > max_prompt_length:
            truncated_prompt += "..."
        
        return f"{product_config.name} - {truncated_prompt}"
    
    def _generate_sku(self, user_name: str, prefix: str) -> str:
        """Generate unique SKU for user"""
        # Initialize counter for user if not exists
        if user_name not in self.sku_counters:
            self.sku_counters[user_name] = 0
        
        # Increment counter
        self.sku_counters[user_name] += 1
        
        # Generate SKU: PREFIX_USERNAME_001
        return f"{prefix}_{user_name.upper()}_{self.sku_counters[user_name]:03d}"
    
    def _generate_short_description(self, product_config: ProductType, prompt: str) -> str:
        """Generate short product description"""
        category_singular = product_config.category.rstrip('s').lower()
        truncated_prompt = prompt[:100]
        if len(prompt) > 100:
            truncated_prompt += "..."
        
        return f"Unique custom {category_singular} featuring: '{truncated_prompt}'"
    
    def _generate_meta_data(self, user_id: int, user_name: str, prompt: str, 
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Generate product meta data"""
        meta_data = [
            {"key": "_discord_user_id", "value": str(user_id)},
            {"key": "_discord_user_name", "value": user_name},
            {"key": "_original_prompt", "value": prompt},
            {"key": "_creation_date", "value": datetime.now().isoformat()}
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
        
        return meta_data
    
    def get_product_filename(self, product_type: str, sku: str) -> str:
        """Get filename for product image"""
        if product_type not in self.PRODUCT_TYPES:
            raise ValueError(f"Unknown product type: {product_type}")
        
        product_config = self.PRODUCT_TYPES[product_type]
        return f"{product_config.filename_prefix}_{sku}.png"
    
    def determine_product_type(self, aspect_ratio: str) -> str:
        """Determine product type based on aspect ratio"""
        return "atc" if aspect_ratio == "9:16" else "playmat"