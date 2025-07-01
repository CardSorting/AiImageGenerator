#!/usr/bin/env python3
"""
Test bot WordPress integration with a real image generation workflow
"""
import asyncio
import os
from io import BytesIO
from PIL import Image
from services.image_orchestration_service import ImageOrchestrationService
from config import Config

def create_test_image() -> bytes:
    """Create a test image"""
    img = Image.new('RGB', (512, 512), color='blue')
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_bot_workflow():
    """Test the bot's image generation and WooCommerce workflow"""
    print("🤖 Testing Bot WordPress Integration")
    print("=" * 50)
    
    # Initialize config
    config = Config()
    
    print(f"WooCommerce enabled: {config.woocommerce_enabled}")
    print(f"WP Username: {'Available' if config.wp_username else 'Missing'}")
    print(f"WP Password: {'Available' if config.wp_password else 'Missing'}")
    
    if not config.woocommerce_enabled:
        print("❌ WooCommerce not enabled")
        return
    
    # Initialize image service (same as bot does)
    try:
        from services.woocommerce_service_v2 import WooCommerceService
        
        woocommerce_service = WooCommerceService(
            config.woocommerce_store_url,
            config.woocommerce_consumer_key,
            config.woocommerce_consumer_secret,
            config.wp_username,
            config.wp_password
        )
        
        image_service = ImageOrchestrationService(
            gemini_api_key=REDACTED_SECRET,
            fal_api_key=config.fal_api_key,
            woocommerce_service=woocommerce_service
        )
        
        print("✅ Services initialized successfully")
        
    except Exception as e:
        print(f"❌ Failed to initialize services: {e}")
        return
    
    # Test image generation and sync
    try:
        print("\n📸 Testing image generation and WooCommerce sync...")
        
        # Generate a test image
        test_prompt = "A magical forest with glowing mushrooms"
        
        # This will trigger the full workflow including WordPress media upload
        image_bytes, metadata, success = await image_service.generate_image(
            prompt=test_prompt,
            user_id=12345,
            user_name="TestUser",
            aspect_ratio="1:1"
        )
        
        if success and image_bytes:
            print(f"✅ Image generated successfully: {len(image_bytes)} bytes")
            print(f"   Metadata: {type(metadata).__name__}")
            
            # Check if sync was triggered
            sync_stats = image_service.get_sync_stats()
            print(f"   Sync stats: {sync_stats}")
            
        else:
            print("❌ Image generation failed")
            
    except Exception as e:
        print(f"❌ Workflow test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    asyncio.run(test_bot_workflow())