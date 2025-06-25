#!/usr/bin/env python3
"""
Debug script to thoroughly test WooCommerce API connectivity
"""
import os
import requests
from datetime import datetime
import json

def test_woocommerce_endpoints():
    """Test various WooCommerce endpoints to diagnose connectivity issues"""
    
    # Get credentials from environment
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    
    if not all([store_url, consumer_key, consumer_secret]):
        print("❌ Missing WooCommerce credentials")
        return False
    
    # Ensure URL has proper scheme
    if not store_url.startswith(('http://', 'https://')):
        store_url = f"https://{store_url}"
    
    print(f"🔍 Testing WooCommerce API for: {store_url}")
    print(f"🔑 Consumer Key: {consumer_key[:10]}...")
    print()
    
    # Test basic WordPress connectivity
    print("1. Testing basic WordPress connectivity...")
    try:
        response = requests.get(f"{store_url}", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ WordPress site is accessible")
        else:
            print(f"   ❌ WordPress site returned {response.status_code}")
    except Exception as e:
        print(f"   ❌ WordPress site not accessible: {e}")
    
    print()
    
    # Test WordPress REST API
    print("2. Testing WordPress REST API...")
    try:
        response = requests.get(f"{store_url}/wp-json/", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ WordPress REST API is accessible")
            data = response.json()
            print(f"   WordPress version: {data.get('gmt_offset', 'Unknown')}")
        else:
            print(f"   ❌ WordPress REST API returned {response.status_code}")
    except Exception as e:
        print(f"   ❌ WordPress REST API not accessible: {e}")
    
    print()
    
    # Test WooCommerce REST API discovery
    print("3. Testing WooCommerce REST API discovery...")
    try:
        response = requests.get(f"{store_url}/wp-json/wc/v3/", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ WooCommerce REST API base is accessible")
        else:
            print(f"   ❌ WooCommerce REST API base returned {response.status_code}")
            if response.status_code == 404:
                print("   💡 This suggests WooCommerce is not installed or REST API is disabled")
    except Exception as e:
        print(f"   ❌ WooCommerce REST API discovery failed: {e}")
    
    print()
    
    # Test authenticated WooCommerce request
    print("4. Testing authenticated WooCommerce request...")
    try:
        auth = (consumer_key, consumer_secret)
        response = requests.get(f"{store_url}/wp-json/wc/v3/system_status", auth=auth, timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ WooCommerce authentication successful")
            data = response.json()
            print(f"   WooCommerce version: {data.get('environment', {}).get('version', 'Unknown')}")
        elif response.status_code == 401:
            print("   ❌ Authentication failed - check consumer key and secret")
        elif response.status_code == 404:
            print("   ❌ WooCommerce REST API not found")
            print("   💡 WooCommerce may not be installed or REST API is disabled")
        else:
            print(f"   ❌ Unexpected response: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
            
    except Exception as e:
        print(f"   ❌ Authentication test failed: {e}")
    
    print()
    
    # Test products endpoint
    print("5. Testing products endpoint...")
    try:
        auth = (consumer_key, consumer_secret)
        response = requests.get(f"{store_url}/wp-json/wc/v3/products", auth=auth, timeout=10, params={'per_page': 1})
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ Products endpoint accessible")
            data = response.json()
            print(f"   Found {len(data)} products")
        else:
            print(f"   ❌ Products endpoint returned {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Products endpoint test failed: {e}")
    
    print()
    print("🏁 Diagnosis complete!")
    print()
    print("💡 Common solutions if WooCommerce API is not accessible:")
    print("   1. Install WooCommerce plugin on WordPress")
    print("   2. Enable WooCommerce REST API in WooCommerce > Settings > Advanced > REST API")
    print("   3. Generate new API keys in WooCommerce > Settings > Advanced > REST API")
    print("   4. Check if WordPress has custom permalink structure enabled")
    print("   5. Verify server supports pretty permalinks")

if __name__ == "__main__":
    test_woocommerce_endpoints()