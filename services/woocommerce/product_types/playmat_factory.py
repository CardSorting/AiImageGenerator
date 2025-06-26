"""
Playmat Product Factory - Specialized factory for playmat products
Extends BaseProductFactory with playmat-specific behavior
"""
import logging
from typing import Dict, Any, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class PlaymatFactory(BaseProductFactory):
    """
    Specialized factory for creating playmat products
    Implements playmat-specific business rules and customizations
    """
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Playmat product configuration"""
        return ProductConfiguration(
            name="Custom Art Playmat",
            price="34.99",
            category="Playmats",
            filename_prefix="playmat",
            sku_prefix="PLM",
            description_template="Premium custom art playmat featuring: '{prompt}'",
            short_description_template="Unique custom {category} featuring: '{prompt}'",
            max_name_length=50,
            stock_quantity=1,
            shipping_class="standard"
        )
    
    def get_product_type_key(self) -> str:
        """Return product type key for playmats"""
        return "playmat"
    
    def generate_short_description(self, prompt: str) -> str:
        """Generate playmat-specific short description"""
        truncated_prompt = prompt[:100]
        if len(prompt) > 100:
            truncated_prompt += "..."
        
        return f"Premium gaming playmat with custom artwork: '{truncated_prompt}'. High-quality rubber base with smooth cloth surface."
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Customize product data with playmat-specific attributes
        """
        # Add playmat-specific attributes
        playmat_attributes = [
            {
                "name": "Material",
                "options": ["Rubber base with cloth surface"]
            },
            {
                "name": "Size",
                "options": ["24\" x 14\" (Standard Gaming Size)"]
            },
            {
                "name": "Thickness",
                "options": ["3mm"]
            },
            {
                "name": "Edge Type",
                "options": ["Stitched edges"]
            }
        ]
        
        product_data["attributes"] = playmat_attributes
        
        # Add playmat-specific meta data
        product_data["meta_data"].extend([
            {"key": "_product_dimensions", "value": "24x14"},
            {"key": "_product_material", "value": "rubber_cloth"},
            {"key": "_product_thickness", "value": "3mm"},
            {"key": "_gaming_accessory", "value": "true"}
        ])
        
        # Add playmat-specific tags if enhanced metadata is available
        if enhanced_metadata:
            if enhanced_metadata.get('detected_style'):
                style = enhanced_metadata['detected_style'].lower()
                if any(keyword in style for keyword in ['fantasy', 'dragon', 'magic']):
                    product_data["meta_data"].append({
                        "key": "_gaming_genre", 
                        "value": "fantasy"
                    })
                elif any(keyword in style for keyword in ['sci-fi', 'space', 'futuristic']):
                    product_data["meta_data"].append({
                        "key": "_gaming_genre", 
                        "value": "sci-fi"
                    })
        
        # Set longer shipping time for custom products
        product_data["meta_data"].append({
            "key": "_processing_time", 
            "value": "3-5 business days"
        })
        
        return product_data
    
    def get_shipping_class(self) -> str:
        """Get shipping class for playmats"""
        return "standard"
    
    def get_weight(self) -> str:
        """Get product weight for shipping calculations"""
        return "0.5"  # 0.5 lbs
    
    def get_dimensions(self) -> Dict[str, str]:
        """Get product dimensions for shipping"""
        return {
            "length": "24",
            "width": "14", 
            "height": "0.12"  # 3mm thickness
        }