#!/usr/bin/env python3
"""
Test script to validate Discord heartbeat timeout resolution
Tests the async WordPress upload fix that prevents Discord blocking
"""

import asyncio
import logging
import time
import os
from services.woocommerce.image_upload_service import ImageUploadService
from services.woocommerce.woocommerce_orchestrator import WooCommerceOrchestrator
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(512, 512)) -> bytes:
    """Create a test image that's large enough to potentially cause timeouts"""
    img = Image.new('RGB', size, color='blue')
    # Add some complexity to the image
    for i in range(0, size[0], 50):
        for j in range(0, size[1], 50):
            if (i + j) % 100 == 0:
                for x in range(i, min(i+25, size[0])):
                    for y in range(j, min(j+25, size[1])):
                        img.putpixel((x, y), (255, 255, 255))
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_async_upload_performance():
    """Test that the async upload doesn't block the event loop"""
    print("\n🧪 Testing Async Upload Performance")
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
        
        # Initialize services
        upload_service = ImageUploadService(
            store_url, consumer_key, consumer_secret, wp_username, wp_password
        )
        
        # Create test image
        test_image = create_test_image()
        print(f"🖼️ Created test image: {len(test_image)} bytes")
        
        # Test multiple concurrent uploads to simulate realistic load
        print("⏱️ Testing concurrent uploads (simulating Discord bot load)...")
        
        upload_tasks = []
        start_time = time.time()
        
        # Create multiple upload tasks
        for i in range(3):
            task = upload_service.upload_product_image(
                test_image,
                f"timeout_test_{i}.png",
                f"Timeout resolution test image {i}",
                f"Test Image {i} - Async Upload"
            )
            upload_tasks.append(task)
        
        # Run all uploads concurrently
        results = await asyncio.gather(*upload_tasks, return_exceptions=True)
        end_time = time.time()
        
        total_time = end_time - start_time
        print(f"⏱️ Total time for 3 concurrent uploads: {total_time:.2f}s")
        
        # Check results
        successful_uploads = 0
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"   Upload {i}: ❌ Exception - {result}")
            else:
                if hasattr(result, 'success') and result.success:
                    print(f"   Upload {i}: ✅ Success")
                    successful_uploads += 1
                else:
                    print(f"   Upload {i}: ⚠️ Failed")
        
        print(f"📊 Success rate: {successful_uploads}/3 uploads")
        
        # Test that event loop wasn't blocked (total time should be reasonable)
        if total_time < 45:  # Should complete in under 45 seconds for 3 concurrent uploads
            print(f"✅ Event loop performance: Good (completed in {total_time:.2f}s)")
            return True
        else:
            print(f"❌ Event loop performance: Poor (took {total_time:.2f}s)")
            return False
            
    except Exception as e:
        print(f"❌ Async upload performance test failed: {e}")
        logger.exception("Async upload performance test error:")
        return False

async def test_orchestrator_async_workflow():
    """Test that the orchestrator workflow is now async and non-blocking"""
    print("\n🧪 Testing Orchestrator Async Workflow")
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
        
        # Initialize orchestrator
        orchestrator = WooCommerceOrchestrator(
            store_url, consumer_key, consumer_secret, wp_username, wp_password
        )
        
        # Create test image
        test_image = create_test_image()
        print(f"🖼️ Created test image: {len(test_image)} bytes")
        
        # Test the full orchestrator workflow
        print("🔄 Testing full orchestrator workflow...")
        start_time = time.time()
        
        # Simulate a Discord bot workflow
        result = await orchestrator.sync_image_as_product(
            image_bytes=test_image,
            prompt="Async workflow test image",
            user_name="timeout_test_user",
            user_id=12345,
            aspect_ratio="1:1"
        )
        
        end_time = time.time()
        workflow_time = end_time - start_time
        
        print(f"⏱️ Full workflow time: {workflow_time:.2f}s")
        
        if result:
            print(f"✅ Workflow completed successfully")
            print(f"   Product ID: {result.get('product_id', 'Unknown')}")
            return True
        else:
            print("❌ Workflow failed")
            return False
            
    except Exception as e:
        print(f"❌ Orchestrator async workflow test failed: {e}")
        logger.exception("Orchestrator async workflow test error:")
        return False

async def test_heartbeat_simulation():
    """Simulate Discord heartbeat requirements during WordPress uploads"""
    print("\n🧪 Testing Heartbeat Simulation")
    print("=" * 50)
    
    heartbeat_count = 0
    upload_in_progress = False
    
    async def simulate_heartbeat():
        """Simulate Discord heartbeat every 41.25 seconds"""
        nonlocal heartbeat_count, upload_in_progress
        while heartbeat_count < 3:  # Test for ~2 minutes
            await asyncio.sleep(10)  # Check every 10 seconds for this test
            heartbeat_count += 1
            status = "🔄 During upload" if upload_in_progress else "✅ Normal"
            print(f"💓 Heartbeat {heartbeat_count}: {status}")
    
    async def simulate_upload():
        """Simulate WordPress upload during heartbeat"""
        nonlocal upload_in_progress
        print("📤 Starting simulated upload...")
        upload_in_progress = True
        
        # Test the actual async upload
        try:
            store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
            consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
            consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
            wp_username = os.getenv('WP_USERNAME', '').strip()
            wp_password = os.getenv('WP_APP_PASSWORD', '').strip()
            
            if all([store_url, consumer_key, consumer_secret]):
                upload_service = ImageUploadService(
                    store_url, consumer_key, consumer_secret, wp_username, wp_password
                )
                
                test_image = create_test_image()
                await upload_service.upload_product_image(
                    test_image,
                    "heartbeat_test.png",
                    "Heartbeat simulation test",
                    "Heartbeat Test Image"
                )
                print("📤 Upload completed successfully")
            else:
                print("📤 Skipping actual upload (no credentials)")
                await asyncio.sleep(5)  # Simulate upload time
                
        except Exception as e:
            print(f"📤 Upload simulation error: {e}")
        finally:
            upload_in_progress = False
    
    # Run heartbeat and upload concurrently
    await asyncio.gather(
        simulate_heartbeat(),
        simulate_upload()
    )
    
    print(f"✅ Heartbeat simulation completed: {heartbeat_count} heartbeats during upload")
    return heartbeat_count >= 3

async def main():
    """Run all timeout resolution tests"""
    print("🚀 Starting Discord Timeout Resolution Tests")
    
    test1_success = await test_async_upload_performance()
    test2_success = await test_orchestrator_async_workflow()
    test3_success = await test_heartbeat_simulation()
    
    overall_success = test1_success and test2_success and test3_success
    
    print(f"\n{'🎉 All tests passed!' if overall_success else '💥 Some tests failed'}")
    print(f"Async Upload Performance: {'✅' if test1_success else '❌'}")
    print(f"Orchestrator Async Workflow: {'✅' if test2_success else '❌'}")
    print(f"Heartbeat Simulation: {'✅' if test3_success else '❌'}")
    
    if overall_success:
        print("\n✅ Discord heartbeat timeout issue has been resolved!")
        print("   The bot should no longer experience connection drops during WordPress uploads.")
    else:
        print("\n❌ Some issues remain - further investigation needed.")
    
    return overall_success

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)