#!/usr/bin/env python3
"""
Test domain connectivity and provide specific fix recommendations
"""
import requests
import socket
from urllib.parse import urlparse

def test_domain_connectivity():
    domain = "printeregg.com"
    
    print(f"Testing connectivity to {domain}...")
    print()
    
    # Test 1: DNS Resolution
    print("1. Testing DNS resolution...")
    try:
        ip = socket.gethostbyname(domain)
        print(f"   ✅ DNS resolves to: {ip}")
    except socket.gaierror as e:
        print(f"   ❌ DNS resolution failed: {e}")
        print("   → Check if domain name is correct")
        return
    
    # Test 2: Basic HTTP connectivity
    print("2. Testing HTTP connectivity...")
    for protocol in ['https', 'http']:
        try:
            url = f"{protocol}://{domain}"
            response = requests.get(url, timeout=15, allow_redirects=True)
            print(f"   ✅ {protocol.upper()}: {response.status_code} - {response.reason}")
            if response.status_code == 200:
                working_url = url
                break
        except requests.exceptions.ConnectTimeout:
            print(f"   ❌ {protocol.upper()}: Connection timeout")
        except requests.exceptions.ConnectionError as e:
            print(f"   ❌ {protocol.upper()}: Connection failed - {e}")
        except Exception as e:
            print(f"   ❌ {protocol.upper()}: Error - {e}")
    else:
        print("   → Domain is not accessible via HTTP/HTTPS")
        print("   → Contact your hosting provider to enable external access")
        return
    
    # Test 3: WordPress REST API
    print("3. Testing WordPress REST API...")
    try:
        wp_api_url = f"{working_url}/wp-json/"
        response = requests.get(wp_api_url, timeout=10)
        if response.status_code == 200:
            print(f"   ✅ WordPress REST API accessible")
            data = response.json()
            print(f"   WordPress version: {data.get('gmt_offset', 'Unknown')}")
        else:
            print(f"   ❌ WordPress REST API: {response.status_code}")
            if response.status_code == 404:
                print("   → WordPress may not be installed or permalinks not configured")
            else:
                print("   → Check WordPress REST API settings")
    except Exception as e:
        print(f"   ❌ WordPress REST API error: {e}")
    
    # Test 4: WooCommerce REST API
    print("4. Testing WooCommerce REST API...")
    try:
        wc_api_url = f"{working_url}/wp-json/wc/v3/"
        response = requests.get(wc_api_url, timeout=10)
        if response.status_code == 200:
            print(f"   ✅ WooCommerce REST API base accessible")
        else:
            print(f"   ❌ WooCommerce REST API: {response.status_code}")
            if response.status_code == 404:
                print("   → WooCommerce plugin may not be installed")
                print("   → Or WooCommerce REST API is disabled")
            else:
                print("   → Check WooCommerce settings")
    except Exception as e:
        print(f"   ❌ WooCommerce REST API error: {e}")
    
    print()
    print("📋 Next Steps:")
    print("1. Verify your website loads at https://printeregg.com")
    print("2. Check if permalinks are enabled (not 'Plain' structure)")
    print("3. Ensure WooCommerce plugin is installed and activated")
    print("4. Enable WooCommerce REST API in WooCommerce settings")
    print("5. Contact hosting provider if domain blocks external requests")

if __name__ == "__main__":
    test_domain_connectivity()