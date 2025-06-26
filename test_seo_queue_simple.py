"""
Simple test to verify SEO queue functionality
Tests basic SEO optimization without WooCommerce integration
"""
import asyncio
import logging
from services.seo_queue import seo_queue

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_basic_seo_queue():
    """Test basic SEO queue functionality"""
    print("Testing Basic SEO Queue Functionality")
    print("=" * 40)
    
    try:
        # Start SEO queue
        await seo_queue.start()
        print("✓ SEO queue started successfully")
        
        # Enqueue a test job
        job_id = seo_queue.enqueue_seo_job(
            product_type="playmat",
            original_prompt="big egg big trex foot",
            user_name="test_user",
            user_id=12345,
            enhanced_metadata={"detected_style": "realistic", "dominant_colors": ["red", "brown"]},
            priority=1
        )
        print(f"✓ SEO job enqueued: {job_id}")
        
        # Check job status
        status = seo_queue.get_job_status(job_id)
        if status:
            print(f"✓ Job status retrieved: {status['status']}")
        
        # Wait for completion
        print("Waiting for SEO optimization to complete...")
        seo_result = await seo_queue.wait_for_seo_completion(job_id, timeout=30.0)
        
        if seo_result:
            print("✓ SEO optimization completed successfully!")
            print(f"  Title: {seo_result.get('title', 'N/A')[:60]}...")
            print(f"  Short description length: {len(seo_result.get('short_description', ''))}")
            print(f"  Long description length: {len(seo_result.get('long_description', ''))}")
            print(f"  Tags count: {len(seo_result.get('product_tags', []))}")
            print(f"  Keywords count: {len(seo_result.get('meta_keywords', []))}")
            return True
        else:
            print("✗ SEO optimization failed or timed out")
            return False
            
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        logger.error(f"SEO queue test failed: {e}")
        return False
    finally:
        # Stop queue
        await seo_queue.stop()
        print("✓ SEO queue stopped")

async def main():
    """Run SEO queue test"""
    print("SEO Queue Simple Test")
    print("=" * 30)
    
    success = await test_basic_seo_queue()
    
    print("\n" + "=" * 30)
    if success:
        print("✅ SEO queue test PASSED")
        print("The SEO optimization system is working correctly")
    else:
        print("❌ SEO queue test FAILED")
        print("Check the logs for more details")

if __name__ == "__main__":
    asyncio.run(main())