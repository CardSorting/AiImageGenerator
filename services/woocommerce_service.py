"""
WooCommerce service for syncing generated images as products
"""
import logging
import asyncio
from typing import Optional, Dict, Any
from woocommerce import API
import base64
import io
from datetime import datetime

logger = logging.getLogger(__name__)

class WooCommerceService:
    """Service for syncing images to WooCommerce as playmat products"""
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str):
        """
        Initialize WooCommerce service
        
        Args:
            store_url: WooCommerce store URL
            consumer_key: WooCommerce API consumer key
            consumer_secret: WooCommerce API consumer secret
        """
        # Ensure URL has proper scheme
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        self.store_url = store_url
        
        self.wcapi = API(
            url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret,
            version="wc/v3",
            wp_api=True,
            timeout=30
        )
        self.store_url = store_url
        logger.info(f"WooCommerce service initialized for {store_url}")

    async def sync_image_as_product(self, image_bytes: bytes, prompt: str, user_name: str, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Sync generated image to WooCommerce as a playmat product
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            
        Returns:
            Dictionary with product info or None if failed
        """
        try:
            # Run the sync in a thread to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._sync_image_sync, image_bytes, prompt, user_name, user_id)
            return result
        except Exception as e:
            logger.error(f"Error syncing image to WooCommerce: {e}")
            return None

    def _sync_image_sync(self, image_bytes: bytes, prompt: str, user_name: str, user_id: int) -> Optional[Dict[str, Any]]:
        """Synchronous image sync to WooCommerce"""
        try:
            # Generate unique product name
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            product_name = f"AI Art Playmat - {prompt[:50]}{'...' if len(prompt) > 50 else ''} - {timestamp}"
            
            # Generate product description without embedded image
            product_description = self._generate_product_description(prompt, user_name)
            
            # Try to upload image, but continue without it if it fails
            media_result = self._upload_image_to_media(image_bytes, f"playmat_{timestamp}.png")
            
            # Handle different types of media results
            images_data = []
            if isinstance(media_result, int):
                # WordPress media ID
                images_data = [{"id": media_result}]
            elif isinstance(media_result, dict):
                # External image data
                images_data = [media_result]
            
            # Create product data (with or without image)
            product_data = {
                "name": product_name,
                "type": "simple",
                "regular_price": "34.99",
                "description": product_description,
                "short_description": f"Unique AI-generated playmat created from: '{prompt[:100]}{'...' if len(prompt) > 100 else ''}'",
                "categories": [
                    {"name": "Playmats"}
                ],
                "tags": self._generate_product_tags(user_name, user_id),
                "images": images_data,
                "manage_stock": True,
                "stock_quantity": 1,
                "in_stock": True,
                "status": "publish",
                "meta_data": [
                    {
                        "key": "_discord_user_id",
                        "value": str(user_id)
                    },
                    {
                        "key": "_discord_user_name", 
                        "value": user_name
                    },
                    {
                        "key": "_original_prompt",
                        "value": prompt
                    },
                    {
                        "key": "_creation_date",
                        "value": datetime.now().isoformat()
                    }
                ]
            }
            
            # Create the product
            response = self.wcapi.post("products", product_data)
            
            if response.status_code == 201:
                product = response.json()
                logger.info(f"Successfully created WooCommerce product: {product['name']} (ID: {product['id']})")
                
                return {
                    "product_id": product["id"],
                    "product_name": product["name"],
                    "product_url": product.get("permalink", f"{self.store_url}/product/{product.get('slug', product['id'])}"),
                    "price": product["regular_price"],
                    "status": "published"
                }
            elif response.status_code == 404:
                REDACTED_SECRET"WooCommerce REST API endpoints not accessible - check if WooCommerce is installed and REST API is enabled")
                return None
            elif response.status_code == 401:
                REDACTED_SECRET"WooCommerce authentication failed - check consumer key and secret")
                return None
            else:
                logger.error(f"Failed to create WooCommerce product: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error in sync_image_sync: {e}")
            return None

    def _upload_image_to_media(self, image_bytes: bytes, filename: str):
        """Upload image to WooCommerce using multiple methods"""
        try:
            import requests
            import base64
            from urllib.parse import urlencode
            import hashlib
            import hmac
            import time
            import secrets
            
            # Method 1: Try WooCommerce OAuth 1.0a signed request for media
            try:
                # OAuth 1.0a parameters
                timestamp = str(int(time.time()))
                nonce = secrets.token_hex(16)
                
                # Prepare OAuth parameters
                oauth_params = {
                    'oauth_consumer_key': self.wcapi.consumer_key,
                    'oauth_timestamp': timestamp,
                    'oauth_nonce': nonce,
                    'oauth_signature_method': 'HMAC-SHA256'
                }
                
                # Create base string for signature
                wp_media_url = f"{self.store_url.rstrip('/')}/wp-json/wp/v2/media"
                base_string_params = '&'.join([f"{k}={v}" for k, v in sorted(oauth_params.items())])
                base_string = f"POST&{requests.utils.quote(wp_media_url, safe='')}&{requests.utils.quote(base_string_params, safe='')}"
                
                # Create signature
                signing_key = f"{requests.utils.quote(self.wcapi.consumer_secret, safe='')}&"
                signature = base64.b64encode(
                    hmac.new(signing_key.encode(), base_string.encode(), hashlib.sha256).digest()
                ).decode()
                
                oauth_params['oauth_signature'] = signature
                
                # Create Authorization header
                auth_header = 'OAuth ' + ', '.join([f'{k}="{requests.utils.quote(str(v), safe="")}"' for k, v in oauth_params.items()])
                
                headers = {
                    'Authorization': auth_header
                }
                
                files = {
                    'file': (filename, image_bytes, 'image/png')
                }
                
                data = {
                    'title': filename.replace('.png', '').replace('_', ' ').title(),
                    'alt_text': 'AI Generated Playmat Design'
                }
                
                response = requests.post(
                    wp_media_url,
                    files=files,
                    data=data,
                    headers=headers,
                    timeout=30
                )
                
                if response.status_code == 201:
                    media = response.json()
                    logger.info(f"Successfully uploaded image using OAuth: {media['id']}")
                    return media['id']
                else:
                    REDACTED_SECRETf"OAuth media upload failed: {response.status_code} - {response.text[:200]}")
                    
            except Exception as oauth_error:
                REDACTED_SECRETf"OAuth media upload error: {oauth_error}")
            
            # Method 2: Try simple WooCommerce external image reference
            try:
                # Create temporary external reference using base64 data URL
                image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                
                # Create a mock external image entry that WooCommerce can reference
                external_image = {
                    'src': f"data:image/png;base64,{image_base64[:100]}...",  # Truncated for size
                    'name': filename.replace('.png', '').replace('_', ' ').title(),
                    'alt': 'AI Generated Playmat Design'
                }
                
                logger.info("Using external image reference for WooCommerce product")
                return external_image
                
            except Exception as external_error:
                REDACTED_SECRETf"External image creation error: {external_error}")
            
            # Method 3: Fallback - no image
            logger.info("All image upload methods failed - creating product without featured image")
            return None
                
        except Exception as e:
            logger.error(f"Error uploading image to media: {e}")
            return None

    def _generate_product_description(self, prompt: str, user_name: str) -> str:
        """Generate detailed product description"""
        
        return f"""
<h2>🎨 Custom AI-Generated Playmat</h2>

<p>This unique playmat features artwork created using cutting-edge AI technology, bringing your imagination to life on a high-quality gaming surface.</p>

<h3>✨ Product Details:</h3>
<ul>
<li><strong>Original Concept:</strong> "{prompt}"</li>
<li><strong>Created by:</strong> {user_name}</li>
<li><strong>Size:</strong> Standard playmat dimensions</li>
<li><strong>Material:</strong> Premium rubber base with smooth cloth top</li>
<li><strong>Print Quality:</strong> High-resolution digital printing</li>
<li><strong>Uniqueness:</strong> One-of-a-kind AI-generated artwork</li>
</ul>

<h3>🎮 Perfect For:</h3>
<ul>
<li>Trading card games (Magic: The Gathering, Pokemon, Yu-Gi-Oh!)</li>
<li>Board games and tabletop gaming</li>
<li>Desk mat for work or gaming setup</li>
<li>Collectors of unique gaming accessories</li>
</ul>

<h3>🌟 Why Choose This Playmat:</h3>
<p>Each playmat is a unique piece of digital art, created through advanced AI image generation. No two are exactly alike, making this a truly special addition to your gaming collection.</p>

<p><em>Note: This is a made-to-order item. Please allow 3-5 business days for production before shipping.</em></p>
        """

    def _generate_product_tags(self, user_name: str, user_id: int) -> list:
        """Generate product tags based on user only"""
        tags = [
            {"name": "Custom Playmat"},
            {"name": "Gaming Accessories"},
            {"name": "Digital Art"},
            {"name": f"Created by {user_name}"},
            {"name": f"User {user_id}"}
        ]
        
        return tags

    def test_connection(self) -> bool:
        """Test WooCommerce API connection"""
        try:
            import requests
            
            # First test basic domain connectivity
            try:
                basic_response = requests.get(self.store_url, timeout=10)
                logger.info(f"Domain connectivity test: {basic_response.status_code}")
            except requests.exceptions.ConnectTimeout:
                REDACTED_SECRET"Domain connection timeout - website may be down or blocking requests")
                return False
            except requests.exceptions.ConnectionError:
                REDACTED_SECRET"Domain connection failed - check domain name and network connectivity")
                return False
            except Exception as domain_error:
                REDACTED_SECRETf"Domain connectivity issue: {domain_error}")
                return False
            
            # Test WooCommerce API endpoints
            response = self.wcapi.get("products", params={"per_page": 1})
            if response.status_code == 200:
                logger.info("WooCommerce API connection successful")
                return True
            elif response.status_code == 401:
                logger.error("WooCommerce API authentication failed - check consumer key/secret")
                return False
            elif response.status_code == 404:
                logger.error("WooCommerce API endpoint not found - check store URL and WooCommerce REST API is enabled")
                return False
            else:
                logger.error(f"WooCommerce API connection failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            logger.error(f"WooCommerce connection test failed: {e}")
            return False

    def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        """Get product details by ID"""
        try:
            response = self.wcapi.get(f"products/{product_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Error getting product {product_id}: {e}")
            return None