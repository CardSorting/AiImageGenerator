#!/usr/bin/env python3
"""
Debug Authentication Pipeline - Investigate why upload pipeline requires multiple failure checks
"""

import asyncio
import logging
import aiohttp
import base64
import os
from datetime import datetime
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AuthenticationDebugger:
    """Debug authentication issues in the upload pipeline"""
    
    def __init__(self):
        self.config = Config()
        self.store_url = self.config.woocommerce_store_url
        self.consumer_key = self.config.woocommerce_consumer_key
        self.consumer_secret = self.config.woocommerce_consumer_secret
        self.wp_username = self.config.wp_username
        self.wp_password = self.config.wp_password
        
        # Ensure URL has proper scheme
        if not self.store_url.startswith(('http://', 'https://')):
            self.store_url = f"https://{self.store_url}"
            
        print(f"Store URL: {self.store_url}")
        print(f"WP Username: {self.wp_username}")
        print(f"WP Password: {'*' * len(self.wp_password) if self.wp_password else 'None'}")
        print(f"Consumer Key: {self.consumer_key[:10]}..." if self.consumer_key else "None")
        print(f"Consumer Secret: {'*' * 10}" if self.consumer_secret else "None")
    
    async def test_wordpress_endpoints(self):
        """Test various WordPress endpoints to understand authentication issues"""
        print("\n=== Testing WordPress Endpoints ===")
        
        # Test basic connectivity
        await self._test_basic_connectivity()
        
        # Test WordPress Application Password
        await self._test_wordpress_app_password()
        
        # Test WooCommerce Consumer Key
        await self._test_woocommerce_consumer_key()
        
        # Test media upload endpoint specifically
        await self._test_media_upload_endpoint()
        
        # Test alternative authentication methods
        await self._test_alternative_auth_methods()
    
    async def _test_basic_connectivity(self):
        """Test basic connectivity to WordPress site"""
        print("\n--- Testing Basic Connectivity ---")
        
        try:
            async with aiohttp.ClientSession() as session:
                # Test main site
                async with session.get(self.store_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"Main site status: {response.status}")
                    
                # Test WordPress REST API
                wp_api_url = f"{self.store_url}/wp-json/wp/v2"
                async with session.get(wp_api_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"WordPress API status: {response.status}")
                    
                # Test WooCommerce REST API
                wc_api_url = f"{self.store_url}/wp-json/wc/v3"
                async with session.get(wc_api_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"WooCommerce API status: {response.status}")
                    
        except Exception as e:
            print(f"Connectivity test failed: {e}")
    
    async def _test_wordpress_app_password(self):
        """Test WordPress Application Password authentication"""
        print("\n--- Testing WordPress Application Password ---")
        
        if not self.wp_username or not self.wp_password:
            print("❌ WordPress credentials not available")
            return
            
        try:
            auth_url = f"{self.store_url}/wp-json/wp/v2/users/me"
            
            async with aiohttp.ClientSession() as session:
                auth = aiohttp.BasicAuth(self.wp_username, self.wp_password)
                
                async with session.get(auth_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"WordPress auth test status: {response.status}")
                    
                    if response.status == 200:
                        user_data = await response.json()
                        print(f"✅ WordPress auth successful - User: {user_data.get('name', 'Unknown')}")
                        
                        # Test media upload permissions
                        media_url = f"{self.store_url}/wp-json/wp/v2/media"
                        async with session.get(media_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as media_response:
                            print(f"Media endpoint access: {media_response.status}")
                            
                    else:
                        response_text = await response.text()
                        print(f"❌ WordPress auth failed: {response.status}")
                        print(f"Response: {response_text[:300]}...")
                        
        except Exception as e:
            print(f"WordPress auth test failed: {e}")
    
    async def _test_woocommerce_consumer_key(self):
        """Test WooCommerce Consumer Key authentication"""
        print("\n--- Testing WooCommerce Consumer Key ---")
        
        if not self.consumer_key or not self.consumer_secret:
            print("❌ WooCommerce credentials not available")
            return
            
        try:
            # Test products endpoint
            products_url = f"{self.store_url}/wp-json/wc/v3/products"
            
            async with aiohttp.ClientSession() as session:
                auth = aiohttp.BasicAuth(self.consumer_key, self.consumer_secret)
                
                async with session.get(products_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"WooCommerce products test status: {response.status}")
                    
                    if response.status == 200:
                        products = await response.json()
                        print(f"✅ WooCommerce auth successful - Found {len(products)} products")
                        
                        # Test if we can access media through WooCommerce
                        media_url = f"{self.store_url}/wp-json/wp/v2/media"
                        async with session.get(media_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as media_response:
                            print(f"Media endpoint via WooCommerce auth: {media_response.status}")
                            
                    else:
                        response_text = await response.text()
                        print(f"❌ WooCommerce auth failed: {response.status}")
                        print(f"Response: {response_text[:300]}...")
                        
        except Exception as e:
            print(f"WooCommerce auth test failed: {e}")
    
    async def _test_media_upload_endpoint(self):
        """Test media upload endpoint with actual image data"""
        print("\n--- Testing Media Upload Endpoint ---")
        
        # Create a minimal test image
        test_image_data = self._create_test_image()
        
        upload_url = f"{self.store_url}/wp-json/wp/v2/media"
        
        # Test with WordPress auth
        if self.wp_username and self.wp_password:
            await self._test_upload_with_auth(upload_url, test_image_data, "WordPress Application Password", 
                                            aiohttp.BasicAuth(self.wp_username, self.wp_password))
        
        # Test with WooCommerce auth  
        if self.consumer_key and self.consumer_secret:
            await self._test_upload_with_auth(upload_url, test_image_data, "WooCommerce Consumer Key",
                                            aiohttp.BasicAuth(self.consumer_key, self.consumer_secret))
    
    async def _test_upload_with_auth(self, upload_url, image_data, auth_name, auth):
        """Test upload with specific authentication method"""
        print(f"\n--- Testing {auth_name} Upload ---")
        
        try:
            headers = {
                'Content-Type': 'image/png',
                'Content-Disposition': 'attachment; filename="test_debug.png"',
            }
            
            params = {
                'title': 'Debug Test Image',
                'alt_text': 'Debug test image for authentication',
                'caption': 'Generated by authentication debugger'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    upload_url,
                    headers=headers,
                    params=params,
                    data=image_data,
                    auth=auth,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    print(f"{auth_name} upload status: {response.status}")
                    
                    if response.status == 201:
                        media_info = await response.json()
                        print(f"✅ Upload successful - Media ID: {media_info.get('id')}")
                        print(f"URL: {media_info.get('source_url')}")
                        
                        # Clean up - delete the test image
                        await self._delete_test_media(media_info.get('id'), auth)
                        
                    else:
                        response_text = await response.text()
                        print(f"❌ Upload failed: {response.status}")
                        print(f"Response: {response_text[:500]}...")
                        
        except Exception as e:
            print(f"{auth_name} upload test failed: {e}")
    
    async def _delete_test_media(self, media_id, auth):
        """Delete test media after upload test"""
        if not media_id:
            return
            
        try:
            delete_url = f"{self.store_url}/wp-json/wp/v2/media/{media_id}"
            
            async with aiohttp.ClientSession() as session:
                async with session.delete(delete_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        print(f"🧹 Test media {media_id} deleted successfully")
                    else:
                        print(f"⚠️ Could not delete test media {media_id}: {response.status}")
                        
        except Exception as e:
            print(f"Error deleting test media: {e}")
    
    async def _test_alternative_auth_methods(self):
        """Test alternative authentication methods"""
        print("\n--- Testing Alternative Authentication Methods ---")
        
        # Test if the site requires specific headers
        await self._test_custom_headers()
        
        # Test if there are rate limiting issues
        await self._test_rate_limiting()
        
        # Test if there are SSL/TLS issues
        await self._test_ssl_issues()
    
    async def _test_custom_headers(self):
        """Test with custom headers that might be required"""
        print("\n--- Testing Custom Headers ---")
        
        test_headers = [
            {'User-Agent': 'WooCommerce/1.0 (WordPress; +https://woocommerce.com)'},
            {'X-Requested-With': 'XMLHttpRequest'},
            {'Accept': 'application/json'},
            {'Content-Type': 'application/json'},
        ]
        
        for headers in test_headers:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(f"{self.store_url}/wp-json/wp/v2", 
                                         headers=headers, 
                                         timeout=aiohttp.ClientTimeout(total=10)) as response:
                        print(f"Headers {headers}: {response.status}")
                        
            except Exception as e:
                print(f"Custom headers test failed: {e}")
    
    async def _test_rate_limiting(self):
        """Test for rate limiting issues"""
        print("\n--- Testing Rate Limiting ---")
        
        try:
            async with aiohttp.ClientSession() as session:
                # Make multiple rapid requests
                for i in range(5):
                    async with session.get(f"{self.store_url}/wp-json/wp/v2", 
                                         timeout=aiohttp.ClientTimeout(total=5)) as response:
                        print(f"Request {i+1}: {response.status}")
                        
                        # Check for rate limiting headers
                        if 'X-RateLimit-Remaining' in response.headers:
                            print(f"Rate limit remaining: {response.headers['X-RateLimit-Remaining']}")
                        if 'Retry-After' in response.headers:
                            print(f"Retry after: {response.headers['Retry-After']}")
                            
        except Exception as e:
            print(f"Rate limiting test failed: {e}")
    
    async def _test_ssl_issues(self):
        """Test for SSL/TLS issues"""
        print("\n--- Testing SSL Issues ---")
        
        try:
            # Test with different SSL configurations
            ssl_configs = [
                None,  # Default
                False,  # No SSL verification
            ]
            
            for ssl_config in ssl_configs:
                try:
                    async with aiohttp.ClientSession() as session:
                        async with session.get(f"{self.store_url}/wp-json/wp/v2", 
                                             ssl=ssl_config,
                                             timeout=aiohttp.ClientTimeout(total=10)) as response:
                            print(f"SSL config {ssl_config}: {response.status}")
                            
                except Exception as e:
                    print(f"SSL config {ssl_config} failed: {e}")
                    
        except Exception as e:
            print(f"SSL test failed: {e}")
    
    def _create_test_image(self):
        """Create a minimal test PNG image"""
        # Minimal PNG data (1x1 transparent pixel)
        png_data = base64.b64decode(
            'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jd'
            'aYHwAAAABJRU5ErkJggg=='
        )
        return png_data
    
    def summarize_issues(self):
        """Provide a summary of potential issues and solutions"""
        print("\n" + "="*60)
        print("AUTHENTICATION PIPELINE ANALYSIS")
        print("="*60)
        
        print("\n🔍 IDENTIFIED ISSUES:")
        print("1. WordPress Application Password authentication failing")
        print("2. WooCommerce Consumer Key authentication failing")
        print("3. System falling back to base64 embedding")
        print("4. Multiple authentication attempts causing delays")
        
        print("\n💡 POTENTIAL SOLUTIONS:")
        print("1. Verify WordPress Application Password is correctly configured")
        print("2. Check if WooCommerce Consumer Key has media upload permissions")
        print("3. Implement authentication caching to reduce retry attempts")
        print("4. Add authentication validation during initialization")
        print("5. Optimize fallback strategy to be more efficient")
        
        print("\n🔧 RECOMMENDED FIXES:")
        print("1. Add authentication pre-validation")
        print("2. Implement smart authentication method selection")
        print("3. Cache successful authentication methods")
        print("4. Reduce timeout periods for failed methods")
        print("5. Improve error handling and user feedback")

async def main():
    """Run comprehensive authentication debugging"""
    print("🔍 Starting Authentication Pipeline Debugging")
    print("="*60)
    
    debugger = AuthenticationDebugger()
    
    # Run all tests
    await debugger.test_wordpress_endpoints()
    
    # Provide summary
    debugger.summarize_issues()
    
    print("\n✅ Authentication debugging completed!")

if __name__ == "__main__":
    asyncio.run(main())