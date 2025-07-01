"""
Test complete mockup pipeline with image display validation
"""
import asyncio
import logging
from io import BytesIO
from PIL import Image
import time

from services.enhanced_mockup_queue import EnhancedMockupQueue
from services.simple_mockup_service import SimpleMockupService
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    img = Image.new('RGB', (512, 512), color='red')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()

async def test_complete_mockup_pipeline():
    """Test complete mockup pipeline from queue submission to image display"""
    logger.info("=== Testing Complete Mockup Pipeline ===")
    
    # Initialize services
    config = Config()
    
    try:
        # Initialize queue system
        queue = EnhancedMockupQueue()
        
        # Create test image
        test_image_bytes = create_test_image()
        logger.info(f"Created test image: {len(test_image_bytes)} bytes")
        
        # Submit mockup request
        request_id = await queue.submit_mockup_request(
            base_image_bytes=test_image_bytes,
            product_category="mug",
            original_prompt="A beautiful red test image",
            user_id=123456789,
            user_name="testuser",
            aspect_ratio="1:1"
        )
        
        if not request_id:
            logger.error("Failed to submit mockup request")
            return False
        
        logger.info(f"Submitted mockup request: {request_id}")
        
        # Wait for completion with polling
        max_wait = 120  # 2 minutes
        poll_interval = 3  # 3 seconds
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            result = await queue.get_request_result(request_id)
            
            if result:
                logger.info(f"Mockup completed! Success: {result.get('success', False)}")
                
                # Check for image bytes in result
                image_bytes = result.get('image_bytes')
                if image_bytes:
                    logger.info(f"✓ Image bytes found in result: {len(image_bytes)} bytes")
                    
                    # Validate it's a proper image
                    try:
                        img = Image.open(BytesIO(image_bytes))
                        logger.info(f"✓ Valid image: {img.size[0]}x{img.size[1]} {img.format}")
                        return True
                    except Exception as e:
                        logger.error(f"✗ Invalid image data: {e}")
                        return False
                else:
                    logger.error("✗ No image bytes found in result")
                    logger.info(f"Result keys: {list(result.keys())}")
                    return False
                
            else:
                logger.info(f"Polling... elapsed: {int(time.time() - start_time)}s")
                await asyncio.sleep(poll_interval)
        
        logger.error("Timeout waiting for mockup completion")
        return False
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_simple_mockup_service_directly():
    """Test SimpleMockupService directly to verify image bytes return"""
    logger.info("=== Testing SimpleMockupService Directly ===")
    
    try:
        # Initialize service
        from services.image_editing_service import ImageEditingService
        from config import Config
        
        config = Config()
        editing_service = ImageEditingService(config.fal_api_key)
        mockup_service = SimpleMockupService(editing_service)
        
        # Create test image
        test_image_bytes = create_test_image()
        
        # Generate mockup
        result = await mockup_service.generate_mockup(
            image_bytes=test_image_bytes,
            product_category="mug",
            user_prompt="A beautiful red test image",
            user_id=123456789,
            user_name="testuser",
            aspect_ratio="1:1"
        )
        
        logger.info(f"SimpleMockupService result: {result.get('success', False)}")
        logger.info(f"Result keys: {list(result.keys())}")
        
        # Check for image bytes
        image_bytes = result.get('image_bytes')
        if image_bytes:
            logger.info(f"✓ Image bytes found: {len(image_bytes)} bytes")
            
            # Validate it's a proper image
            try:
                img = Image.open(BytesIO(image_bytes))
                logger.info(f"✓ Valid image: {img.size[0]}x{img.size[1]} {img.format}")
                return True
            except Exception as e:
                logger.error(f"✗ Invalid image data: {e}")
                return False
        else:
            logger.error("✗ No image bytes found in result")
            return False
            
    except Exception as e:
        logger.error(f"Direct service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run all tests"""
    logger.info("Starting complete mockup pipeline tests...")
    
    # Test 1: SimpleMockupService directly
    direct_test = await test_simple_mockup_service_directly()
    
    # Test 2: Complete pipeline through queue
    pipeline_test = await test_complete_mockup_pipeline()
    
    logger.info("=== Test Results ===")
    logger.info(f"Direct Service Test: {'✓ PASS' if direct_test else '✗ FAIL'}")
    logger.info(f"Complete Pipeline Test: {'✓ PASS' if pipeline_test else '✗ FAIL'}")
    
    if direct_test and pipeline_test:
        logger.info("🎉 All tests passed! Mockup images should display properly.")
    else:
        logger.error("❌ Some tests failed. Mockup images may not display.")

if __name__ == "__main__":
    asyncio.run(main())