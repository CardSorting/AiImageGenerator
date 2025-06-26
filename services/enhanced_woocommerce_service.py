"""
Enhanced WooCommerce Service with SEO Queue Integration
Implements complete separation of concerns between SEO optimization and WooCommerce sync
"""
import asyncio
import logging
import time
from typing import Dict, Any, Optional

from .woocommerce_service_v2 import WooCommerceServiceV2
from .seo_queue import seo_queue

logger = logging.getLogger(__name__)

class EnhancedWooCommerceService:
    """
    Enhanced WooCommerce service with SEO queue integration
    Single Responsibility: Coordinate SEO optimization and WooCommerce sync with proper separation
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str,
                 wp_username: REDACTED_SECRET = None, wp_password: REDACTED_SECRET = None):
        """Initialize enhanced service with SEO queue integration"""
        self.woocommerce_service = WooCommerceServiceV2(
            store_url=store_url,
            consumer_key=consumer_key, 
            consumer_secret=consumer_secret,
            wp_username=wp_username,
            wp_password=wp_password
        )
        
        # Track SEO jobs for products
        self.seo_job_cache: Dict[str, str] = {}  # product_key -> job_id
        
        logger.info("Enhanced WooCommerce service initialized with SEO queue integration")
    
    async def sync_image_as_product_with_seo(self, image_bytes: bytes, prompt: str, 
                                           user_name: str, user_id: int, 
                                           aspect_ratio: str = None,
                                           enhanced_metadata: Optional[Dict[str, Any]] = None,
                                           product_type: REDACTED_SECRET = None) -> Optional[Dict[str, Any]]:
        """
        Sync image as product with proper SEO queue integration
        Separates SEO optimization from WooCommerce sync to prevent collisions
        """
        try:
            # Start SEO queue if not running
            if not seo_queue.is_running:
                await seo_queue.start()
            
            # Determine product type from aspect ratio if not provided
            if not product_type:
                product_type = self._determine_product_type_from_aspect_ratio(aspect_ratio)
            
            # Generate unique product key for tracking
            product_key = f"{user_id}_{int(time.time() * 1000)}"
            
            # Step 1: Enqueue SEO optimization job (non-blocking)
            seo_job_id = seo_queue.enqueue_seo_job(
                product_type=product_type,
                original_prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                enhanced_metadata=enhanced_metadata,
                priority=1  # High priority for immediate processing
            )
            
            # Cache the SEO job for this product
            self.seo_job_cache[product_key] = seo_job_id
            
            logger.info(f"SEO job {seo_job_id} enqueued for product {product_key}")
            
            # Step 2: Wait for SEO completion with timeout
            seo_result = await seo_queue.wait_for_seo_completion(seo_job_id, timeout=30.0)
            
            if not seo_result:
                REDACTED_SECRETf"SEO optimization timed out for job {seo_job_id}, using fallback")
                # Continue with sync using basic metadata
                seo_result = None
            else:
                logger.info(f"SEO optimization completed for job {seo_job_id}")
            
            # Step 3: Sync to WooCommerce with SEO-optimized content
            sync_result = await self._sync_with_seo_content(
                image_bytes=image_bytes,
                prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio=aspect_ratio,
                enhanced_metadata=enhanced_metadata,
                seo_content=seo_result,
                product_type=product_type
            )
            
            # Step 4: Cleanup SEO job cache
            self.seo_job_cache.pop(product_key, None)
            
            return sync_result
            
        except Exception as e:
            logger.error(f"Enhanced WooCommerce sync failed: {e}")
            # Cleanup on error
            self.seo_job_cache.pop(product_key, None)
            
            # Fallback to basic sync without SEO optimization
            return await self._fallback_sync(image_bytes, prompt, user_name, user_id, aspect_ratio)
    
    async def _sync_with_seo_content(self, image_bytes: bytes, prompt: str,
                                   user_name: str, user_id: int, aspect_ratio: str,
                                   enhanced_metadata: Optional[Dict[str, Any]],
                                   seo_content: Optional[Dict[str, Any]],
                                   product_type: str) -> Optional[Dict[str, Any]]:
        """Sync product with SEO-optimized content"""
        try:
            # Create a modified version of the WooCommerce service call
            # that includes pre-computed SEO content to avoid async issues
            
            # Run synchronous WooCommerce sync in thread pool
            loop = asyncio.get_event_loop()
            sync_result = await loop.run_in_executor(
                None,
                self._sync_with_precomputed_seo,
                image_bytes,
                prompt,
                user_name,
                user_id,
                aspect_ratio,
                enhanced_metadata,
                seo_content,
                product_type
            )
            
            return sync_result
            
        except Exception as e:
            logger.error(f"SEO-enhanced sync failed: {e}")
            return None
    
    def _sync_with_precomputed_seo(self, image_bytes: bytes, prompt: str,
                                 user_name: str, user_id: int, aspect_ratio: str,
                                 enhanced_metadata: Optional[Dict[str, Any]],
                                 seo_content: Optional[Dict[str, Any]],
                                 product_type: str) -> Optional[Dict[str, Any]]:
        """
        Synchronous sync with pre-computed SEO content
        Prevents async/await issues in product factories
        """
        # Create a special sync call that bypasses SEO optimization
        # since we already have the SEO content
        return self.woocommerce_service._sync_image_sync_with_seo(
            image_bytes=image_bytes,
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            aspect_ratio=aspect_ratio,
            enhanced_metadata=enhanced_metadata,
            precomputed_seo=seo_content,
            product_type=product_type
        )
    
    async def _fallback_sync(self, image_bytes: bytes, prompt: str,
                           user_name: str, user_id: int, aspect_ratio: str) -> Optional[Dict[str, Any]]:
        """Fallback sync without SEO optimization"""
        try:
            logger.info("Using fallback sync without SEO optimization")
            
            # Run original sync in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                self.woocommerce_service._sync_image_sync,
                image_bytes,
                prompt,
                user_name,
                user_id,
                aspect_ratio
            )
            
        except Exception as e:
            logger.error(f"Fallback sync failed: {e}")
            return None
    
    def _determine_product_type_from_aspect_ratio(self, aspect_ratio: str) -> str:
        """Determine product type from aspect ratio"""
        if not aspect_ratio:
            return "playmat"
        
        aspect_mapping = {
            "16:9": "playmat",
            "9:16": "atc",
            "1:1": "playmat",
            "4:3": "playmat",
            "3:4": "atc"
        }
        
        return aspect_mapping.get(aspect_ratio, "playmat")
    
    async def sync_mockup_as_product(self, mockup_bytes: bytes, original_prompt: str,
                                   user_name: str, user_id: int, product_category: str,
                                   enhanced_metadata: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Sync product mockup with SEO optimization
        Handles mockup-specific product creation
        """
        try:
            # Start SEO queue if not running
            if not seo_queue.is_running:
                await seo_queue.start()
            
            # Generate unique product key
            product_key = f"mockup_{user_id}_{int(time.time() * 1000)}"
            
            # Enqueue SEO job for mockup
            seo_job_id = seo_queue.enqueue_seo_job(
                product_type=product_category.lower(),
                original_prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                enhanced_metadata=enhanced_metadata,
                priority=2  # Lower priority than main images
            )
            
            self.seo_job_cache[product_key] = seo_job_id
            
            # Wait for SEO completion
            seo_result = await seo_queue.wait_for_seo_completion(seo_job_id, timeout=25.0)
            
            # Sync mockup with SEO content
            sync_result = await self._sync_mockup_with_seo(
                mockup_bytes=mockup_bytes,
                original_prompt=original_prompt,
                user_name=user_name,
                user_id=user_id,
                product_category=product_category,
                enhanced_metadata=enhanced_metadata,
                seo_content=seo_result
            )
            
            # Cleanup
            self.seo_job_cache.pop(product_key, None)
            
            return sync_result
            
        except Exception as e:
            logger.error(f"Mockup sync with SEO failed: {e}")
            self.seo_job_cache.pop(product_key, None)
            return None
    
    async def _sync_mockup_with_seo(self, mockup_bytes: bytes, original_prompt: str,
                                  user_name: str, user_id: int, product_category: str,
                                  enhanced_metadata: Optional[Dict[str, Any]],
                                  seo_content: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Sync mockup with SEO content"""
        try:
            # Run mockup sync in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                self._sync_mockup_sync,
                mockup_bytes,
                original_prompt,
                user_name,
                user_id,
                product_category,
                enhanced_metadata,
                seo_content
            )
            
        except Exception as e:
            logger.error(f"Mockup SEO sync failed: {e}")
            return None
    
    def _sync_mockup_sync(self, mockup_bytes: bytes, original_prompt: str,
                        user_name: str, user_id: int, product_category: str,
                        enhanced_metadata: Optional[Dict[str, Any]],
                        seo_content: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Synchronous mockup sync with SEO content"""
        # This would need to be implemented in the WooCommerce service
        # For now, use regular sync
        return self.woocommerce_service._sync_image_sync(
            mockup_bytes, original_prompt, user_name, user_id, "16:9"
        )
    
    def get_seo_job_status(self, product_key: str) -> Optional[Dict[str, Any]]:
        """Get SEO job status for a product"""
        job_id = self.seo_job_cache.get(product_key)
        if not job_id:
            return None
        
        return seo_queue.get_job_status(job_id)
    
    async def cleanup_old_seo_jobs(self):
        """Clean up old SEO jobs"""
        seo_queue.cleanup_old_jobs(max_age_hours=24)
    
    def get_service_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        return {
            "seo_queue": seo_queue.get_queue_stats(),
            "active_seo_jobs": len(self.seo_job_cache),
            "woocommerce_available": self.woocommerce_service.test_connection()
        }
    
    # Delegate other methods to underlying WooCommerce service
    def test_connection(self) -> bool:
        """Test WooCommerce connection"""
        return self.woocommerce_service.test_connection()
    
    def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        """Get product by ID"""
        return self.woocommerce_service.get_product_by_id(product_id)