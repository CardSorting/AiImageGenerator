#!/usr/bin/env python3
"""
Test the complete sync upload flow to identify the concurrency issue
"""
import asyncio
import logging
from services.image_orchestration_service import ImageOrchestrationService
from config import Config

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_complete_sync_flow():
    """Test the complete workflow that happens when users generate images"""
    try:
        # Initialize config
        config = Config()
        
        # Initialize WooCommerce service like the bot does
        woocommerce_service = None
        if config.woocommerce_enabled:
            from services.woocommerce_service_v2 import WooCommerceService
            woocommerce_service = WooCommerceService(
                config.woocommerce_store_url,
                config.woocommerce_consumer_key,
                config.woocommerce_consumer_secret,
                config.wp_username,
                config.wp_password
            )
            logger.info("WooCommerce service initialized for testing")
        else:
            logger.info("WooCommerce not enabled - check configuration")
        
        logger.info("Initializing ImageOrchestrationService...")
        image_service = ImageOrchestrationService(
            gemini_api_key=REDACTED_SECRET,
            fal_api_key=config.fal_api_key,
            woocommerce_service=woocommerce_service
        )
        
        # Create test image data (simulating what the bot would do)
        from PIL import Image
        import io
        
        test_image = Image.new('RGB', (100, 100), color='blue')
        image_buffer = io.BytesIO()
        test_image.save(image_buffer, format='PNG')
        image_bytes = image_buffer.getvalue()
        
        logger.info(f"Created test image: {len(image_bytes)} bytes")
        
        # Test the complete workflow that happens during actual bot operations
        logger.info("Testing complete sync workflow...")
        
        # Simulate the workflow from sync queue
        if image_service.woocommerce_service:
            logger.info("WooCommerce service available, testing sync...")
            result = await image_service.woocommerce_service.sync_image_as_product(
                image_bytes=image_bytes,
                prompt="Test WordPress sync workflow",
                user_name="test_user",
                user_id=12345,
                aspect_ratio="16:9"
            )
            
            if result:
                logger.info(f"✅ Sync workflow successful: {result['product_name']}")
                logger.info(f"Product ID: {result.get('product_id')}")
                return True
            else:
                logger.error("❌ Sync workflow failed")
                return False
        else:
            logger.error("WooCommerce service not available")
            return False
            
    except Exception as e:
        logger.error(f"Error in sync workflow test: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return False

async def test_concurrent_uploads():
    """Test concurrent uploads to see if there's a race condition"""
    try:
        config = Config()
        
        logger.info("Testing concurrent upload scenario...")
        
        # Create multiple test images
        from PIL import Image
        import io
        
        test_images = []
        for i in range(3):
            test_image = Image.new('RGB', (100, 100), color=['red', 'green', 'blue'][i])
            image_buffer = io.BytesIO()
            test_image.save(image_buffer, format='PNG')
            test_images.append(image_buffer.getvalue())
        
        # Initialize WooCommerce service like the bot does
        woocommerce_service = None
        if config.woocommerce_enabled:
            from services.woocommerce_service_v2 import WooCommerceService
            woocommerce_service = WooCommerceService(
                config.woocommerce_store_url,
                config.woocommerce_consumer_key,
                config.woocommerce_consumer_secret,
                config.wp_username,
                config.wp_password
            )
            logger.info("WooCommerce service initialized for concurrent testing")
        
        # Initialize service
        image_service = ImageOrchestrationService(
            gemini_api_key=REDACTED_SECRET,
            fal_api_key=config.fal_api_key,
            woocommerce_service=woocommerce_service
        )
        
        async def sync_single_image(image_bytes, index):
            """Sync a single image"""
            try:
                if image_service.woocommerce_service:
                    result = await image_service.woocommerce_service.sync_image_as_product(
                        image_bytes=image_bytes,
                        prompt=f"Test concurrent upload {index}",
                        user_name=f"test_user_{index}",
                        user_id=12345 + index,
                        aspect_ratio="16:9"
                    )
                    if result:
                        logger.info(f"✅ Concurrent upload {index} successful: {result['product_name']}")
                        return True
                    else:
                        logger.error(f"❌ Concurrent upload {index} failed")
                        return False
                else:
                    logger.error(f"WooCommerce service not available for upload {index}")
                    return False
            except Exception as e:
                logger.error(f"Error in concurrent upload {index}: {e}")
                return False
        
        # Run concurrent uploads
        logger.info("Running 3 concurrent uploads...")
        tasks = [sync_single_image(img, i) for i, img in enumerate(test_images)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        success_count = sum(1 for r in results if r is True)
        logger.info(f"Concurrent upload results: {success_count}/3 successful")
        
        return success_count == 3
        
    except Exception as e:
        logger.error(f"Error in concurrent upload test: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    async def main():
        logger.info("Starting comprehensive sync workflow tests...")
        
        # Test 1: Single sync workflow
        logger.info("\n=== Test 1: Single Sync Workflow ===")
        single_result = await test_complete_sync_flow()
        
        # Test 2: Concurrent uploads
        logger.info("\n=== Test 2: Concurrent Upload Scenario ===")
        concurrent_result = await test_concurrent_uploads()
        
        # Summary
        logger.info("\n=== Test Summary ===")
        logger.info(f"Single sync workflow: {'✅ PASS' if single_result else '❌ FAIL'}")
        logger.info(f"Concurrent uploads: {'✅ PASS' if concurrent_result else '❌ FAIL'}")
        
        if single_result and concurrent_result:
            logger.info("✅ All tests passed - WordPress authentication working correctly")
        else:
            logger.info("❌ Some tests failed - WordPress authentication issue identified")
    
    asyncio.run(main())