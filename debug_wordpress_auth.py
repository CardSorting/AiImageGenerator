#!/usr/bin/env python3
"""
Debug WordPress authentication issues
"""
import os
import requests
import logging
from typing import Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_wordpress_auth():
    """Test WordPress authentication with current credentials"""
    print("🔍 Debugging WordPress Authentication")
    print("=" * 50)
    
    # Get environment variables
    store_url = os.getenv('WOOCOMMERCE_STORE_URL', '').strip()
    wp_username = os.getenv('WP_USERNAME', '').strip()
    wp_app_password = os.getenv('WP_APP_PASSWORD', '').strip()
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY', '').strip()
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET', '').strip()
    
    print(f"Store URL: {store_url}")
    print(f"WP Username: {'✅ Available' if wp_username else '❌ Missing'}")
    print(f"WP App Password: {'✅ Available' if wp_app_password else '❌ Missing'}")
    print(f"WooCommerce Key: {'✅ Available' if consumer_key else '❌ Missing'}")
    print(f"WooCommerce Secret: {'✅ Available' if consumer_secret else '❌ Missing'}")
    
    if not store_url:
        print("❌ No store URL configured")
        return False
    
    # Ensure URL has proper scheme
    if not store_url.startswith(('http://', 'https://')):
        store_url = f"https://{store_url}"
    
    print(f"\n🔗 Testing WordPress REST API at: {store_url}")
    
    # Test 1: WordPress Application Password Authentication
    if wp_username and wp_app_password:
        print(f"\n1️⃣ Testing WordPress Application Password Authentication")
        try:
            test_url = f"{store_url}/wp-json/wp/v2/media"
            response = requests.get(
                test_url, 
                auth=(wp_username, wp_app_password),
                timeout=10
            )
            print(f"   Status Code: {response.status_code}")
            if response.status_code == 200:
                print("   ✅ WordPress Application Password auth SUCCESSFUL")
            elif response.status_code == 401:
                print("   ❌ WordPress Application Password auth FAILED - 401 Unauthorized")
                print(f"   Response: {response.text[:200]}...")
            elif response.status_code == 404:
                print("   ❌ WordPress REST API not found - check if WordPress is accessible")
            else:
                print(f"   ❌ Unexpected response: {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
    else:
        print(f"\n1️⃣ WordPress Application Password: ❌ Missing credentials")
    
    # Test 2: WooCommerce Consumer Key Authentication  
    if consumer_key and consumer_secret:
        print(f"\n2️⃣ Testing WooCommerce Consumer Key Authentication")
        try:
            test_url = f"{store_url}/wp-json/wp/v2/media"
            response = requests.get(
                test_url,
                auth=(consumer_key, consumer_secret),
                timeout=10
            )
            print(f"   Status Code: {response.status_code}")
            if response.status_code == 200:
                print("   ✅ WooCommerce Consumer Key auth SUCCESSFUL")
            elif response.status_code == 401:
                print("   ❌ WooCommerce Consumer Key auth FAILED - 401 Unauthorized")
                print(f"   Response: {response.text[:200]}...")
            else:
                print(f"   ❌ Unexpected response: {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
    else:
        print(f"\n2️⃣ WooCommerce Consumer Key: ❌ Missing credentials")
    
    # Test 3: WordPress REST API accessibility
    print(f"\n3️⃣ Testing WordPress REST API Accessibility")
    try:
        test_url = f"{store_url}/wp-json/wp/v2"
        response = requests.get(test_url, timeout=10)
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ WordPress REST API is accessible")
        else:
            print(f"   ❌ WordPress REST API issue: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
    except Exception as e:
        print(f"   ❌ REST API test failed: {e}")
    
    # Test 4: Domain connectivity
    print(f"\n4️⃣ Testing Domain Connectivity")
    try:
        response = requests.get(store_url, timeout=10)
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Domain is accessible")
        else:
            print(f"   ⚠️  Domain responded with: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Domain connectivity failed: {e}")
    
    print("\n" + "=" * 50)
    return True

if __name__ == "__main__":
    test_wordpress_auth()