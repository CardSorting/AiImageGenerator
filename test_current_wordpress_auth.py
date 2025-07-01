#!/usr/bin/env python3
"""
Test current WordPress authentication setup used by the bot
"""
import os
import asyncio
from services.wordpress_media_service import WordPressMediaService
from services.woocommerce.image_upload_service import ImageUploadService

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    import io
    from PIL import Image
    
    # Create a 100x100 blue image
    img = Image.new('RGB', (100, 100), color='blue')
    
    # Convert to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_current_setup():
    """Test the exact same setup that bot uses"""
    print("🔧 Testing Current Bot Setup")
    print("=" * 50)
    
    # Get credentials exactly as bot does
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    wp_username = os.getenv('WP_USERNAME', '').strip()
    wp_password = os.getenv('WP_APP_PASSWORD', '').strip()
    
    print(f"Store URL: {store_url}")
    print(f"WP Username: {'✅ Available' if wp_username else '❌ Missing'}")
    print(f"WP Password: {'✅ Available' if wp_password else '❌ Missing'}")
    
    # Initialize ImageUploadService exactly as bot does
    print("\n📋 Initializing ImageUploadService...")
    upload_service = ImageUploadService(
        store_url=store_url,
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
        wp_username=wp_username,
        wp_password=wp_password
    )
    
    # Test the service capabilities
    capabilities = upload_service.get_upload_capabilities()
    print(f"Upload capabilities: {capabilities}")
    
    # Test direct WordPress media service
    print("\n🔍 Testing WordPress Media Service...")
    media_service = upload_service.media_service
    
    print(f"Media service username: {'✅ Set' if media_service.username else '❌ Not set'}")
    print(f"Media service password: {'✅ Set' if media_service.password else '❌ Not set'}")
    print(f"Media service auth: {media_service.auth}")
    
    # Test media upload permissions
    can_upload, message = media_service.test_media_upload_permission()
    print(f"Upload permission test: {'✅' if can_upload else '❌'} {message}")
    
    # Test actual image upload
    if can_upload:
        print("\n📤 Testing actual image upload...")
        test_image = create_test_image()
        
        result = await media_service.upload_image(
            image_bytes=test_image,
            filename="test_upload.png",
            alt_text="Test upload image",
            title="Debug Test Upload"
        )
        
        if result:
            print(f"✅ Upload successful: Media ID {result.get('id', 'Unknown')}")
            print(f"   URL: {result.get('url', 'Unknown')}")
        else:
            print("❌ Upload failed")
    
    # Test auth methods
    print(f"\n🔐 Available auth methods:")
    auth_methods = upload_service._get_auth_methods()
    for i, (name, creds) in enumerate(auth_methods, 1):
        print(f"   {i}. {name}: {creds[0][:10]}... / {'*' * len(creds[1])}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    asyncio.run(test_current_setup())