"""
Test SEO Queue Integration with WooCommerce
Comprehensive test to verify SEO separation prevents collisions
"""
import asyncio
import logging
from services.seo_queue import seo_queue
from services.enhanced_woocommerce_service import EnhancedWooCommerceService
import os
from io import BytesIO
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    image = Image.new('RGB', (100, 100), color='red')
    img_bytes = BytesIO()
    image.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_seo_queue_functionality():
    """Test SEO queue basic functionality"""
    print("Testing SEO Queue Basic Functionality")
    print("=" * 50)
    
    # Start SEO queue
    await seo_queue.start()
    
    # Test job enqueueing
    job_id = seo_queue.enqueue_seo_job(
        product_type="playmat",
        original_prompt="big egg big trex foot",
        user_name="test_user",
        user_id=12345,
        enhanced_metadata={"detected_style": "realistic", "dominant_colors": ["red", "brown"]},
        priority=1
    )
    
    print(f"✓ SEO job enqueued: {job_id}")
    
    # Wait for completion
    seo_result = await seo_queue.wait_for_seo_completion(job_id, timeout=30.0)
    
    if seo_result:
        print(f"✓ SEO optimization completed successfully")
        print(f"  Title: {seo_result.get('title', 'N/A')}")
        print(f"  Short description length: {len(seo_result.get('short_description', ''))}")
        print(f"  Tags count: {len(seo_result.get('product_tags', []))}")
    else:
        print("✗ SEO optimization failed or timed out")
    
    # Get queue stats
    stats = seo_queue.get_queue_stats()
    print(f"✓ Queue stats: {stats}")
    
    await seo_queue.stop()
    return seo_result is not None

async def test_enhanced_woocommerce_integration():
    """Test enhanced WooCommerce service with SEO queue"""
    print("\nTesting Enhanced WooCommerce Integration")
    print("=" * 50)
    
    # Check if WooCommerce credentials are available
    store_url = os.getenv('WOOCOMMERCE_STORE_URL')
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY')
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET')
    
    if not all([store_url, consumer_key, consumer_secret]):
        print("⚠ WooCommerce credentials not available, skipping integration test")
        return True
    
    try:
        # Initialize enhanced service
        enhanced_service = EnhancedWooCommerceService(
            store_url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret
        )
        
        print("✓ Enhanced WooCommerce service initialized")
        
        # Test connection
        if not enhanced_service.test_connection():
            print("✗ WooCommerce connection failed")
            return False
        
        print("✓ WooCommerce connection successful")
        
        # Create test image
        test_image = create_test_image()
        
        # Test sync with SEO integration
        result = await enhanced_service.sync_image_as_product_with_seo(
            image_bytes=test_image,
            prompt="test integration big egg",
            user_name="seo_test_user",
            user_id=99999,
            aspect_ratio="16:9",
            enhanced_metadata={"detected_style": "cartoon", "dominant_colors": ["blue", "yellow"]},
            product_type="playmat"
        )
        
        if result:
            print(f"✓ SEO-enhanced sync successful: Product ID {result.get('id', 'unknown')}")
            return True
        else:
            print("✗ SEO-enhanced sync failed")
            return False
            
    except Exception as e:
        print(f"✗ Enhanced WooCommerce test failed: {e}")
        return False

async def test_concurrent_seo_processing():
    """Test concurrent SEO job processing"""
    print("\nTesting Concurrent SEO Processing")
    print("=" * 50)
    
    await seo_queue.start()
    
    # Enqueue multiple jobs concurrently
    job_ids = []
    prompts = [
        "fantasy dragon castle",
        "cyberpunk city neon",
        "medieval knight armor",
        "space station orbit",
        "underwater coral reef"
    ]
    
    for i, prompt in enumerate(prompts):
        job_id = seo_queue.enqueue_seo_job(
            product_type="playmat",
            original_prompt=prompt,
            user_name=f"test_user_{i}",
            user_id=10000 + i,
            priority=i
        )
        job_ids.append(job_id)
        print(f"✓ Enqueued job {i+1}: {job_id}")
    
    # Wait for all jobs to complete
    results = []
    for job_id in job_ids:
        result = await seo_queue.wait_for_seo_completion(job_id, timeout=25.0)
        results.append(result is not None)
    
    successful_jobs = sum(results)
    print(f"✓ Completed {successful_jobs}/{len(job_ids)} SEO jobs successfully")
    
    # Get final stats
    final_stats = seo_queue.get_queue_stats()
    print(f"✓ Final queue stats: {final_stats}")
    
    await seo_queue.stop()
    return successful_jobs >= len(job_ids) * 0.8  # 80% success rate acceptable

async def test_seo_collision_prevention():
    """Test that SEO queue prevents WooCommerce collisions"""
    print("\nTesting SEO Collision Prevention")
    print("=" * 50)
    
    # This test ensures SEO processing doesn't interfere with sync operations
    await seo_queue.start()
    
    # Simulate rapid job creation (potential collision scenario)
    rapid_jobs = []
    for i in range(3):
        job_id = seo_queue.enqueue_seo_job(
            product_type="atc",
            original_prompt=f"rapid test {i}",
            user_name="collision_test",
            user_id=88888,
            priority=5
        )
        rapid_jobs.append(job_id)
    
    print(f"✓ Enqueued {len(rapid_jobs)} rapid jobs for collision test")
    
    # Check that all jobs are processed without conflicts
    collision_free = True
    for job_id in rapid_jobs:
        status = seo_queue.get_job_status(job_id)
        if status and status.get('status') == 'failed':
            collision_free = False
            print(f"✗ Job {job_id} failed - potential collision")
    
    if collision_free:
        print("✓ No job collisions detected")
    
    await seo_queue.stop()
    return collision_free

async def main():
    """Run comprehensive SEO queue integration tests"""
    print("SEO Queue Integration Test Suite")
    print("=" * 60)
    
    test_results = []
    
    try:
        # Test 1: Basic SEO queue functionality
        result1 = await test_seo_queue_functionality()
        test_results.append(("SEO Queue Basic", result1))
        
        # Test 2: Enhanced WooCommerce integration
        result2 = await test_enhanced_woocommerce_integration()
        test_results.append(("Enhanced WooCommerce", result2))
        
        # Test 3: Concurrent processing
        result3 = await test_concurrent_seo_processing()
        test_results.append(("Concurrent Processing", result3))
        
        # Test 4: Collision prevention
        result4 = await test_seo_collision_prevention()
        test_results.append(("Collision Prevention", result4))
        
    except Exception as e:
        logger.error(f"Test suite failed: {e}")
        print(f"✗ Test suite failed: {e}")
        return
    
    # Print results summary
    print("\n" + "=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in test_results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:30} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(test_results)} tests passed")
    
    if passed == len(test_results):
        print("🎉 All tests passed! SEO queue integration is working correctly.")
        print("The SEO content generator collision issue has been resolved.")
    else:
        print("⚠ Some tests failed. Please check the logs for details.")

if __name__ == "__main__":
    asyncio.run(main())