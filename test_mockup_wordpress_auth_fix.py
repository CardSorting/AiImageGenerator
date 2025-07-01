#!/usr/bin/env python3
"""
Test the WordPress authentication fix in the enhanced mockup queue
"""
import asyncio
import logging
from services.enhanced_mockup_queue import EnhancedMockupQueue
from config import Config
from PIL import Image
import io

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_mockup_queue_wordpress_auth():
    """Test that WordPress authentication works in the enhanced mockup queue"""
    try:
        # Initialize config
        config = Config()
        
        if not config.woocommerce_enabled:
            logger.error("WooCommerce not enabled - cannot test")
            return False
        
        logger.info("Testing WordPress authentication in enhanced mockup queue...")
        
        # Create test image
        test_image = Image.new('RGB', (100, 100), color='red')
        image_buffer = io.BytesIO()
        test_image.save(image_buffer, format='PNG')
        image_bytes = image_buffer.getvalue()
        
        logger.info(f"Created test image: {len(image_bytes)} bytes")
        
        # Initialize enhanced mockup queue
        queue = EnhancedMockupQueue(
            fal_api_key=config.fal_api_key,
            max_concurrent_jobs=1
        )
        await queue.start()
        
        # Create a mockup request that will trigger WordPress upload
        from services.enhanced_mockup_queue import MockupRequest
        
        request = MockupRequest(
            user_id=12345,
            user_name="test_user_auth",
            channel_id=999888777,
            image_bytes=image_bytes,
            prompt="Test WordPress auth in mockup queue",
            product_type="mug",
            original_image_bytes=image_bytes
        )
        
        logger.info("Submitting mockup request to queue...")
        request_id = await queue.add_request(request)
        logger.info(f"Request ID: {request_id}")
        
        # Wait for processing (with timeout)
        import time
        start_time = time.time()
        timeout = 60  # 60 seconds timeout
        
        while time.time() - start_time < timeout:
            status = await queue.get_request_status(request_id)
            logger.info(f"Request status: {status}")
            
            if status == "completed":
                logger.info("✅ Mockup request completed successfully")
                
                # Get the result
                result = await queue.get_request_result(request_id)
                if result:
                    logger.info(f"✅ Mockup result received: {len(str(result))} chars")
                    return True
                else:
                    logger.error("❌ No result data received")
                    return False
                    
            elif status == "failed":
                logger.error("❌ Mockup request failed")
                result = await queue.get_request_result(request_id)
                if result:
                    logger.error(f"Error details: {result}")
                return False
                
            # Wait before checking again
            await asyncio.sleep(3)
        
        logger.error("❌ Mockup request timed out")
        return False
        
    except Exception as e:
        logger.error(f"Error in mockup WordPress auth test: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return False
    finally:
        if 'queue' in locals():
            await queue.stop()

if __name__ == "__main__":
    async def main():
        logger.info("Starting WordPress authentication fix test for mockup queue...")
        
        result = await test_mockup_queue_wordpress_auth()
        
        logger.info("\n=== Test Summary ===")
        if result:
            logger.info("✅ SUCCESS - WordPress authentication working correctly in mockup queue")
        else:
            logger.info("❌ FAILURE - WordPress authentication still has issues in mockup queue")
        
        return result
    
    asyncio.run(main())