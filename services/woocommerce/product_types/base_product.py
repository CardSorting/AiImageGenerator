"""
Base Product Factory - Abstract base class for all product types
Follows Strategy Pattern for extensible product creation
Enhanced with SEO optimization using Gemini AI
"""
import logging
import asyncio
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
        self._seo_service = None  # Lazy initialization for SEO service
    
    @property
    @abstractmethod
    def product_configuration(self) -> ProductConfiguration:
        """Return product configuration - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_product_type_key(self) -> str:
        """Return the product type key - must be implemented by subclasses"""
        pass
    
    def _get_seo_service(self):
        """Lazy initialization of SEO service"""
        if self._seo_service is None:
            try:
                from services.seo_optimization_service import SEOOptimizationService
                self._seo_service = SEOOptimizationService()
                logger.info("SEO optimization service initialized")
            except Exception as e:
                REDACTED_SECRETf"Failed to initialize SEO service: {e}")
                self._seo_service = False  # Mark as failed to avoid retries
        return self._seo_service if self._seo_service is not False else None
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Template method for creating product data with SEO optimization
        Common structure with customizable components
        """
        config = self.product_configuration
        
        # Generate SEO-optimized content with error handling
        seo_content = self._generate_seo_optimized_content(prompt, enhanced_metadata, config.price)
        
        # Ensure seo_content is a dictionary (defensive programming)
        if not isinstance(seo_content, dict):
            REDACTED_SECRETf"SEO content generation failed, using fallback. Got: {type(seo_content)}")
            seo_content = {}
        
        # Generate product components using SEO content with detailed logging
        try:
            logger.info(f"Generating product components for {self.get_product_type_key()}: seo_content type={type(seo_content)}")
            
            product_name = seo_content.get("title", self.generate_product_name(prompt))
            logger.info(f"Product name generated: {product_name}")
            
            product_sku = self.generate_sku(user_name)
            logger.info(f"Product SKU generated: {product_sku}")
            
            short_description = seo_content.get("short_description", self.generate_short_description(prompt))
            logger.info(f"Short description generated: {len(short_description) if short_description else 0} chars")
            
            seo_description = seo_content.get("long_description", description)
            logger.info(f"SEO description generated: {len(seo_description) if seo_description else 0} chars")
            
            seo_tags = self._merge_seo_tags(tags, seo_content.get("product_tags", []))
            logger.info(f"SEO tags merged: {len(seo_tags)} tags")
            
            meta_data = self.generate_meta_data(user_id, user_name, prompt, enhanced_metadata or {})
            logger.info(f"Meta data generated: {len(meta_data)} items")
            
        except Exception as e:
            logger.error(f"Error generating product components: {e}")
            logger.error(f"seo_content = {seo_content}")
            logger.error(f"enhanced_metadata = {enhanced_metadata}")
            raise
        
        # Add SEO metadata
        if seo_content.get("meta_keywords"):
            meta_data.append({
                "key": "_seo_keywords",
                "value": ",".join(seo_content["meta_keywords"])
            })
        
        if seo_content.get("alt_text"):
            meta_data.append({
                "key": "_seo_alt_text",
                "value": seo_content["alt_text"]
            })
        
        if seo_content.get("seo_slug"):
            meta_data.append({
                "key": "_seo_slug",
                "value": seo_content["seo_slug"]
            })
        
        # Create base product data structure
        product_data = {
            "name": product_name,
            "sku": product_sku,
            "type": "simple",
            "regular_price": config.price,
            "description": seo_description,
            "short_description": short_description,
            "categories": [{"name": config.category}],
            "tags": seo_tags,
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
        
        logger.info(f"Created SEO-optimized {self.get_product_type_key()} product: {product_name}")
        return product_data
    
    def _generate_seo_optimized_content(self, prompt: str, enhanced_metadata: Optional[Dict[str, Any]], price: str) -> Dict[str, Any]:
        """Generate SEO-optimized content using Gemini AI"""
        seo_service = self._get_seo_service()
        if seo_service and hasattr(seo_service, 'optimize_product_seo'):
            try:
                # Check if we're already in an async context
                try:
                    current_loop = asyncio.get_running_loop()
                    REDACTED_SECRET"Already in async context, skipping SEO optimization to avoid conflicts")
                    return {}
                except RuntimeError:
                    # No running loop, safe to create one
                    pass
                
                # Run async SEO optimization in sync context
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    seo_content = loop.run_until_complete(
                        seo_service.optimize_product_seo(
                            product_type=self.get_product_type_key(),
                            original_prompt=prompt,
                            enhanced_metadata=enhanced_metadata,
                            price=price
                        )
                    )
                    logger.info(f"Generated SEO content for {self.get_product_type_key()}")
                    # Ensure we return a dictionary
                    return seo_content if isinstance(seo_content, dict) else {}
                finally:
                    loop.close()
            except Exception as e:
                REDACTED_SECRETf"SEO optimization failed, using fallback: {e}")
        
        # Fallback to basic content if SEO service fails - always return dict
        logger.info(f"Using fallback SEO content for {self.get_product_type_key()}")
        return {}
    
    def _merge_seo_tags(self, existing_tags: List[Dict[str, str]], seo_tags: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Merge existing tags with SEO-optimized tags"""
        merged_tags = existing_tags.copy()
        
        # Convert to set of tag names for deduplication
        existing_tag_names = {tag.get("name", "").lower() for tag in existing_tags}
        
        # Add SEO tags that don't already exist
        for seo_tag in seo_tags:
            if isinstance(seo_tag, str):
                tag_name = seo_tag
            else:
                tag_name = seo_tag.get("name", "")
            
            if tag_name and tag_name.lower() not in existing_tag_names:
                merged_tags.append({"name": tag_name})
                existing_tag_names.add(tag_name.lower())
        
        return merged_tags
    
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