"""
ATC Product Factory - Specialized factory for Artist Trading Card products
Extends BaseProductFactory with ATC-specific behavior
"""
import logging
from typing import Dict, Any, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class ATCFactory(BaseProductFactory):
    """
    Specialized factory for creating Artist Trading Card products
    Implements ATC-specific business rules and customizations
    """
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """ATC product configuration"""
        return ProductConfiguration(
            name="Custom Artist Trading Card",
            price="8.99",
            category="Artist Trading Cards",
            filename_prefix="atc",
            sku_prefix="ATC",
            description_template="Premium artist trading card featuring: '{prompt}'",
            short_description_template="Collectible {category} featuring: '{prompt}'",
            max_name_length=40,
            stock_quantity=1,
            shipping_class="standard"
        )
    
    def get_product_type_key(self) -> str:
        """Return product type key for ATCs"""
        return "atc"
    
    def generate_short_description(self, prompt: str) -> str:
        """Generate ATC-specific short description"""
        truncated_prompt = prompt[:80]
        if len(prompt) > 80:
            truncated_prompt += "..."
        
        return f"Collectible artist trading card: '{truncated_prompt}'. Professional quality print on premium cardstock."
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Customize product data with ATC-specific attributes
        """
        # Add ATC-specific attributes
        atc_attributes = [
            {
                "name": "Card Size",
                "options": ["2.5\" x 3.5\" (Standard ATC)"]
            },
            {
                "name": "Material",
                "options": ["Premium Cardstock"]
            },
            {
                "name": "Finish",
                "options": ["Glossy"]
            },
            {
                "name": "Collection Type",
                "options": ["Artist Trading Card"]
            }
        ]
        
        product_data["attributes"] = atc_attributes
        
        # Add ATC-specific meta data
        product_data["meta_data"].extend([
            {"key": "_product_dimensions", "value": "2.5x3.5"},
            {"key": "_product_material", "value": "cardstock"},
            {"key": "_product_finish", "value": "glossy"},
            {"key": "_collectible_type", "value": "atc"},
            {"key": "_card_orientation", "value": "portrait"}
        ])
        
        # Add ATC-specific categorization based on enhanced metadata
        if enhanced_metadata:
            if enhanced_metadata.get('detected_style'):
                style = enhanced_metadata['detected_style'].lower()
                # Categorize ATC by art style
                if any(keyword in style for keyword in ['anime', 'manga', 'cartoon']):
                    product_data["meta_data"].append({
                        "key": "_art_style_category", 
                        "value": "anime_manga"
                    })
                elif any(keyword in style for keyword in ['realistic', 'portrait', 'photographic']):
                    product_data["meta_data"].append({
                        "key": "_art_style_category", 
                        "value": "realistic"
                    })
                elif any(keyword in style for keyword in ['abstract', 'modern', 'contemporary']):
                    product_data["meta_data"].append({
                        "key": "_art_style_category", 
                        "value": "abstract"
                    })
                elif any(keyword in style for keyword in ['vintage', 'retro', 'classic']):
                    product_data["meta_data"].append({
                        "key": "_art_style_category", 
                        "value": "vintage"
                    })
            
            # Add mood-based categorization for trading card collectors
            if enhanced_metadata.get('mood'):
                mood = enhanced_metadata['mood'].lower()
                product_data["meta_data"].append({
                    "key": "_card_mood", 
                    "value": mood
                })
        
        # Set faster processing time for smaller items
        product_data["meta_data"].append({
            "key": "_processing_time", 
            "value": "1-2 business days"
        })
        
        return product_data
    
    def get_shipping_class(self) -> str:
        """Get shipping class for ATCs"""
        return "standard"
    
    def get_weight(self) -> str:
        """Get product weight for shipping calculations"""
        return "0.01"  # 0.01 lbs (very light)
    
    def get_dimensions(self) -> Dict[str, str]:
        """Get product dimensions for shipping"""
        return {
            "length": "3.5",
            "width": "2.5", 
            "height": "0.01"  # Cardstock thickness
        }