"""
Extensible Product Factory - Strategy Pattern Implementation
Uses specialized product factories for easy extensibility
"""
import logging
from typing import Dict, Any, List, Optional, Type
from .product_types.base_product import BaseProductFactory
from .product_types.playmat_factory import PlaymatFactory
from .product_types.atc_factory import ATCFactory

logger = logging.getLogger(__name__)

class ExtensibleProductFactory:
    """
    Main product factory using Strategy Pattern for extensibility
    Easily add new product types by registering new factory classes
    """
    
    def __init__(self):
        """Initialize extensible product factory with registered product types"""
        self._product_factories: Dict[str, BaseProductFactory] = {}
        self._aspect_ratio_mappings: Dict[str, str] = {}
        
        # Register default product types
        self._register_default_factories()
    
    def _register_default_factories(self):
        """Register default product factory implementations"""
        # Register playmat factory
        playmat_factory = PlaymatFactory()
        self.register_product_factory("playmat", playmat_factory)
        
        # Register ATC factory 
        atc_factory = ATCFactory()
        self.register_product_factory("atc", atc_factory)
        
        # Set up aspect ratio mappings
        self._aspect_ratio_mappings = {
            "16:9": "playmat",
            "1:1": "playmat", 
            "9:16": "atc"
        }
        
        logger.info("Registered default product factories: playmat, atc")
    
    def register_product_factory(self, product_type: str, factory: BaseProductFactory):
        """
        Register a new product factory for extensibility
        
        Args:
            product_type: Unique product type key
            factory: Product factory instance
        """
        if not isinstance(factory, BaseProductFactory):
            raise ValueError(f"Factory must inherit from BaseProductFactory")
        
        self._product_factories[product_type] = factory
        logger.info(f"Registered product factory: {product_type}")
    
    def register_aspect_ratio_mapping(self, aspect_ratio: str, product_type: str):
        """
        Register aspect ratio to product type mapping
        
        Args:
            aspect_ratio: Image aspect ratio (e.g., "16:9")
            product_type: Product type key
        """
        if product_type not in self._product_factories:
            raise ValueError(f"Product type {product_type} not registered")
        
        self._aspect_ratio_mappings[aspect_ratio] = product_type
        logger.info(f"Mapped aspect ratio {aspect_ratio} to {product_type}")
    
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
        Create product data using appropriate specialized factory
        
        Args:
            product_type: Type of product to create
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            description: Product description
            tags: Product tags
            images_data: Optional image data
            enhanced_metadata: Optional enhanced metadata
            
        Returns:
            WooCommerce product data dictionary
            
        Raises:
            ValueError: If product type is not registered
        """
        if product_type not in self._product_factories:
            available_types = list(self._product_factories.keys())
            raise ValueError(f"Unknown product type: {product_type}. Available: {available_types}")
        
        factory = self._product_factories[product_type]
        
        return factory.create_product_data(
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            description=description,
            tags=tags,
            images_data=images_data,
            enhanced_metadata=enhanced_metadata
        )
    
    def determine_product_type(self, aspect_ratio: str) -> str:
        """
        Determine product type based on aspect ratio
        
        Args:
            aspect_ratio: Image aspect ratio
            
        Returns:
            Product type key
            
        Raises:
            ValueError: If aspect ratio is not mapped
        """
        if aspect_ratio not in self._aspect_ratio_mappings:
            available_ratios = list(self._aspect_ratio_mappings.keys())
            raise ValueError(f"Unmapped aspect ratio: {aspect_ratio}. Available: {available_ratios}")
        
        return self._aspect_ratio_mappings[aspect_ratio]
    
    def get_product_filename(self, product_type: str, sku: str) -> str:
        """
        Get filename for product image using appropriate factory
        
        Args:
            product_type: Product type key
            sku: Product SKU
            
        Returns:
            Product filename
        """
        if product_type not in self._product_factories:
            raise ValueError(f"Unknown product type: {product_type}")
        
        factory = self._product_factories[product_type]
        return factory.get_product_filename(sku)
    
    def get_available_product_types(self) -> List[str]:
        """Get list of registered product types"""
        return list(self._product_factories.keys())
    
    def get_product_types_info(self) -> Dict[str, Dict[str, Any]]:
        """
        Get detailed information about all registered product types
        
        Returns:
            Dictionary with product type configurations
        """
        product_info = {}
        
        for product_type, factory in self._product_factories.items():
            config = factory.product_configuration
            product_info[product_type] = {
                "name": config.name,
                "price": config.price,
                "category": config.category,
                "sku_prefix": config.sku_prefix,
                "max_name_length": config.max_name_length,
                "stock_quantity": config.stock_quantity,
                "shipping_class": config.shipping_class
            }
        
        return product_info
    
    def validate_product_data(self, product_type: str, product_data: Dict[str, Any]) -> bool:
        """
        Validate product data using appropriate factory
        
        Args:
            product_type: Product type key
            product_data: Product data to validate
            
        Returns:
            True if valid, False otherwise
        """
        if product_type not in self._product_factories:
            return False
        
        factory = self._product_factories[product_type]
        return factory.validate_product_data(product_data)
    
    def add_custom_product_type(self, 
                               product_type: str,
                               factory_class: Type[BaseProductFactory],
                               aspect_ratios: Optional[List[str]] = None):
        """
        Convenience method to add a new custom product type
        
        Args:
            product_type: Unique product type key
            factory_class: Factory class that inherits from BaseProductFactory
            aspect_ratios: Optional list of aspect ratios to map to this product type
        """
        # Instantiate the factory
        factory = factory_class()
        
        # Register the factory
        self.register_product_factory(product_type, factory)
        
        # Register aspect ratio mappings if provided
        if aspect_ratios:
            for aspect_ratio in aspect_ratios:
                self.register_aspect_ratio_mapping(aspect_ratio, product_type)
        
        logger.info(f"Added custom product type: {product_type}")
    
    def get_factory_statistics(self) -> Dict[str, Any]:
        """Get statistics about registered factories"""
        return {
            "total_product_types": len(self._product_factories),
            "registered_types": list(self._product_factories.keys()),
            "aspect_ratio_mappings": self._aspect_ratio_mappings.copy(),
            "factory_classes": {
                product_type: factory.__class__.__name__ 
                for product_type, factory in self._product_factories.items()
            }
        }