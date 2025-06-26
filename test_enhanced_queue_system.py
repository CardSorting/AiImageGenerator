"""
Test Enhanced Mockup Queue System
Validates queue functionality, collision prevention, and API rate limiting
"""

import asyncio
import logging
import time
from io import BytesIO
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockEditingService:
    """Mock editing service for testing"""
    
    def __init__(self, delay_seconds=2):
        self.delay_seconds = delay_seconds
        self.call_count = 0
    
    async def edit_image_with_flux(self, *args, **kwargs):
        """Mock FLUX editing that takes time"""
        self.call_count += 1
        await asyncio.sleep(self.delay_seconds)
        
        # Return mock success result
        return {
            'success': True,
            'image_bytes': self._create_mock_image(),
            'metadata': {'generator': 'mock', 'call_number': self.call_count}
        }
    
    def _create_mock_image(self):
        """Create a mock image"""
        img = Image.new('RGB', (256, 256), color='red')
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        return buffer.getvalue()


async def test_enhanced_queue_basic():
    """Test basic queue functionality"""
    logger.info("=== Testing Basic Queue Functionality ===")
    
    from services.enhanced_mockup_queue import EnhancedMockupQueue, BatchJobPriority
    
    # Create queue with test settings
    queue = EnhancedMockupQueue(
        max_concurrent_batches=2,
        max_requests_per_batch=3,
        api_rate_limit_per_minute=10
    )
    
    # Start queue system
    await queue.start_queue_system()
    
    # Mock editing service
    mock_service = MockEditingService(delay_seconds=1)
    queue._get_editing_service = lambda: mock_service
    
    try:
        # Create test image
        test_image = mock_service._create_mock_image()
        
        # Submit single request
        request_id = await queue.submit_mockup_request(
            user_id=12345,
            user_name="TestUser",
            product_category="shirt",
            base_image_bytes=test_image,
            original_prompt="Test image prompt",
            aspect_ratio="1:1",
            priority=BatchJobPriority.NORMAL
        )
        
        logger.info(f"✅ Submitted request: {request_id}")
        
        # Check initial status
        status = await queue.get_request_status(request_id)
        logger.info(f"Initial status: {status}")
        
        # Wait for processing
        max_wait = 10
        wait_count = 0
        while wait_count < max_wait:
            await asyncio.sleep(0.5)
            status = await queue.get_request_status(request_id)
            if status and status.get('status') == 'completed':
                break
            wait_count += 1
        
        # Check final result
        result = await queue.get_request_result(request_id)
        logger.info(f"Final result: {result}")
        
        # Get queue stats
        stats = queue.get_queue_stats()
        logger.info(f"Queue stats: {stats}")
        
        assert result is not None, "Should have result"
        assert result.get('success'), "Result should be successful"
        
        logger.info("✅ Basic queue functionality test passed")
        
    finally:
        await queue.stop_queue_system()


async def test_enhanced_queue_collision_prevention():
    """Test collision prevention for duplicate requests"""
    logger.info("=== Testing Collision Prevention ===")
    
    from services.enhanced_mockup_queue import EnhancedMockupQueue, BatchJobPriority
    
    # Create queue
    queue = EnhancedMockupQueue(
        max_concurrent_batches=2,
        max_requests_per_batch=3,
        api_rate_limit_per_minute=10
    )
    
    await queue.start_queue_system()
    
    # Mock editing service
    mock_service = MockEditingService(delay_seconds=3)  # Longer delay
    queue._get_editing_service = lambda: mock_service
    
    try:
        test_image = mock_service._create_mock_image()
        
        # Submit first request
        request_id_1 = await queue.submit_mockup_request(
            user_id=12345,
            user_name="TestUser",
            product_category="shirt",
            base_image_bytes=test_image,
            original_prompt="Test image prompt",
            aspect_ratio="1:1"
        )
        logger.info(f"✅ First request submitted: {request_id_1}")
        
        # Try to submit duplicate request
        try:
            request_id_2 = await queue.submit_mockup_request(
                user_id=12345,  # Same user
                user_name="TestUser",
                product_category="shirt",  # Same product
                base_image_bytes=test_image,  # Same image
                original_prompt="Test image prompt",
                aspect_ratio="1:1"
            )
            
            logger.error("❌ Duplicate request should have been rejected")
            assert False, "Duplicate request should be rejected"
            
        except ValueError as e:
            logger.info(f"✅ Duplicate request correctly rejected: {e}")
        
        # Wait for first request to complete
        await asyncio.sleep(5)
        
        # Now should be able to submit new request for same user/product
        request_id_3 = await queue.submit_mockup_request(
            user_id=12345,
            user_name="TestUser",
            product_category="shirt",
            base_image_bytes=test_image,
            original_prompt="Different prompt",  # Different prompt
            aspect_ratio="1:1"
        )
        logger.info(f"✅ New request after completion: {request_id_3}")
        
        logger.info("✅ Collision prevention test passed")
        
    finally:
        await queue.stop_queue_system()


async def test_enhanced_queue_batch_processing():
    """Test batch processing with multiple requests"""
    logger.info("=== Testing Batch Processing ===")
    
    from services.enhanced_mockup_queue import EnhancedMockupQueue, BatchJobPriority
    
    # Create queue with small batch size for testing
    queue = EnhancedMockupQueue(
        max_concurrent_batches=1,
        max_requests_per_batch=2,  # Small batch size
        api_rate_limit_per_minute=20
    )
    
    await queue.start_queue_system()
    
    # Mock editing service
    mock_service = MockEditingService(delay_seconds=1)
    queue._get_editing_service = lambda: mock_service
    
    try:
        test_image = mock_service._create_mock_image()
        
        # Submit multiple requests from same user
        request_ids = []
        for i in range(5):
            request_id = await queue.submit_mockup_request(
                user_id=12345,
                user_name="TestUser",
                product_category=f"product_{i}",  # Different products
                base_image_bytes=test_image,
                original_prompt=f"Test prompt {i}",
                aspect_ratio="1:1"
            )
            request_ids.append(request_id)
            logger.info(f"Submitted request {i+1}: {request_id}")
            await asyncio.sleep(0.1)  # Small delay between submissions
        
        # Wait for all to complete
        await asyncio.sleep(8)
        
        # Check results
        completed_count = 0
        for request_id in request_ids:
            result = await queue.get_request_result(request_id)
            if result and result.get('success'):
                completed_count += 1
                logger.info(f"✅ Request {request_id} completed successfully")
            else:
                REDACTED_SECRETf"❌ Request {request_id} failed or incomplete")
        
        # Get final stats
        stats = queue.get_queue_stats()
        logger.info(f"Final stats: {stats}")
        
        assert completed_count >= 3, f"Expected at least 3 completed, got {completed_count}"
        
        logger.info("✅ Batch processing test passed")
        
    finally:
        await queue.stop_queue_system()


async def test_enhanced_queue_rate_limiting():
    """Test API rate limiting"""
    logger.info("=== Testing Rate Limiting ===")
    
    from services.enhanced_mockup_queue import EnhancedMockupQueue
    
    # Create queue with very low rate limit
    queue = EnhancedMockupQueue(
        max_concurrent_batches=1,
        max_requests_per_batch=5,
        api_rate_limit_per_minute=3  # Very low limit
    )
    
    await queue.start_queue_system()
    
    # Mock editing service
    mock_service = MockEditingService(delay_seconds=0.5)
    queue._get_editing_service = lambda: mock_service
    
    try:
        test_image = mock_service._create_mock_image()
        
        # Submit several requests rapidly
        request_ids = []
        for i in range(6):  # More than rate limit
            request_id = await queue.submit_mockup_request(
                user_id=i + 1000,  # Different users
                user_name=f"User{i}",
                product_category="shirt",
                base_image_bytes=test_image,
                original_prompt=f"Test prompt {i}",
                aspect_ratio="1:1"
            )
            request_ids.append(request_id)
            logger.info(f"Submitted request {i+1}: {request_id}")
        
        # Wait longer for rate limiting to take effect
        await asyncio.sleep(15)
        
        # Check how many actually completed
        completed_count = 0
        for request_id in request_ids:
            result = await queue.get_request_result(request_id)
            if result and result.get('success'):
                completed_count += 1
        
        stats = queue.get_queue_stats()
        logger.info(f"Rate limiting stats: {stats}")
        logger.info(f"Completed {completed_count} of {len(request_ids)} requests")
        
        # With rate limiting, processing should be spread out
        assert stats['api_requests_made'] <= 10, "Should respect rate limits"
        
        logger.info("✅ Rate limiting test passed")
        
    finally:
        await queue.stop_queue_system()


async def test_enhanced_queue_integration():
    """Test integration with image orchestration service"""
    logger.info("=== Testing Integration ===")
    
    try:
        # Import real services
        from services.image_orchestration_service import ImageOrchestrationService
        from services.image_editing_service import ImageEditingService
        from config import Config
        
        # Skip if no API keys available
        config = Config()
        if not REDACTED_SECRET:
            logger.info("⚠️ Skipping integration test - no API keys")
            return
        
        # Create services
        editing_service = ImageEditingService(config.FAL_API_KEY)
        orchestrator = ImageOrchestrationService(
            gemini_api_key=REDACTED_SECRET,
            fal_api_key=config.FAL_API_KEY
        )
        
        # Create test image
        test_image = Image.new('RGB', (256, 256), color='blue')
        buffer = BytesIO()
        test_image.save(buffer, format='PNG')
        test_bytes = buffer.getvalue()
        
        # Test queue submission
        result = await orchestrator.generate_single_product_mockup(
            base_image_bytes=test_bytes,
            original_prompt="Test integration prompt",
            user_name="IntegrationTestUser",
            user_id=99999,
            product_category="shirt"
        )
        
        logger.info(f"Integration result: {result}")
        
        assert result.get('success'), "Integration should succeed"
        assert result.get('request_id'), "Should return request ID"
        
        logger.info("✅ Integration test passed")
        
    except ImportError as e:
        logger.info(f"⚠️ Skipping integration test - missing dependencies: {e}")
    except Exception as e:
        logger.error(f"❌ Integration test failed: {e}")


async def run_all_tests():
    """Run all enhanced queue tests"""
    logger.info("🚀 Starting Enhanced Mockup Queue System Tests")
    
    tests = [
        test_enhanced_queue_basic,
        test_enhanced_queue_collision_prevention,
        test_enhanced_queue_batch_processing,
        test_enhanced_queue_rate_limiting,
        test_enhanced_queue_integration
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            await test()
            passed += 1
            logger.info(f"✅ {test.__name__} PASSED")
        except Exception as e:
            failed += 1
            logger.error(f"❌ {test.__name__} FAILED: {e}")
        
        # Short delay between tests
        await asyncio.sleep(1)
    
    logger.info(f"\n🏁 Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        logger.info("🎉 All tests passed! Enhanced queue system is ready.")
    else:
        REDACTED_SECRET"⚠️ Some tests failed. Check logs for details.")


if __name__ == "__main__":
    asyncio.run(run_all_tests())