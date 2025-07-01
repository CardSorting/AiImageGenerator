#!/usr/bin/env python3
"""
Test the exact sync upload flow that's failing in gallery upload
"""
import os
import asyncio
from services.woocommerce.image_upload_service import ImageUploadService

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    import io
    from PIL import Image
    
    # Create a 100x100 red image
    img = Image.new('RGB', (100, 100), color='red')
    
    # Convert to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

def test_sync_upload_flow():
    """Test the exact sync upload flow that fails in gallery upload"""
    print("🔧 Testing Sync Upload Flow (Gallery Upload)")
    print("=" * 60)
    
    # Get credentials exactly as bot does
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    wp_username = os.getenv('WP_USERNAME', '').strip()
    wp_password = os.getenv('WP_APP_PASSWORD', '').strip()
    
    print(f"Store URL: {store_url}")
    print(f"WP Username: {'✅ Available' if wp_username else '❌ Missing'}")
    print(f"WP Password: {'✅ Available' if wp_password else '❌ Missing'}")
    
    # Initialize ImageUploadService exactly as orchestrator does
    print("\n📋 Initializing ImageUploadService...")
    upload_service = ImageUploadService(
        store_url=store_url,
        consumer_key=consumer_key,
        consumer_secret=consumer_secret,
        wp_username=wp_username,
        wp_password=wp_password
    )
    
    # Test auth methods available
    auth_methods = upload_service._get_auth_methods()
    print(f"\n🔐 Auth methods available: {len(auth_methods)}")
    for i, (name, creds) in enumerate(auth_methods, 1):
        print(f"   {i}. {name}: {creds[0][:15]}... / {'*' * 10}")
    
    # Test the EXACT method that fails - upload_product_image (sync)
    print(f"\n📤 Testing upload_product_image (sync method)...")
    test_image = create_test_image()
    
    # This is the exact call from add_gallery_image_to_product
    filename = f"gallery_3923_{len(test_image)}.png"
    result = upload_service.upload_product_image(
        image_bytes=test_image,
        filename=filename,
        alt_text="Test gallery image",
        title="Gallery Test Upload"
    )
    
    print(f"Upload result: {result}")
    if result:
        print(f"Success: {result.success}")
        if hasattr(result, 'image_data') and result.image_data:
            print(f"Image data: {result.image_data}")
        if hasattr(result, 'error') and result.error:
            print(f"Error: {result.error}")
        if hasattr(result, 'fallback_base64') and result.fallback_base64:
            print(f"Fallback used: {len(result.fallback_base64)} characters")
    else:
        print("❌ Upload returned None")
    
    # Test the internal _upload_to_wordpress_media method directly
    print(f"\n🔍 Testing _upload_to_wordpress_media directly...")
    direct_result = upload_service._upload_to_wordpress_media(
        image_bytes=test_image,
        filename="direct_test.png",
        alt_text="Direct test",
        title="Direct Test Upload"
    )
    
    if direct_result:
        print(f"✅ Direct upload successful: Media ID {direct_result.get('id', 'Unknown')}")
        print(f"   URL: {direct_result.get('url', 'Unknown')}")
    else:
        print("❌ Direct upload failed")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_sync_upload_flow()