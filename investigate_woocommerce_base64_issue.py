#!/usr/bin/env python3
"""
Investigation script to understand WooCommerce base64 URL support
Tests different approaches to adding images to WooCommerce products
"""

import asyncio
import logging
import os
import requests
import base64
from PIL import Image
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image(size=(100, 100)) -> bytes:
    """Create a small test image"""
    img = Image.new('RGB', size, color='green')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def investigate_woocommerce_image_formats():
    """Investigate different ways to add images to WooCommerce products"""
    print("\n🔍 Investigating WooCommerce Image Format Support")
    print("=" * 60)
    
    try:
        # Get credentials
        store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
        consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
        consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
        
        if not all([store_url, consumer_key, consumer_secret]):
            print("⚠️ WooCommerce credentials not available")
            return False
        
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        # Get the latest product to work with
        products_response = requests.get(
            f"{store_url}/wp-json/wc/v3/products",
            auth=(consumer_key, consumer_secret),
            params={'per_page': 1, 'orderby': 'date', 'order': 'desc'},
            timeout=30
        )
        
        if products_response.status_code != 200:
            print(f"❌ Failed to get products: {products_response.status_code}")
            return False
        
        products = products_response.json()
        if not products:
            print("❌ No products found")
            return False
        
        product = products[0]
        product_id = product['id']
        print(f"📦 Using product: ID {product_id} - {product['name'][:40]}...")
        
        # Test 1: Current images structure
        print(f"\n1️⃣ Current product images structure:")
        current_images = product.get('images', [])
        print(f"   Current images count: {len(current_images)}")
        for i, img in enumerate(current_images):
            print(f"   Image {i+1}: ID={img.get('id')}, src={img.get('src', 'No src')[:50]}...")
        
        # Test 2: Try adding base64 image directly to images array
        print(f"\n2️⃣ Testing base64 image in images array:")
        test_image = create_test_image()
        base64_image = base64.b64encode(test_image).decode('utf-8')
        base64_url = f"data:image/png;base64,{base64_image}"
        
        # Create new images array with base64
        new_images = current_images + [{
            'src': base64_url,
            'name': 'Test Base64 Image',
            'alt': 'Base64 test image'
        }]
        
        update_response = requests.put(
            f"{store_url}/wp-json/wc/v3/products/{product_id}",
            json={'images': new_images},
            auth=(consumer_key, consumer_secret),
            timeout=30
        )
        
        print(f"   Base64 update response: {update_response.status_code}")
        if update_response.status_code == 200:
            print("   ✅ Base64 image accepted by WooCommerce API")
        else:
            print(f"   ❌ Base64 rejected: {update_response.text[:200]}...")
        
        # Test 3: Check what WooCommerce actually stored
        print(f"\n3️⃣ Checking stored images after base64 attempt:")
        check_response = requests.get(
            f"{store_url}/wp-json/wc/v3/products/{product_id}",
            auth=(consumer_key, consumer_secret),
            timeout=30
        )
        
        if check_response.status_code == 200:
            updated_product = check_response.json()
            updated_images = updated_product.get('images', [])
            print(f"   Images after update: {len(updated_images)}")
            for i, img in enumerate(updated_images):
                src = img.get('src', '')
                if src.startswith('data:'):
                    print(f"   Image {i+1}: Base64 data URL (length: {len(src)})")
                else:
                    print(f"   Image {i+1}: Regular URL - {src[:50]}...")
        
        # Test 4: Try WooCommerce media upload directly via REST API
        print(f"\n4️⃣ Testing WooCommerce media upload:")
        
        # Try uploading via WooCommerce media endpoint
        media_url = f"{store_url}/wp-json/wc/v3/products/{product_id}/images"
        files = {'file': ('test.png', test_image, 'image/png')}
        
        media_response = requests.post(
            media_url,
            files=files,
            auth=(consumer_key, consumer_secret),
            timeout=30
        )
        
        print(f"   WooCommerce media upload response: {media_response.status_code}")
        if media_response.status_code in [200, 201]:
            print("   ✅ WooCommerce media upload successful")
            media_data = media_response.json()
            print(f"   Media ID: {media_data.get('id')}")
            print(f"   Media URL: {media_data.get('src', '')[:50]}...")
        else:
            print(f"   ❌ WooCommerce media upload failed: {media_response.text[:200]}...")
        
        # Test 5: Restore original images
        print(f"\n5️⃣ Restoring original images:")
        restore_response = requests.put(
            f"{store_url}/wp-json/wc/v3/products/{product_id}",
            json={'images': current_images},
            auth=(consumer_key, consumer_secret),
            timeout=30
        )
        print(f"   Restore response: {restore_response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Investigation failed: {e}")
        logger.exception("Investigation error:")
        return False

async def main():
    """Run the investigation"""
    print("🚀 Starting WooCommerce Base64 Investigation")
    
    success = await investigate_woocommerce_image_formats()
    
    print(f"\n{'🎉 Investigation complete!' if success else '💥 Investigation failed'}")
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)