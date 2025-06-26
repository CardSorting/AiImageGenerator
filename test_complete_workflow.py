#!/usr/bin/env python3
"""
Test complete WooCommerce workflow with image upload
"""
import asyncio
import os
from services.woocommerce_service_v2 import WooCommerceService

async def test_complete_workflow():
    """Test complete image sync workflow"""
    
    # Get credentials
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    
    if not all([store_url, consumer_key, consumer_secret]):
        print("❌ Missing WooCommerce credentials")
        return
    
    print("🔧 Testing complete WooCommerce workflow...")
    
    # Initialize service
    wc_service = WooCommerceService(store_url, consumer_key, consumer_secret)
    
    # Test API connection
    if not wc_service.test_connection():
        print("❌ WooCommerce API connection failed")
        return
    
    print("✅ WooCommerce API connected successfully")
    
    # Create test image data (small PNG)
    test_image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\tpHYs\x00\x00\x0b\x13\x00\x00\x0b\x13\x01\x00\x9a\x9c\x18\x00\x00\x00\x0cIDATx\x9cc```\x00\x00\x00\x04\x00\x01\xdd\xcc\xdb\xb0\x00\x00\x00\x00IEND\xaeB`\x82'
    
    # Test complete sync workflow
    print("🧪 Testing complete sync workflow...")
    
    result = await wc_service.sync_image_as_product(
        image_bytes=test_image_bytes,
        prompt="test robotic bee collecting pollen",
        user_name="test_user",
        user_id=12345
    )
    
    if result:
        print(f"✅ Product created successfully: ID {result['product_id']}")
        print(f"   Product name: {result['product_name']}")
        print(f"   Price: ${result['price']}")
        if result.get('image_uploaded'):
            print(f"   ✅ Product image uploaded successfully")
        else:
            print(f"   ⚠️  Product created without image (authentication issue)")
    else:
        print("❌ Product creation failed")
    
    print("\n🏁 Complete workflow test finished!")

if __name__ == "__main__":
    asyncio.run(test_complete_workflow())