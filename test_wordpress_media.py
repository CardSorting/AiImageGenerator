#!/usr/bin/env python3
"""
Test WordPress media upload functionality and diagnose authentication issues
"""
import asyncio
import os
from services.wordpress_media_service import WordPressMediaService
from services.woocommerce_service_v2 import WooCommerceService

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    # Minimal 1x1 pixel PNG
    return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\tpHYs\x00\x00\x0b\x13\x00\x00\x0b\x13\x01\x00\x9a\x9c\x18\x00\x00\x00\x0cIDATx\x9cc```\x00\x00\x00\x04\x00\x01\xdd\xcc\xdb\xb0\x00\x00\x00\x00IEND\xaeB`\x82'

async def test_wordpress_media_service():
    """Test WordPress media service functionality"""
    print("🧪 Testing WordPress Media Upload Service")
    print("=" * 50)
    
    # Get credentials
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    wp_username = os.getenv('WP_USERNAME', '').strip()
    wp_password = os.getenv('WP_APP_PASSWORD', '').strip()
    
    if not all([store_url, consumer_key, consumer_secret]):
        print("❌ Missing WooCommerce credentials")
        return
    
    print(f"Store URL: {store_url}")
    print(f"WooCommerce Auth: {'✅' if consumer_key and consumer_secret else '❌'}")
    print(f"WordPress Auth: {'✅' if wp_username and wp_password else '❌'}")
    print()
    
    # Test with different authentication methods
    auth_methods = []
    
    if wp_username and wp_password:
        auth_methods.append(("WordPress Basic Auth", wp_username, wp_password, None, None))
    
    if consumer_key and consumer_secret:
        auth_methods.append(("WooCommerce OAuth", None, None, consumer_key, consumer_secret))
    
    if not auth_methods:
        print("❌ No authentication methods available")
        return
    
    test_image = create_test_image()
    
    for auth_name, username, password, c_key, c_secret in auth_methods:
        print(f"🔐 Testing {auth_name}")
        print("-" * 30)
        
        # Initialize media service
        media_service = WordPressMediaService(
            store_url=store_url,
            username=username,
            password=password,
            consumer_key=c_key,
            consumer_secret=c_secret
        )
        
        # Test media upload permissions
        can_upload, message = media_service.test_media_upload_permission()
        print(f"   Permission Test: {'✅' if can_upload else '❌'} {message}")
        
        if can_upload:
            # Try actual upload
            try:
                result = await media_service.upload_image(
                    image_bytes=test_image,
                    filename="test_upload.png",
                    alt_text="Test image upload",
                    title="Media Service Test"
                )
                
                if result:
                    print(f"   ✅ Upload successful!")
                    print(f"   Media ID: {result['id']}")
                    print(f"   Media URL: {result['url']}")
                else:
                    print(f"   ❌ Upload failed - no result returned")
                    
            except Exception as upload_error:
                print(f"   ❌ Upload failed: {upload_error}")
        
        # Get upload requirements
        requirements = media_service.get_upload_requirements()
        print(f"   Site Info: {requirements.get('site_name', 'Unknown')}")
        
        print()

async def test_integrated_woocommerce_upload():
    """Test the integrated WooCommerce service with new media upload"""
    print("🛍️ Testing Integrated WooCommerce Upload")
    print("=" * 50)
    
    # Get credentials
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    wp_username = os.getenv('WP_USERNAME', '').strip()
    wp_password = os.getenv('WP_APP_PASSWORD', '').strip()
    
    if not all([store_url, consumer_key, consumer_secret]):
        print("❌ Missing WooCommerce credentials")
        return
    
    # Initialize WooCommerce service with WordPress credentials
    wc_service = WooCommerceService(
        store_url=store_url,
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
        wp_username=wp_username,
        wp_password=wp_password
    )
    
    # Test connection
    if not wc_service.test_connection():
        print("❌ WooCommerce connection failed")
        return
    
    print("✅ WooCommerce connection successful")
    
    # Test product creation with image upload
    test_image = create_test_image()
    
    result = wc_service._sync_image_sync(
        image_bytes=test_image,
        prompt="test robotic bee in a winter garden",
        user_name="test_user",
        user_id=12345
    )
    
    if result:
        print("✅ Product creation successful!")
        print(f"   Product ID: {result['product_id']}")
        print(f"   Product Name: {result['product_name']}")
        print(f"   Product URL: {result['product_url']}")
    else:
        print("❌ Product creation failed")

async def main():
    """Run all tests"""
    try:
        await test_wordpress_media_service()
        await test_integrated_woocommerce_upload()
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())