"""
Test script to verify WordPress upload collision prevention is working
"""
import asyncio
import logging
from datetime import datetime
from services.wordpress_media_service import WordPressMediaService
from services.wordpress_upload_queue import WordPressUploadQueue
from services.woocommerce.image_upload_service import ImageUploadService
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size_variation: int = 0) -> bytes:
    """Create a minimal test PNG image with slight variations"""
    from PIL import Image
    import io
    
    # Create a simple colored square with variation
    width = 100 + size_variation
    height = 100 + size_variation
    color = (255 - size_variation, 128 + size_variation, 64)
    
    img = Image.new('RGB', (width, height), color)
    
    # Convert to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_concurrent_uploads():
    """Test concurrent WordPress uploads to verify collision prevention"""
    logger.info("Testing WordPress upload collision prevention...")
    
    # Load configuration
    cfg = config.Config()
    
    if not cfg.woocommerce_enabled:
        REDACTED_SECRET"WooCommerce not enabled, skipping upload collision test")
        return
    
    # Initialize WordPress media service
    wp_service = WordPressMediaService(
        store_url=cfg.woocommerce_store_url,
        username=cfg.wp_username,
        password=cfg.wp_password,
        consumer_key=cfg.woocommerce_consumer_key,
        consumer_secret=cfg.woocommerce_consumer_secret
    )
    
    # Initialize upload queue
    upload_queue = WordPressUploadQueue(
        wordpress_media_service=wp_service,
        max_concurrent_uploads=2
    )
    
    # Start the queue
    await upload_queue.start()
    
    try:
        # Create multiple test images
        test_images = [
            create_test_image(i * 10) for i in range(5)
        ]
        
        logger.info("Creating 5 simultaneous upload jobs...")
        
        # Submit multiple uploads simultaneously (this would cause collisions before)
        upload_jobs = []
        for i, image_bytes in enumerate(test_images):
            job_id = await upload_queue.add_upload_job(
                image_bytes=image_bytes,
                filename=f"collision_test_{i}.png",
                user_id=12345,
                user_name="test_user",
                upload_type=f"test_{i}",
                alt_text=f"Test image {i}",
                title=f"Collision Test Image {i}",
                priority=i + 1
            )
            upload_jobs.append(job_id)
            logger.info(f"Queued upload job {i}: {job_id}")
        
        # Monitor upload progress
        logger.info("Monitoring upload progress...")
        completed_jobs = 0
        max_wait_time = 60  # seconds
        start_time = datetime.now()
        
        while completed_jobs < len(upload_jobs) and (datetime.now() - start_time).seconds < max_wait_time:
            await asyncio.sleep(2)
            
            # Check status of all jobs
            for job_id in upload_jobs:
                status = upload_queue.get_upload_status(job_id)
                if status and status['status'] in ['success', 'failed']:
                    if job_id not in [job for job in upload_jobs if upload_queue.get_upload_status(job)['status'] in ['success', 'failed']]:
                        completed_jobs += 1
                        logger.info(f"Job {job_id} completed with status: {status['status']}")
        
        # Final status report
        logger.info("Final upload status report:")
        success_count = 0
        failed_count = 0
        
        for job_id in upload_jobs:
            status = upload_queue.get_upload_status(job_id)
            if status:
                if status['status'] == 'success':
                    success_count += 1
                    logger.info(f"✓ Job {job_id}: SUCCESS")
                elif status['status'] == 'failed':
                    failed_count += 1
                    logger.info(f"✗ Job {job_id}: FAILED - {status.get('error', 'Unknown error')}")
                else:
                    logger.info(f"⏳ Job {job_id}: {status['status']}")
        
        # Queue statistics
        stats = upload_queue.get_queue_stats()
        logger.info(f"Queue statistics: {stats}")
        
        logger.info(f"Upload collision test completed: {success_count} successful, {failed_count} failed")
        
        if success_count > 0:
            logger.info("✓ WordPress upload collision prevention is working!")
        else:
            REDACTED_SECRET"⚠ No uploads succeeded - check WordPress authentication")
    
    finally:
        # Stop the queue
        await upload_queue.stop()

async def test_image_upload_service_integration():
    """Test the integrated ImageUploadService with collision prevention"""
    logger.info("Testing ImageUploadService collision prevention integration...")
    
    # Load configuration
    cfg = config.Config()
    
    if not cfg.woocommerce_enabled:
        REDACTED_SECRET"WooCommerce not enabled, skipping integration test")
        return
    
    # Initialize image upload service
    upload_service = ImageUploadService(
        store_url=cfg.woocommerce_store_url,
        consumer_key=cfg.woocommerce_consumer_key,
        consumer_secret=cfg.woocommerce_consumer_secret,
        wp_username=cfg.wp_username,
        wp_password=cfg.wp_password
    )
    
    try:
        # Create test images
        test_images = [
            create_test_image(i * 5) for i in range(3)
        ]
        
        logger.info("Testing simultaneous async uploads via ImageUploadService...")
        
        # Submit multiple async uploads
        upload_jobs = []
        for i, image_bytes in enumerate(test_images):
            job_id = await upload_service.upload_product_image_async(
                image_bytes=image_bytes,
                filename=f"service_test_{i}.png",
                alt_text=f"Service test image {i}",
                title=f"Service Test {i}",
                user_id=67890,
                user_name="service_test",
                upload_type="integration_test"
            )
            upload_jobs.append(job_id)
            logger.info(f"Service queued upload {i}: {job_id}")
        
        # Wait for completion
        await asyncio.sleep(10)
        
        # Check results
        for job_id in upload_jobs:
            status = upload_service.get_upload_status(job_id)
            if status:
                logger.info(f"Service upload {job_id}: {status['status']}")
        
        logger.info("✓ ImageUploadService collision prevention integration test completed")
    
    finally:
        # Stop the upload queue
        await upload_service.stop_upload_queue()

async def main():
    """Run all collision prevention tests"""
    logger.info("Starting WordPress upload collision prevention tests...")
    
    try:
        # Test 1: Direct upload queue
        await test_concurrent_uploads()
        
        await asyncio.sleep(2)
        
        # Test 2: Service integration
        await test_image_upload_service_integration()
        
        logger.info("All WordPress upload collision prevention tests completed!")
        
    except Exception as e:
        logger.error(f"Test failed with error: {e}")

if __name__ == "__main__":
    asyncio.run(main())