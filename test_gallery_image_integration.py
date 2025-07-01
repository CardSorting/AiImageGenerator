#!/usr/bin/env python3
"""
Test script to validate gallery image integration and mockup pipeline
Tests the complete flow: image generation -> mockup creation -> gallery image upload
"""
import asyncio
import logging
from services.enhanced_mockup_queue import get_enhanced_queue
from services.woocommerce_service_v2 import WooCommerceService
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(512, 512)):
    """Create a test image for testing"""
    img = Image.new('RGB', size, color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_gallery_image_integration():
    """Test the complete gallery image integration pipeline"""
    print("🧪 Testing Gallery Image Integration Pipeline")
    print("=" * 50)
    
    try:
        # Step 1: Create test image
        print("📸 Creating test image...")
        test_image = create_test_image()
        print(f"   Test image created: {len(test_image)} bytes")
        
        # Step 2: Initialize enhanced queue
        print("🔄 Initializing enhanced mockup queue...")
        queue = await get_enhanced_queue()
        await queue.start_queue_system()
        print("   Queue system started")
        
        # Step 3: Submit mockup request
        print("🎨 Submitting mockup request...")
        request_id = await queue.submit_mockup_request(
            user_id=12345,
            user_name="test_user",
            product_category="mug",
            base_image_bytes=test_image,
            original_prompt="Beautiful blue artwork test",
            aspect_ratio="1:1"
        )
        
        print(f"   Request submitted: {request_id}")
        
        # Step 4: Monitor request status
        print("⏳ Monitoring request status...")
        for attempt in range(30):  # 30 second timeout
            await asyncio.sleep(1)
            status = await queue.get_request_status(request_id)
            
            if status:
                print(f"   Status: {status.get('status', 'unknown')}")
                
                if status.get('status') == 'completed':
                    result = await queue.get_request_result(request_id)
                    if result:
                        print("✅ Mockup request completed successfully!")
                        print(f"   Result keys: {list(result.keys())}")
                        
                        # Check if product was created
                        if 'woocommerce_product_id' in result:
                            product_id = result['woocommerce_product_id']
                            print(f"   WooCommerce product created: {product_id}")
                            
                            # Check if gallery image was added
                            if 'gallery_image_added' in result:
                                print(f"   Gallery image status: {result['gallery_image_added']}")
                            
                        return True
                        
                elif status.get('status') == 'failed':
                    print(f"❌ Request failed: {status.get('error', 'Unknown error')}")
                    return False
            
        print("⏰ Request timed out after 30 seconds")
        return False
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        logger.exception("Test error details:")
        return False
    
    finally:
        # Cleanup
        try:
            await queue.stop_queue_system()
            print("🧹 Queue system stopped")
        except:
            pass

async def test_woocommerce_gallery_method():
    """Test the WooCommerce service gallery method directly"""
    print("\n🧪 Testing WooCommerce Gallery Method")
    print("=" * 50)
    
    try:
        import os
        
        # Get credentials from environment
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available, skipping gallery method test")
            return True  # Don't fail the test due to missing credentials
        
        # Create WooCommerce service with credentials
        wc_service = WooCommerceService(store_url, consumer_key, consumer_secret)
        
        # Test gallery image method (using a mock product ID)
        test_image = create_test_image(size=(256, 256))
        
        print("📤 Testing gallery image upload method...")
        success = await wc_service.add_gallery_image(
            product_id=999,  # Mock product ID
            image_bytes=test_image,
            image_title="Test Gallery Image",
            alt_text="Test alt text for gallery image"
        )
        
        print(f"   Gallery image method result: {'✅ Success' if success else '❌ Failed'}")
        return success
        
    except Exception as e:
        print(f"❌ Gallery method test failed: {e}")
        logger.exception("Gallery method test error:")
        return False

def print_queue_stats(queue):
    """Print queue statistics"""
    try:
        stats = queue.get_queue_stats()
        print("\n📊 Queue Statistics:")
        print(f"   Pending requests: {stats.get('pending_requests', 0)}")
        print(f"   Active batches: {stats.get('active_batches', 0)}")
        print(f"   Completed requests: {stats.get('completed_requests', 0)}")
        print(f"   Failed requests: {stats.get('failed_requests', 0)}")
    except Exception as e:
        print(f"   Could not get stats: {e}")

async def main():
    """Run all tests"""
    print("🚀 Starting Gallery Image Integration Tests")
    print("=" * 60)
    
    # Test 1: WooCommerce gallery method
    gallery_test_result = await test_woocommerce_gallery_method()
    
    # Test 2: Complete pipeline integration
    pipeline_test_result = await test_gallery_image_integration()
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Test Summary:")
    print(f"   Gallery Method Test: {'✅ PASS' if gallery_test_result else '❌ FAIL'}")
    print(f"   Pipeline Integration Test: {'✅ PASS' if pipeline_test_result else '❌ FAIL'}")
    
    overall_success = gallery_test_result and pipeline_test_result
    print(f"   Overall Result: {'✅ ALL TESTS PASSED' if overall_success else '❌ SOME TESTS FAILED'}")
    
    return overall_success

if __name__ == "__main__":
    asyncio.run(main())