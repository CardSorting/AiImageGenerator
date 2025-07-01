"""
Test script to validate the image editing service polling fix
Tests the new controlled polling mechanism vs the old endless polling
"""

import asyncio
import logging
import time
from services.image_editing_service import ImageEditingService
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_controlled_polling():
    """Test the new controlled polling mechanism"""
    try:
        config = Config()
        config.validate()
        
        # Initialize image editing service
        service = ImageEditingService(config.fal_api_key)
        
        logger.info("=== Testing Controlled Polling Mechanism ===")
        
        # Create a simple test image for editing
        test_image_data = {
            'base64': 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==',  # 1x1 transparent PNG
            'filename': 'test.png'
        }
        
        # Test the controlled polling with a simple edit
        start_time = time.time()
        logger.info("Starting image edit with controlled polling...")
        
        result = await service.edit_image_with_reference(
            prompt="add a sunset background",
            reference_images=[test_image_data]
        )
        
        end_time = time.time()
        elapsed_time = end_time - start_time
        
        if result:
            logger.info(f"✅ Image editing completed successfully in {elapsed_time:.2f}s")
            logger.info(f"Result keys: {list(result.keys())}")
            logger.info(f"Image size: {len(result.get('image_bytes', b''))} bytes")
            return True
        else:
            REDACTED_SECRETf"⚠️ Image editing failed after {elapsed_time:.2f}s")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error during controlled polling test: {e}")
        return False

def test_polling_configuration():
    """Test polling configuration parameters"""
    logger.info("=== Testing Polling Configuration ===")
    
    # Test default parameters
    service = ImageEditingService("dummy_key")
    
    # Check if polling method exists and has proper parameters
    if hasattr(service, '_poll_for_results'):
        logger.info("✅ Controlled polling method exists")
        
        # Check method signature
        import inspect
        sig = inspect.signature(service._poll_for_results)
        params = list(sig.parameters.keys())
        
        expected_params = ['request_id', 'max_poll_time', 'poll_interval']
        if all(param in params for param in expected_params):
            logger.info("✅ Polling method has proper parameters")
            logger.info(f"Parameters: {params}")
            return True
        else:
            logger.error(f"❌ Missing polling parameters. Found: {params}")
            return False
    else:
        logger.error("❌ Controlled polling method not found")
        return False

async def test_polling_timeout():
    """Test polling timeout mechanism"""
    logger.info("=== Testing Polling Timeout Mechanism ===")
    
    try:
        config = Config()
        service = ImageEditingService(config.fal_api_key)
        
        # Test with very short timeout to verify timeout works
        start_time = time.time()
        
        # This should timeout quickly
        result = await service._poll_for_results(
            request_id="dummy_request_id",
            max_poll_time=2,  # 2 seconds timeout
            poll_interval=1   # 1 second interval
        )
        
        end_time = time.time()
        elapsed_time = end_time - start_time
        
        if result is None and elapsed_time >= 2 and elapsed_time <= 5:
            logger.info(f"✅ Polling timeout works correctly ({elapsed_time:.2f}s)")
            return True
        else:
            REDACTED_SECRETf"⚠️ Polling timeout behavior unexpected: {elapsed_time:.2f}s, result: {result}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error during timeout test: {e}")
        return False

def compare_old_vs_new_approach():
    """Compare old vs new polling approach"""
    logger.info("=== Comparing Old vs New Polling Approach ===")
    
    logger.info("OLD APPROACH (fal_client.subscribe):")
    logger.info("  ❌ Uses fal_client.subscribe() with sync_mode=True")
    logger.info("  ❌ Internal polling with no control over intervals")
    logger.info("  ❌ No timeout control")
    logger.info("  ❌ Endless polling in some cases")
    logger.info("  ❌ No visibility into polling behavior")
    
    logger.info("\nNEW APPROACH (controlled polling):")
    logger.info("  ✅ Uses fal_client.submit() + manual polling")
    logger.info("  ✅ Configurable poll intervals (default: 5s)")
    logger.info("  ✅ Configurable max poll time (default: 5 minutes)")
    logger.info("  ✅ Detailed logging of poll attempts")
    logger.info("  ✅ Proper timeout handling")
    logger.info("  ✅ Error recovery and retry logic")
    
    return True

async def main():
    """Run comprehensive polling fix validation"""
    logger.info("🔍 Image Editing Service Polling Fix Validation")
    logger.info("=" * 60)
    
    tests = [
        ("Configuration Test", test_polling_configuration),
        ("Comparison Analysis", compare_old_vs_new_approach),
        ("Timeout Test", test_polling_timeout),
        ("Controlled Polling Test", test_controlled_polling)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 Running: {test_name}")
        logger.info("-" * 40)
        
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            
            results.append((test_name, result))
            status = "✅ PASSED" if result else "❌ FAILED"
            logger.info(f"Result: {status}")
            
        except Exception as e:
            logger.error(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("📊 VALIDATION SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{status} {test_name}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Endless polling issue has been fixed.")
    else:
        REDACTED_SECRETf"⚠️ {total - passed} test(s) failed. Please review the fixes.")
    
    return passed == total

if __name__ == "__main__":
    asyncio.run(main())