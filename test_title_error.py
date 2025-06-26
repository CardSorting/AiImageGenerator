#!/usr/bin/env python3
"""
Test script to reproduce the 'NoneType' object has no attribute 'title' error
This will help identify the exact location of the error with enhanced logging
"""
import asyncio
import sys
import os
from PIL import Image
import io
import logging

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.woocommerce_service_v2 import WooCommerceService
from config import Config

# Set up logging to see all debug information
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    img = Image.new('RGB', (100, 100), color='red')
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    return img_buffer.getvalue()

async def test_woocommerce_sync():
    """Test WooCommerce sync to reproduce the title error"""
    try:
        # Initialize config and WooCommerce service
        config = Config()
        
        if not config.woocommerce_enabled:
            print("WooCommerce is not enabled, skipping test")
            return
            
        woocommerce_service = WooCommerceService(
            store_url=config.woocommerce_store_url,
            consumer_key=config.woocommerce_consumer_key,
            consumer_secret=config.woocommerce_consumer_secret,
            wp_username=config.wp_username,
            wp_password=config.wp_password
        )
        
        # Test connection first
        if not woocommerce_service.test_connection():
            print("WooCommerce connection failed")
            return
        
        print("WooCommerce connection successful")
        
        # Create test image
        test_image = create_test_image()
        
        # Test the sync with parameters that caused the error
        print("Testing sync with parameters that previously caused the title error...")
        
        result = await woocommerce_service.sync_image_as_product(
            image_bytes=test_image,
            prompt="test image debug title error",
            user_name="TestUser",
            user_id=12345,
            aspect_ratio="16:9"
        )
        
        if result:
            print(f"Sync successful: {result}")
        else:
            print("Sync failed - this should show us the error location")
            
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        logger.error(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Running WooCommerce title error reproduction test...")
    asyncio.run(test_woocommerce_sync())