#!/usr/bin/env python3
"""
Test current WordPress authentication in the live system
"""
import asyncio
import logging
from services.woocommerce_service_v2 import WooCommerceService
from config import Config

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_wordpress_media_upload():
    """Test WordPress media upload using current bot configuration"""
    try:
        # Initialize config exactly like the bot does
        config = Config()
        
        logger.info("Initializing WooCommerce service...")
        woocommerce_service = WooCommerceService(
            config.woocommerce_store_url,
            config.woocommerce_consumer_key,
            config.woocommerce_consumer_secret,
            config.wp_username,
            config.wp_password
        )
        
        # Create test image data
        from PIL import Image
        import io
        
        # Create a simple test image
        test_image = Image.new('RGB', (100, 100), color='red')
        image_buffer = io.BytesIO()
        test_image.save(image_buffer, format='PNG')
        image_bytes = image_buffer.getvalue()
        
        logger.info(f"Created test image: {len(image_bytes)} bytes")
        
        # Test the WordPress media upload
        logger.info("Testing WordPress media upload...")
        result = await woocommerce_service.test_wordpress_upload(image_bytes)
        
        if result:
            logger.info(f"✅ WordPress upload test successful!")
            logger.info(f"Upload result: {result}")
        else:
            logger.error("❌ WordPress upload test failed")
            
        return result
        
    except Exception as e:
        logger.error(f"Error testing WordPress upload: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    asyncio.run(test_wordpress_media_upload())