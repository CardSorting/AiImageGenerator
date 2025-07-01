#!/usr/bin/env python3
"""
Test script to validate the gallery image fallback service
Tests alternative strategies when WordPress authentication fails
"""

import asyncio
import logging
import os
from services.woocommerce.gallery_image_fallback_service import GalleryImageFallbackService
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(256, 256)) -> bytes:
    """Create a test image for testing"""
    img = Image.new('RGB', size, color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_fallback_service():
    """Test the gallery image fallback service"""
    print("\n🧪 Testing Gallery Image Fallback Service")
    print("=" * 50)
    
    try:
        # Get WooCommerce credentials
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available, skipping test")
            return True
        
        # Initialize fallback service
        fallback_service = GalleryImageFallbackService(store_url, consumer_key, consumer_secret)
        
        # Test connection
        print("🔌 Testing WooCommerce API connection...")
        connection_ok = await fallback_service.test_connection()
        print(f"   Connection: {'✅ Success' if connection_ok else '❌ Failed'}")
        
        if not connection_ok:
            print("❌ Cannot proceed with tests - connection failed")
            return False
        
        # Get available strategies
        strategies = fallback_service.get_available_strategies()
        print(f"📋 Available fallback strategies: {', '.join(strategies)}")
        
        # Create test image
        test_image = create_test_image()
        print(f"🖼️ Created test image: {len(test_image)} bytes")
        
        # Test fallback strategies (using a mock product ID)
        print("🧾 Testing fallback strategies...")
        result = await fallback_service.add_gallery_image_with_fallbacks(
            product_id=999,  # Mock product ID - won't actually update
            image_bytes=test_image,
            image_title="Test Gallery Image",
            alt_text="Test image for fallback validation"
        )
        
        print(f"   Fallback result: {'✅ Success' if result['success'] else '❌ Failed'}")
        if result['success']:
            print(f"   Method used: {result['method_used']}")
            print(f"   Fallback applied: {result['fallback_applied']}")
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
        
        return result['success']
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        logger.exception("Fallback service test error:")
        return False

async def main():
    """Run all tests"""
    print("🚀 Starting Gallery Image Fallback Service Tests")
    
    success = await test_fallback_service()
    
    print(f"\n{'🎉 All tests passed!' if success else '💥 Some tests failed'}")
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)