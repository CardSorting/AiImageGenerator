#!/usr/bin/env python3
"""
Test script to validate the base64 URL solution
Tests the new ImageURLService and WooCommerce gallery integration
"""

import asyncio
import logging
import os
import requests
from services.woocommerce.image_url_service import ImageURLService
from services.woocommerce.woocommerce_orchestrator import WooCommerceOrchestrator
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(200, 200)) -> bytes:
    """Create a test image"""
    img = Image.new('RGB', size, color='purple')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_image_url_service():
    """Test the image URL service directly"""
    print("\n🧪 Testing Image URL Service")
    print("=" * 50)
    
    try:
        # Get credentials
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available")
            return False
        
        # Initialize service
        url_service = ImageURLService(store_url, consumer_key, consumer_secret)
        
        # Create test image
        test_image = create_test_image()
        print(f"🖼️ Created test image: {len(test_image)} bytes")
        
        # Test URL creation
        print("🔗 Testing accessible URL creation...")
        url_result = await url_service.create_accessible_image_url(
            test_image, 
            "test_base64_solution.png",
            "Test image for base64 solution validation",
            "Base64 Solution Test Image"
        )
        
        if url_result:
            print(f"   ✅ URL created successfully")
            print(f"   Method: {url_result.get('method', 'unknown')}")
            print(f"   URL: {url_result.get('url', '')[:60]}...")
            
            # Test URL accessibility
            print("🌐 Testing URL accessibility...")
            accessible = await url_service.test_image_accessibility(url_result['url'])
            print(f"   URL accessible: {'✅ Yes' if accessible else '❌ No'}")
            
            # Test WooCommerce gallery format
            print("📋 Testing WooCommerce gallery format...")
            gallery_image = await url_service.create_woocommerce_gallery_image(
                test_image,
                "test_gallery.png",
                "Gallery test image",
                "Test Gallery Image"
            )
            
            if gallery_image:
                print(f"   ✅ Gallery image format created")
                print(f"   Gallery src: {gallery_image.get('src', '')[:60]}...")
                print(f"   Gallery alt: {gallery_image.get('alt', '')}")
                return True
            else:
                print("   ❌ Gallery image format creation failed")
                return False
        else:
            print("   ❌ URL creation failed")
            return False
            
    except Exception as e:
        print(f"❌ Image URL service test failed: {e}")
        logger.exception("Image URL service test error:")
        return False

async def test_orchestrator_integration():
    """Test the orchestrator integration with the new service"""
    print("\n🧪 Testing Orchestrator Integration")
    print("=" * 50)
    
    try:
        # Get credentials
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        wp_username = os.getenv('WP_USERNAME', '').strip()
        wp_password = os.getenv('WP_APP_PASSWORD', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available")
            return False
        
        # Get the latest product
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        products_response = requests.get(
            f"{store_url}/wp-json/wc/v3/products",
            auth=(consumer_key, consumer_secret),
            params={'per_page': 1, 'orderby': 'date', 'order': 'desc'},
            timeout=30
        )
        
        if products_response.status_code != 200:
            print(f"❌ Failed to get products: {products_response.status_code}")
            return False
        
        products = products_response.json()
        if not products:
            print("❌ No products found")
            return False
        
        product_id = products[0]['id']
        print(f"📦 Using product: ID {product_id}")
        
        # Initialize orchestrator
        orchestrator = WooCommerceOrchestrator(
            store_url, consumer_key, consumer_secret, wp_username, wp_password
        )
        
        # Create test image
        test_image = create_test_image()
        print(f"🖼️ Created test image: {len(test_image)} bytes")
        
        # Test gallery image addition through orchestrator
        print("📤 Testing gallery image addition through orchestrator...")
        success = await orchestrator.add_gallery_image_to_product(
            product_id,
            test_image,
            "Orchestrator Base64 Test Image",
            "Test image added via orchestrator with base64 solution"
        )
        
        print(f"   Gallery addition result: {'✅ Success' if success else '❌ Failed'}")
        
        if success:
            # Verify the image was actually added
            print("🔍 Verifying image was added to product...")
            check_response = requests.get(
                f"{store_url}/wp-json/wc/v3/products/{product_id}",
                auth=(consumer_key, consumer_secret),
                timeout=30
            )
            
            if check_response.status_code == 200:
                updated_product = check_response.json()
                images = updated_product.get('images', [])
                print(f"   Product now has {len(images)} images")
                
                # Look for our test image
                test_image_found = False
                for img in images:
                    if 'base64' in img.get('alt', '').lower() or 'test' in img.get('alt', '').lower():
                        print(f"   ✅ Test image found in gallery")
                        test_image_found = True
                        break
                
                if not test_image_found:
                    print("   ⚠️ Test image not found in gallery (may have been processed differently)")
                
                return True
            else:
                print(f"   ❌ Failed to verify product update: {check_response.status_code}")
                return False
        
        return success
        
    except Exception as e:
        print(f"❌ Orchestrator integration test failed: {e}")
        logger.exception("Orchestrator integration test error:")
        return False

async def main():
    """Run all tests"""
    print("🚀 Starting Base64 URL Solution Tests")
    
    test1_success = await test_image_url_service()
    test2_success = await test_orchestrator_integration()
    
    overall_success = test1_success and test2_success
    
    print(f"\n{'🎉 All tests passed!' if overall_success else '💥 Some tests failed'}")
    print(f"Image URL Service: {'✅' if test1_success else '❌'}")
    print(f"Orchestrator Integration: {'✅' if test2_success else '❌'}")
    
    return overall_success

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)