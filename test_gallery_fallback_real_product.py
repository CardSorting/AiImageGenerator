#!/usr/bin/env python3
"""
Test script to validate gallery image fallback service with a real product
Uses the most recently created product for testing
"""

import asyncio
import logging
import os
import requests
from services.woocommerce.gallery_image_fallback_service import GalleryImageFallbackService
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(256, 256)) -> bytes:
    """Create a test image for testing"""
    img = Image.new('RGB', size, color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def get_latest_product_id():
    """Get the ID of the most recently created product"""
    try:
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        # Get latest product
        response = requests.get(
            f"{store_url}/wp-json/wc/v3/products",
            auth=(consumer_key, consumer_secret),
            params={'per_page': 1, 'orderby': 'date', 'order': 'desc'},
            timeout=30
        )
        
        if response.status_code == 200:
            products = response.json()
            if products:
                product_id = products[0]['id']
                product_name = products[0]['name']
                print(f"📦 Found latest product: ID {product_id} - {product_name[:50]}...")
                return product_id
        
        print("⚠️ No products found in store")
        return None
        
    except Exception as e:
        print(f"❌ Error getting latest product: {e}")
        return None

async def test_with_real_product():
    """Test the fallback service with a real product"""
    print("\n🧪 Testing Gallery Fallback with Real Product")
    print("=" * 50)
    
    try:
        # Get WooCommerce credentials
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available, skipping test")
            return True
        
        # Get a real product ID
        product_id = await get_latest_product_id()
        if not product_id:
            print("❌ No products available for testing")
            return False
        
        # Initialize fallback service
        fallback_service = GalleryImageFallbackService(store_url, consumer_key, consumer_secret)
        
        # Create test image
        test_image = create_test_image()
        print(f"🖼️ Created test image: {len(test_image)} bytes")
        
        # Test fallback strategies with real product
        print(f"🧾 Testing fallback strategies on product {product_id}...")
        result = await fallback_service.add_gallery_image_with_fallbacks(
            product_id=product_id,
            image_bytes=test_image,
            image_title="Test Gallery Fallback Image",
            alt_text="Test image for fallback validation with real product"
        )
        
        print(f"   Fallback result: {'✅ Success' if result['success'] else '❌ Failed'}")
        if result['success']:
            print(f"   Method used: {result['method_used']}")
            print(f"   Fallback applied: {result['fallback_applied']}")
            print(f"   Details: {result.get('details', 'No details')}")
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
        
        return result['success']
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        logger.exception("Real product test error:")
        return False

async def main():
    """Run the real product test"""
    print("🚀 Starting Gallery Fallback Real Product Test")
    
    success = await test_with_real_product()
    
    print(f"\n{'🎉 Test passed!' if success else '💥 Test failed'}")
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)