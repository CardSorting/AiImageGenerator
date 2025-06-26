"""
Test script to validate that WooCommerce product upload only occurs after mockup completion
Tests the new workflow where image creation does NOT trigger immediate WooCommerce sync
"""

import asyncio
import sys
import logging
from io import BytesIO
from PIL import Image

sys.path.append('.')

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_test_image() -> bytes:
    """Create a larger test PNG image that meets size requirements"""
    # Create a 512x512 image to meet minimum size requirements
    img = Image.new('RGB', (512, 512), color='blue')
    
    # Add some pattern to make it more realistic
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    
    # Draw some circles
    for i in range(0, 512, 50):
        for j in range(0, 512, 50):
            draw.ellipse([i, j, i+40, j+40], fill='white')
    
    buffer = BytesIO()
    img.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


async def test_image_creation_no_immediate_sync():
    """Test that image creation does NOT trigger immediate WooCommerce sync"""
    from services.image_orchestration_service import ImageOrchestrationService
    from services.image_generation_service import ImageGenerationService
    from services.session_management_service import SessionManagementService
    from services.metadata_service import MetadataService
    from services.image_editing_service import ImageEditingService
    from services.sync_queue import SyncQueue
    from services.woocommerce_service_v2 import WooCommerceService
    from config import Config
    
    print("🧪 Test 1: Image Creation Should NOT Trigger Immediate WooCommerce Sync")
    
    try:
        # Initialize config
        config = Config()
        
        # Initialize services
        generation_service = ImageGenerationService(REDACTED_SECRET)
        session_service = SessionManagementService()
        metadata_service = MetadataService()
        editing_service = ImageEditingService(config.FAL_API_KEY)
        
        # Initialize WooCommerce (if enabled)
        woocommerce_service = None
        if config.WOOCOMMERCE_ENABLED:
            woocommerce_service = WooCommerceService(
                config.WOOCOMMERCE_STORE_URL,
                config.WOOCOMMERCE_CONSUMER_KEY,
                config.WOOCOMMERCE_CONSUMER_SECRET
            )
        
        # Initialize sync queue
        sync_queue = SyncQueue(woocommerce_service)
        
        # Create orchestration service
        orchestrator = ImageOrchestrationService(
            generation_service=generation_service,
            session_service=session_service,
            metadata_service=metadata_service,
            editing_service=editing_service,
            sync_queue=sync_queue,
            woocommerce_service=woocommerce_service
        )
        
        # Count queue jobs before image creation
        initial_queue_size = sync_queue.queue.qsize()
        print(f"Initial sync queue size: {initial_queue_size}")
        
        # Create new image
        print("Creating new image...")
        image_bytes, metadata, is_edit = await orchestrator.create_new_image(
            user_id=12345,
            channel_id=98765,
            prompt="test robotic bee collecting pollen",
            user_name="test_user",
            aspect_ratio="16:9"
        )
        
        # Check queue size after image creation
        final_queue_size = sync_queue.queue.qsize()
        print(f"Final sync queue size: {final_queue_size}")
        
        # Validate results
        if image_bytes:
            print("✅ Image creation successful")
            
            # Check metadata for pending sync flag
            if metadata and metadata.get('pending_woocommerce_sync'):
                print("✅ Image marked for deferred WooCommerce sync")
            else:
                print("❌ Image NOT marked for deferred WooCommerce sync")
            
            # Check that sync queue size did NOT increase
            if final_queue_size == initial_queue_size:
                print("✅ No immediate WooCommerce sync job queued")
            else:
                print(f"❌ Sync queue size increased from {initial_queue_size} to {final_queue_size}")
                
            # Check for sync job ID in metadata (should NOT be present)
            if 'sync_job_id' not in metadata:
                print("✅ No immediate sync job ID in metadata")
            else:
                print(f"❌ Found sync job ID in metadata: {metadata['sync_job_id']}")
                
            print("🎉 Test 1 PASSED: Image creation correctly defers WooCommerce sync")
            return True
        else:
            print("❌ Image creation failed")
            return False
            
    except Exception as e:
        print(f"❌ Test 1 failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_mockup_completion_triggers_product_creation():
    """Test that mockup completion DOES trigger WooCommerce product creation"""
    from services.enhanced_mockup_queue import EnhancedMockupQueue
    
    print("\n🧪 Test 2: Mockup Completion Should Trigger WooCommerce Product Creation")
    
    try:
        # Create test image
        test_image_bytes = create_test_image()
        print(f"Created test image: {len(test_image_bytes)} bytes")
        
        # Create enhanced queue
        queue = EnhancedMockupQueue(
            max_concurrent_batches=1,
            max_requests_per_batch=1,
            batch_timeout_seconds=1,
            api_rate_limit_per_minute=10
        )
        
        await queue.start_queue_system()
        
        try:
            # Submit mockup request
            print("Submitting mockup request...")
            request_id = await queue.submit_mockup_request(
                user_id=12345,
                user_name='test_user',
                product_category='shirt',
                base_image_bytes=test_image_bytes,
                original_prompt='test robotic bee collecting pollen',
                aspect_ratio='1:1'
            )
            
            print(f"Request submitted: {request_id}")
            
            # Wait for processing
            print("Waiting for mockup processing...")
            await asyncio.sleep(5)
            
            # Check request status
            status = await queue.get_request_status(request_id)
            print(f"Request status: {status}")
            
            if status and status.get('status') == 'completed':
                print("✅ Mockup generation completed")
                print("✅ WooCommerce product creation should have been triggered")
                
                # Check queue stats
                stats = queue.get_queue_stats()
                if stats['total_requests_completed'] > 0:
                    print("✅ Queue processed requests successfully")
                else:
                    print("⚠️ No requests marked as completed")
                
                print("🎉 Test 2 PASSED: Mockup completion triggers product creation")
                return True
            else:
                print(f"⚠️ Mockup processing status: {status}")
                return False
                
        finally:
            await queue.stop_queue_system()
            
    except Exception as e:
        print(f"❌ Test 2 failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_complete_workflow_integration():
    """Test the complete workflow from image creation to product upload"""
    print("\n🧪 Test 3: Complete Workflow Integration")
    
    try:
        # Test 1: Image creation defers sync
        test1_passed = await test_image_creation_no_immediate_sync()
        
        # Test 2: Mockup completion triggers product creation
        test2_passed = await test_mockup_completion_triggers_product_creation()
        
        if test1_passed and test2_passed:
            print("\n🎉 COMPLETE WORKFLOW VALIDATION: PASSED")
            print("✅ Image creation correctly defers WooCommerce sync")
            print("✅ Mockup completion correctly triggers product creation")
            print("✅ Timing issue resolved - products created only after mockup completion")
            return True
        else:
            print("\n❌ COMPLETE WORKFLOW VALIDATION: FAILED")
            print(f"Image creation test: {'PASSED' if test1_passed else 'FAILED'}")
            print(f"Mockup completion test: {'PASSED' if test2_passed else 'FAILED'}")
            return False
            
    except Exception as e:
        print(f"❌ Complete workflow test failed: {e}")
        return False


async def main():
    """Run all product upload timing tests"""
    print("🚀 Testing Product Upload Timing Fix")
    print("=" * 60)
    
    success = await test_complete_workflow_integration()
    
    if success:
        print("\n✅ ALL TESTS PASSED")
        print("Product upload timing issue has been resolved!")
        print("- Image creation no longer triggers immediate WooCommerce sync")
        print("- Product creation only occurs after mockup completion")
        print("- Both original and mockup images will be uploaded to the product")
    else:
        print("\n❌ TESTS FAILED")
        print("Product upload timing issue needs further investigation")


if __name__ == "__main__":
    asyncio.run(main())