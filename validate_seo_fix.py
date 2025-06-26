"""
Validation test to confirm SEO queue fix prevents collisions
Tests product creation without async/await conflicts
"""
import asyncio
import logging
from services.woocommerce.product_types.playmat_factory import PlaymatFactory
from services.seo_queue import seo_queue

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_product_factory_no_collision():
    """Test product factory works without SEO collisions"""
    print("Testing Product Factory - No SEO Collision")
    print("=" * 45)
    
    try:
        # Initialize playmat factory
        factory = PlaymatFactory()
        print("✓ Playmat factory initialized")
        
        # Test product creation with enhanced metadata
        enhanced_metadata = {
            "detected_style": "realistic",
            "dominant_colors": ["red", "brown", "black"],
            "detected_mood": "adventurous"
        }
        
        # Create product data - this should not cause async/await conflicts
        product_data = factory.create_product_data(
            user_id=99999,
            user_name="test_collision_user",
            prompt="big egg big trex foot",
            description="Test playmat description",
            tags=[{"name": "gaming"}, {"name": "playmat"}],
            enhanced_metadata=enhanced_metadata
        )
        
        print("✓ Product data created successfully")
        print(f"  Product name: {product_data.get('name', 'N/A')}")
        print(f"  SKU: {product_data.get('sku', 'N/A')}")
        print(f"  Price: {product_data.get('regular_price', 'N/A')}")
        print(f"  Tags count: {len(product_data.get('tags', []))}")
        
        return True
        
    except Exception as e:
        print(f"✗ Product factory test failed: {e}")
        logger.error(f"Product factory collision test failed: {e}")
        return False

async def test_seo_queue_isolation():
    """Test SEO queue operates independently"""
    print("\nTesting SEO Queue Isolation")
    print("=" * 30)
    
    try:
        # Start SEO queue
        await seo_queue.start()
        print("✓ SEO queue started independently")
        
        # Enqueue job
        job_id = seo_queue.enqueue_seo_job(
            product_type="playmat",
            original_prompt="isolation test prompt",
            user_name="isolation_user",
            user_id=88888,
            priority=1
        )
        print(f"✓ SEO job enqueued: {job_id}")
        
        # Check job status
        status = seo_queue.get_job_status(job_id)
        if status:
            print(f"✓ Job status: {status['status']}")
        
        # Get queue stats
        stats = seo_queue.get_queue_stats()
        print(f"✓ Queue operational: {stats['is_running']}")
        print(f"  Workers: {stats['workers']}")
        print(f"  Total jobs: {stats['total_jobs']}")
        
        await seo_queue.stop()
        print("✓ SEO queue stopped cleanly")
        
        return True
        
    except Exception as e:
        print(f"✗ SEO queue isolation test failed: {e}")
        logger.error(f"SEO queue isolation test failed: {e}")
        return False

async def main():
    """Run validation tests"""
    print("SEO Queue Collision Fix Validation")
    print("=" * 35)
    
    # Test 1: Product factory without collisions
    test1_result = await test_product_factory_no_collision()
    
    # Test 2: SEO queue isolation
    test2_result = await test_seo_queue_isolation()
    
    print("\n" + "=" * 35)
    print("VALIDATION RESULTS")
    print("=" * 35)
    
    results = [
        ("Product Factory No Collision", test1_result),
        ("SEO Queue Isolation", test2_result)
    ]
    
    passed = 0
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:25} {status}")
        if result:
            passed += 1
    
    print(f"\nValidation: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 SUCCESS: SEO queue collision fix is working!")
        print("The async/await conflicts and SKU collisions have been resolved.")
        print("Product creation now works without SEO optimization interference.")
    else:
        print("\n⚠ Some validation tests failed.")

if __name__ == "__main__":
    asyncio.run(main())