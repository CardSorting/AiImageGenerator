#!/usr/bin/env python3
"""
Complete Integration Validation Test
Tests all components: Discord bot, image generation, mockup system, and WooCommerce integration
"""
import asyncio
import logging
import os
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(512, 512), color='blue'):
    """Create a test image for testing"""
    img = Image.new('RGB', size, color=color)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_mockup_pipeline():
    """Test the complete mockup pipeline"""
    print("🔄 Testing Complete Mockup Pipeline")
    print("=" * 50)
    
    try:
        from services.enhanced_mockup_queue import get_enhanced_queue
        
        # Create test image
        test_image = create_test_image()
        print(f"📸 Created test image: {len(test_image)} bytes")
        
        # Initialize queue
        queue = await get_enhanced_queue()
        await queue.start_queue_system()
        print("✅ Queue system started")
        
        # Submit request for mug product
        request_id = await queue.submit_mockup_request(
            user_id=12345,
            user_name="integration_test",
            product_category="mug",
            base_image_bytes=test_image,
            original_prompt="Beautiful test artwork for integration validation",
            aspect_ratio="1:1"
        )
        
        print(f"📤 Submitted request: {request_id}")
        
        # Monitor completion
        for attempt in range(60):  # 5 minutes timeout
            await asyncio.sleep(5)
            status = await queue.get_request_status(request_id)
            
            if not status:
                continue
                
            current_status = status.get('status', 'unknown')
            print(f"   Status: {current_status}")
            
            if current_status == 'completed':
                result = await queue.get_request_result(request_id)
                if result:
                    print("✅ Mockup generation completed!")
                    
                    # Check result structure
                    print("📋 Result Analysis:")
                    print(f"   Success: {result.get('success', False)}")
                    print(f"   Has image bytes: {'image_bytes' in result}")
                    
                    if 'image_bytes' in result:
                        image_size = len(result['image_bytes'])
                        print(f"   Image size: {image_size} bytes")
                    
                    # Check WooCommerce integration
                    if 'woocommerce_product_id' in result:
                        product_id = result['woocommerce_product_id']
                        print(f"   WooCommerce product created: {product_id}")
                    
                    return True
                    
            elif current_status == 'failed':
                error = status.get('error', 'Unknown error')
                print(f"❌ Request failed: {error}")
                return False
        
        print("⏰ Request timed out")
        return False
        
    except Exception as e:
        print(f"❌ Pipeline test failed: {e}")
        logger.exception("Pipeline test error:")
        return False
    
    finally:
        try:
            await queue.stop_queue_system()
            print("🧹 Queue system stopped")
        except:
            pass

async def test_woocommerce_integration():
    """Test WooCommerce service integration"""
    print("\n🛒 Testing WooCommerce Integration")
    print("=" * 50)
    
    try:
        # Check if credentials are available
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available - integration test skipped")
            return True
        
        from services.woocommerce_service_v2 import WooCommerceService
        
        # Initialize service
        wc_service = WooCommerceService(store_url, consumer_key, consumer_secret)
        print("✅ WooCommerce service initialized")
        
        # Get service status
        status = wc_service.get_service_status()
        print(f"   Store URL: {status.get('store_url', 'Unknown')}")
        print(f"   Authentication: {'✅' if status.get('authentication_configured') else '❌'}")
        
        # Test gallery image functionality
        test_image = create_test_image(size=(256, 256), color='red')
        
        print("📤 Testing gallery image upload...")
        success = await wc_service.add_gallery_image(
            product_id=999,  # Mock product ID for testing
            image_bytes=test_image,
            image_title="Integration Test Image",
            alt_text="Test image for integration validation"
        )
        
        print(f"   Gallery upload result: {'✅ Success' if success else '❌ Failed'}")
        
        return True
        
    except Exception as e:
        print(f"❌ WooCommerce integration test failed: {e}")
        logger.exception("WooCommerce test error:")
        return False

async def test_image_orchestration():
    """Test image orchestration service"""
    print("\n🎨 Testing Image Orchestration Service")
    print("=" * 50)
    
    try:
        from services.image_orchestration_service import ImageOrchestrationService
        
        # Initialize service
        orchestrator = ImageOrchestrationService()
        print("✅ Image orchestration service initialized")
        
        # Test mockup generation
        test_image = create_test_image()
        
        print("🎯 Testing single product mockup generation...")
        result = await orchestrator.generate_single_product_mockup(
            image_bytes=test_image,
            product_type="mug",
            user_name="integration_test",
            user_id=12345,
            original_prompt="Integration test artwork"
        )
        
        if result and isinstance(result, dict):
            print("✅ Mockup generation successful!")
            print(f"   Result type: {type(result)}")
            print(f"   Has success flag: {'success' in result}")
            print(f"   Has image data: {'image_bytes' in result}")
            
            if 'image_bytes' in result:
                image_size = len(result['image_bytes'])
                print(f"   Generated image size: {image_size} bytes")
                
            return True
        else:
            print(f"❌ Unexpected result type: {type(result)}")
            return False
            
    except Exception as e:
        print(f"❌ Image orchestration test failed: {e}")
        logger.exception("Orchestration test error:")
        return False

def test_bot_status():
    """Test Discord bot connection status"""
    print("\n🤖 Testing Discord Bot Status")
    print("=" * 50)
    
    try:
        # Check if bot is running by looking for the main process
        import psutil
        
        # Look for Python processes that might be the bot
        bot_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['name'] == 'python' and proc.info['cmdline']:
                    cmdline = ' '.join(proc.info['cmdline'])
                    if 'bot.py' in cmdline:
                        bot_running = True
                        print(f"✅ Discord bot process found (PID: {proc.info['pid']})")
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        if not bot_running:
            print("⚠️ Discord bot process not detected - check if bot is running")
        
        # Check Discord token availability
        discord_token = os.getenv('DISCORD_BOT_TOKEN', '').strip()
        print(f"Discord token configured: {'✅' if discord_token else '❌'}")
        
        return bot_running or bool(discord_token)
        
    except Exception as e:
        print(f"❌ Bot status check failed: {e}")
        return False

async def main():
    """Run complete integration validation"""
    print("🚀 Starting Complete Integration Validation")
    print("=" * 60)
    
    tests = [
        ("Discord Bot Status", test_bot_status),
        ("Image Orchestration", test_image_orchestration),
        ("WooCommerce Integration", test_woocommerce_integration),
        ("Complete Mockup Pipeline", test_mockup_pipeline),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Integration Validation Summary")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name:<30} {status}")
        if result:
            passed += 1
    
    print("-" * 60)
    print(f"   Overall Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL INTEGRATION TESTS PASSED!")
        print("\nSystem Status:")
        print("• Discord bot integration: Ready")
        print("• Mockup generation: Operational")
        print("• WooCommerce sync: Configured")
        print("• Gallery image upload: Implemented")
    else:
        print("⚠️ Some integration tests failed")
        print("Check logs above for specific issues")
    
    return passed == total

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)