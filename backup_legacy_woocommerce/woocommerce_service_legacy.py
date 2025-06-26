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
from .wordpress_media_service import WordPressMediaService
from utils.metadata_enhancer import ImageMetadataEnhancer

logger = logging.getLogger(__name__)

class WooCommerceService:
    """Service for syncing images to WooCommerce as playmat products"""
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str, 
                 wp_username: REDACTED_SECRET = None, wp_password: REDACTED_SECRET = None):
        """
        Initialize WooCommerce service with optional WordPress media upload capability
        
        Args:
            store_url: WooCommerce store URL
            consumer_key: WooCommerce API consumer key
            consumer_secret: WooCommerce API consumer secret
            wp_username: WordPress username for media uploads (optional)
            wp_password: WordPress application password for media uploads (optional)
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
        
        # Initialize WordPress media service for proper image uploads
        self.media_service = WordPressMediaService(
            store_url=store_url,
            username=wp_username,
            password=wp_password,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret
        )
        
        # Initialize enhanced metadata generator
        self.metadata_enhancer = ImageMetadataEnhancer()
        
        logger.info(f"WooCommerce service initialized for {store_url}")
        if wp_username and wp_password:
            logger.info("WordPress media upload capability enabled")
        else:
            logger.info("WordPress media upload will use fallback method")
        logger.info("Enhanced image metadata generation enabled")

    async def sync_image_as_product(self, image_bytes: bytes, prompt: str, user_name: str, user_id: int, aspect_ratio: str = None) -> Optional[Dict[str, Any]]:
        """
        Sync generated image to WooCommerce as a product
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio (determines product type)
            
        Returns:
            Dictionary with product info or None if failed
        """
        try:
            # Run the sync in a thread to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._sync_image_sync, image_bytes, prompt, user_name, user_id, aspect_ratio)
            return result
        except Exception as e:
            logger.error(f"Error syncing image to WooCommerce: {e}")
            return None

    def _sync_image_sync(self, image_bytes: bytes, prompt: str, user_name: str, user_id: int, aspect_ratio: str = None) -> Optional[Dict[str, Any]]:
        """Synchronous image sync to WooCommerce with proper image handling"""
        try:
            # Determine product type based on aspect ratio
            is_artist_trading_card = aspect_ratio == "9:16"
            
            if is_artist_trading_card:
                # Artist Trading Card product
                product_name = f"Custom Artist Trading Card - {prompt[:40]}{'...' if len(prompt) > 40 else ''}"
                product_sku = self._generate_atc_sku(user_name)
                product_price = "8.99"
                category_name = "Artist Trading Cards"
                filename_prefix = "atc"
            else:
                # Standard playmat product
                product_name = f"Custom Art Playmat - {prompt[:50]}{'...' if len(prompt) > 50 else ''}"
                product_sku = self._generate_sku(user_name)
                product_price = "34.99"
                category_name = "Playmats"
                filename_prefix = "playmat"
            
            # Generate enhanced metadata for the image first
            enhanced_metadata = self.metadata_enhancer.generate_image_metadata(
                prompt=prompt,
                user_name=user_name,
                product_type="atc" if is_artist_trading_card else "playmat",
                aspect_ratio=aspect_ratio or "16:9"
            )
            
            # Generate enhanced alt text
            enhanced_alt_text = self.metadata_enhancer.generate_enhanced_alt_text(
                prompt=prompt,
                product_type="atc" if is_artist_trading_card else "playmat",
                aspect_ratio=aspect_ratio or "16:9",
                user_name=user_name
            )
            
            # Attempt proper WordPress media upload
            images_data = []
            media_upload_success = False
            
            try:
                
                # Attempt synchronous WordPress media upload using enhanced metadata
                media_result = self._upload_image_to_wordpress_media_sync(
                    image_bytes=image_bytes,
                    filename=f"{filename_prefix}_{product_sku}.png",
                    alt_text=enhanced_alt_text,
                    title=enhanced_metadata['title']
                )
                
                if media_result:
                    # Successfully uploaded to WordPress media library with enhanced metadata
                    images_data = [{
                        'id': media_result['id'],
                        'src': media_result['url'],
                        'name': enhanced_metadata['title'],
                        'alt': enhanced_alt_text
                    }]
                    media_upload_success = True
                    logger.info(f"Successfully uploaded image with enhanced metadata to WordPress media library: {media_result['id']}")
                    logger.info(f"Enhanced alt text: {enhanced_alt_text[:100]}...")
                    logger.info(f"Detected style: {enhanced_metadata.get('detected_style', 'none')}, colors: {enhanced_metadata.get('detected_colors', [])}")
                    
            except Exception as media_error:
                REDACTED_SECRETf"WordPress media upload failed: {media_error}")
                logger.info("Proceeding without image upload")
            
            # Generate enhanced product description using metadata insights
            if media_upload_success:
                if is_artist_trading_card:
                    product_description = self._generate_enhanced_atc_description(prompt, user_name, enhanced_metadata)
                else:
                    product_description = self._generate_enhanced_product_description(prompt, user_name, enhanced_metadata)
            else:
                # Fallback to embedded base64 image in description with enhanced metadata
                image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                if is_artist_trading_card:
                    product_description = self._generate_enhanced_atc_description(prompt, user_name, enhanced_metadata, image_base64)
                else:
                    product_description = self._generate_enhanced_product_description(prompt, user_name, enhanced_metadata, image_base64)
            
            # Create product data (with or without image)
            product_data = {
                "name": product_name,
                "sku": product_sku,
                "type": "simple",
                "regular_price": product_price,
                "description": product_description,
                "short_description": f"Unique custom {category_name.rstrip('s').lower()} featuring: '{prompt[:100]}{'...' if len(prompt) > 100 else ''}'",
                "categories": [
                    {"name": category_name}
                ],
                "tags": self._generate_enhanced_product_tags(enhanced_metadata, user_name),
                "images": images_data,
                "manage_stock": True,
                "stock_quantity": 1,
                "in_stock": True,
                "status": "publish",
                "shipping_class": "standard",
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

    def _upload_image_to_wordpress_media_sync(self, image_bytes: bytes, filename: str, 
                                             alt_text: REDACTED_SECRET = None, title: REDACTED_SECRET = None):
        """Upload image directly to WordPress media library using synchronous requests"""
        try:
            import requests
            import mimetypes
            from datetime import datetime
            
            # Prepare the upload
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                filename += '.png'
            
            # Get MIME type
            mime_type, _ = mimetypes.guess_type(filename)
            if not mime_type:
                mime_type = 'image/png'
            
            # Create unique filename to avoid conflicts
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_filename = f"{timestamp}_{filename}"
            
            # WordPress REST API media endpoint
            upload_url = f"{self.store_url}/wp-json/wp/v2/media"
            
            # Prepare headers
            headers = {
                'Content-Type': mime_type,
                'Content-Disposition': f'attachment; filename="{unique_filename}"',
            }
            
            # Prepare request parameters
            params = {
                'title': title or filename.replace('_', ' ').replace('.png', '').title(),
                'alt_text': alt_text or 'AI Generated Image',
                'caption': f"AI Generated Image - {title or filename}",
                'description': f"AI Generated Image uploaded on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            
            # Try different authentication methods
            auth_methods = []
            
            # 1. WordPress username and application password (preferred)
            if self.media_service.username and self.media_service.password:
                auth_methods.append(('WordPress Basic Auth', (self.media_service.username, self.media_service.password)))
            
            # 2. WooCommerce consumer key/secret (fallback)
            if self.media_service.consumer_key and self.media_service.consumer_secret:
                auth_methods.append(('WooCommerce OAuth', (self.media_service.consumer_key, self.media_service.consumer_secret)))
            
            for auth_name, auth_creds in auth_methods:
                try:
                    # Make the upload request
                    response = requests.post(
                        upload_url,
                        headers=headers,
                        params=params,
                        data=image_bytes,
                        auth=auth_creds,
                        timeout=30
                    )
                    
                    if response.status_code == 201:
                        # Success - return media info
                        media_info = response.json()
                        logger.info(f"Successfully uploaded image using {auth_name}")
                        return {
                            'id': media_info['id'],
                            'url': media_info['source_url'],
                            'title': media_info['title']['rendered'],
                            'alt_text': media_info.get('alt_text', ''),
                            'filename': unique_filename,
                            'mime_type': media_info['mime_type']
                        }
                    elif response.status_code == 401:
                        REDACTED_SECRETf"{auth_name} failed: 401 - Authentication required")
                        continue  # Try next auth method
                    elif response.status_code == 403:
                        REDACTED_SECRETf"{auth_name} failed: 403 - Insufficient permissions")
                        continue  # Try next auth method
                    else:
                        REDACTED_SECRETf"{auth_name} failed: {response.status_code} - {response.text[:200]}")
                        continue  # Try next auth method
                        
                except requests.exceptions.Timeout:
                    REDACTED_SECRETf"{auth_name} timeout")
                    continue
                except requests.exceptions.ConnectionError:
                    REDACTED_SECRETf"{auth_name} connection error")
                    continue
                except Exception as auth_error:
                    REDACTED_SECRETf"{auth_name} error: {auth_error}")
                    continue
            
            # If all authentication methods failed, return None
            REDACTED_SECRET"All WordPress media upload authentication methods failed")
            return None
                
        except Exception as e:
            logger.error(f"Error uploading image to WordPress media: {e}")
            return None

    def _upload_image_to_media(self, image_bytes: bytes, filename: str):
        """Create external image reference for WooCommerce products (legacy fallback)"""
        try:
            import os
            import hashlib
            
            # Save image to local storage for serving
            images_dir = "generated_images"
            os.makedirs(images_dir, exist_ok=True)
            
            # Create unique filename based on content hash
            image_hash = hashlib.md5(image_bytes).hexdigest()
            local_filename = f"{image_hash}.png"
            local_path = os.path.join(images_dir, local_filename)
            
            # Save image locally
            with open(local_path, 'wb') as f:
                f.write(image_bytes)
            
            # Create external image reference
            # Use a publicly accessible URL for the image
            external_url = f"https://replit.com/@{os.getenv('REPL_OWNER', 'user')}/{os.getenv('REPL_SLUG', 'discord-bot')}/raw/main/{images_dir}/{local_filename}"
            
            image_data = {
                'src': external_url,
                'name': filename.replace('.png', '').replace('_', ' ').title(),
                'alt': 'Custom Playmat Design'
            }
            
            logger.info(f"Created external image reference: {external_url}")
            return image_data
                
        except Exception as e:
            logger.error(f"Error creating external image reference: {e}")
            return None

    def _generate_product_description(self, prompt: str, user_name: str, image_base64: REDACTED_SECRET = None) -> str:
        """Generate detailed product description with optional embedded image"""
        
        # Add embedded image if provided
        image_html = ""
        if image_base64:
            image_html = f'<img src="data:image/png;base64,{image_base64}" alt="Custom Playmat Design" style="max-width: 100%; height: auto; margin: 20px 0; border: 1px solid #ddd; border-radius: 8px;" />'
        
        return f"""
<h2>🎨 Custom Art Playmat</h2>

{image_html}

<p>This unique playmat features custom artwork designed from your creative vision, bringing imagination to life on a high-quality gaming surface.</p>

<h3>✨ Product Details:</h3>
<ul>
<li><strong>Original Concept:</strong> "{prompt}"</li>
<li><strong>Created by:</strong> {user_name}</li>
<li><strong>Size:</strong> Standard playmat dimensions</li>
<li><strong>Material:</strong> Premium rubber base with smooth cloth top</li>
<li><strong>Print Quality:</strong> High-resolution digital printing</li>
<li><strong>Uniqueness:</strong> One-of-a-kind custom artwork</li>
</ul>

<h3>🎮 Perfect For:</h3>
<ul>
<li>Trading card games (Magic: The Gathering, Pokemon, Yu-Gi-Oh!)</li>
<li>Board games and tabletop gaming</li>
<li>Desk mat for work or gaming setup</li>
<li>Collectors of unique gaming accessories</li>
</ul>

<p>Experience gaming like never before with this custom playmat that reflects your unique artistic vision!</p>
"""

    def _generate_atc_product_description(self, prompt: str, user_name: str, image_base64: REDACTED_SECRET = None) -> str:
        """Generate detailed Artist Trading Card product description with optional embedded image"""
        
        # Add embedded image if provided
        image_html = ""
        if image_base64:
            image_html = f'<img src="data:image/png;base64,{image_base64}" alt="Custom Artist Trading Card Design" style="max-width: 300px; height: auto; margin: 20px 0; border: 1px solid #ddd; border-radius: 8px;" />'
        
        return f"""
<h2>🎨 Custom Artist Trading Card</h2>

{image_html}

<p>This unique Artist Trading Card (ATC) features custom artwork created from your creative vision in the traditional 2.5" x 3.5" format beloved by collectors worldwide.</p>

<h3>✨ Product Details:</h3>
<ul>
<li><strong>Original Concept:</strong> "{prompt}"</li>
<li><strong>Created by:</strong> {user_name}</li>
<li><strong>Size:</strong> 2.5" x 3.5" (64mm x 89mm) - Standard ATC dimensions</li>
<li><strong>Material:</strong> Premium 350gsm cardstock</li>
<li><strong>Finish:</strong> Smooth matte finish for optimal artwork display</li>
<li><strong>Orientation:</strong> Portrait format (9:16 aspect ratio)</li>
<li><strong>Uniqueness:</strong> One-of-a-kind custom digital artwork</li>
</ul>

<h3>🎯 Perfect For:</h3>
<ul>
<li>Artist Trading Card collectors and enthusiasts</li>
<li>Art lovers seeking miniature masterpieces</li>
<li>Trading card game players wanting unique artwork</li>
<li>Gift giving for creative individuals</li>
<li>Anyone who appreciates the ATC art tradition</li>
</ul>

<h3>📚 About Artist Trading Cards:</h3>
<p>Artist Trading Cards represent a unique art form where creativity meets collectibility. Measuring exactly 2.5" x 3.5", ATCs have been traded among artists worldwide since the 1990s, creating a global community of art exchange and appreciation.</p>

<p>This custom ATC combines traditional collecting appeal with modern digital art generation, creating a bridge between classic ATC culture and contemporary creative technology.</p>

<p>Add this unique piece to your collection and experience the joy of miniature art that captures your creative vision!</p>
"""

    def _generate_product_tags(self, user_name: str, user_id: int) -> list:
        """Generate product tags based on user only"""
        tags = [
            {"name": "Custom Playmat"},
            {"name": "Gaming Accessories"},
            {"name": "Digital Art"},
            {"name": f"Created by {user_name}"}
        ]
        
        return tags

    def _generate_enhanced_product_tags(self, metadata: Dict[str, Any], user_name: str) -> list:
        """Generate enhanced product tags using metadata insights"""
        tags = []
        
        # Core product tags
        if metadata.get('product_type') == 'atc':
            tags.extend([
                {"name": "Artist Trading Card"},
                {"name": "ATC Collectible"},
                {"name": "Miniature Art"},
                {"name": "Trading Card Art"}
            ])
        else:
            tags.extend([
                {"name": "Custom Gaming Playmat"},
                {"name": "Gaming Accessories"},
                {"name": "Tabletop Gaming"}
            ])
        
        # Style-based tags
        detected_style = metadata.get('detected_style')
        if detected_style:
            style_tags = {
                'fantasy': ["Fantasy Art", "Medieval", "Magic"],
                'sci-fi': ["Science Fiction", "Futuristic", "Space"],
                'nature': ["Nature Art", "Landscapes", "Wildlife"],
                'abstract': ["Abstract Art", "Modern Design"],
                'portrait': ["Character Art", "Portraits"],
                'animal': ["Animal Art", "Wildlife"],
                'urban': ["Urban Art", "Architecture"],
                'vintage': ["Vintage Style", "Retro"],
                'dark': ["Gothic Art", "Dark Fantasy"],
                'colorful': ["Vibrant Art", "Colorful Design"]
            }
            if detected_style in style_tags:
                for tag in style_tags[detected_style][:2]:  # Limit to 2 style tags
                    tags.append({"name": tag})
        
        # Color-based tags
        detected_colors = metadata.get('detected_colors', [])
        if detected_colors:
            for color in detected_colors[:2]:  # Limit to 2 color tags
                tags.append({"name": f"{color.title()} Artwork"})
        
        # Mood-based tags
        detected_mood = metadata.get('detected_mood')
        if detected_mood:
            mood_tags = {
                'peaceful': "Peaceful Art",
                'dramatic': "Dramatic Art",
                'mysterious': "Mysterious Art",
                'joyful': "Joyful Art",
                'ethereal': "Ethereal Art",
                'epic': "Epic Art"
            }
            if detected_mood in mood_tags:
                tags.append({"name": mood_tags[detected_mood]})
        
        # Creator tag
        tags.append({"name": f"Created by {user_name}"})
        
        # Generic valuable tags
        tags.extend([
            {"name": "Unique Design"},
            {"name": "Custom Artwork"},
            {"name": "Digital Art"}
        ])
        
        return tags[:12]  # Limit to 12 tags total

    def _generate_enhanced_product_description(self, prompt: str, user_name: str, metadata: Dict[str, Any], image_base64: REDACTED_SECRET = None) -> str:
        """Generate enhanced product description using metadata insights"""
        
        # Add embedded image if provided
        image_html = ""
        if image_base64:
            image_html = f'<img src="data:image/png;base64,{image_base64}" alt="{metadata.get("alt_text", "Custom Gaming Playmat")}" style="max-width: 500px; height: auto; margin: 20px 0; border: 1px solid #ddd; border-radius: 8px;" />'
        
        # Extract metadata for enhanced description
        detected_style = metadata.get('detected_style', '').title() if metadata.get('detected_style') else None
        detected_colors = metadata.get('detected_colors', [])
        detected_mood = metadata.get('detected_mood', '').title() if metadata.get('detected_mood') else None
        detected_subjects = metadata.get('detected_subjects', [])
        
        # Build style description
        style_description = ""
        if detected_style:
            style_description = f" featuring {detected_style.lower()} artistry"
        
        # Build color description
        color_description = ""
        if detected_colors:
            if len(detected_colors) == 1:
                color_description = f" with stunning {detected_colors[0]} tones"
            elif len(detected_colors) >= 2:
                color_description = f" showcasing {detected_colors[0]} and {detected_colors[1]} color palettes"
        
        # Build mood description
        mood_description = ""
        if detected_mood:
            mood_description = f" creating a {detected_mood.lower()} atmosphere"
        
        return f"""
<h2>🎮 Custom Gaming Playmat{style_description}</h2>

{image_html}

<p>This premium gaming playmat brings your creative vision to life{color_description}{mood_description}. Designed for serious gamers who demand both functionality and artistic excellence.</p>

<h3>✨ Product Details:</h3>
<ul>
<li><strong>Original Concept:</strong> "{prompt}"</li>
<li><strong>Created by:</strong> {user_name}</li>
<li><strong>Size:</strong> 24" x 14" (610mm x 356mm) - Perfect for gaming</li>
<li><strong>Material:</strong> Premium natural rubber base</li>
<li><strong>Surface:</strong> Smooth cloth top for optimal card gliding</li>
<li><strong>Thickness:</strong> 3mm for comfortable gaming sessions</li>
<li><strong>Edge:</strong> Stitched borders to prevent fraying</li>
<li><strong>Design:</strong> High-resolution custom artwork</li>
</ul>

<h3>🎨 Artistic Elements:</h3>
<ul>
{"<li><strong>Art Style:</strong> " + detected_style + " aesthetic</li>" if detected_style else ""}
{"<li><strong>Color Palette:</strong> " + ", ".join(detected_colors) + " tones</li>" if detected_colors else ""}
{"<li><strong>Mood:</strong> " + detected_mood + " atmosphere</li>" if detected_mood else ""}
{"<li><strong>Main Elements:</strong> " + ", ".join(detected_subjects[:3]) + "</li>" if detected_subjects else ""}
<li><strong>Resolution:</strong> Ultra-high definition for crisp detail</li>
<li><strong>Uniqueness:</strong> One-of-a-kind custom design</li>
</ul>

<h3>🎯 Perfect For:</h3>
<ul>
<li>Trading card games (Magic: The Gathering, Pokemon, Yu-Gi-Oh!)</li>
<li>Board games and tabletop gaming</li>
<li>Computer mouse pad for gaming setups</li>
<li>Desk mat for work or creative spaces</li>
<li>Collectors of unique gaming accessories</li>
<li>Anyone who appreciates custom digital art</li>
</ul>

<p>Transform your gaming experience with this custom playmat that perfectly captures your artistic vision and provides professional-grade gaming surface quality!</p>
"""

    def _generate_enhanced_atc_description(self, prompt: str, user_name: str, metadata: Dict[str, Any], image_base64: REDACTED_SECRET = None) -> str:
        """Generate enhanced Artist Trading Card description using metadata insights"""
        
        # Add embedded image if provided
        image_html = ""
        if image_base64:
            image_html = f'<img src="data:image/png;base64,{image_base64}" alt="{metadata.get("alt_text", "Custom Artist Trading Card")}" style="max-width: 300px; height: auto; margin: 20px 0; border: 1px solid #ddd; border-radius: 8px;" />'
        
        # Extract metadata for enhanced description
        detected_style = metadata.get('detected_style', '').title() if metadata.get('detected_style') else None
        detected_colors = metadata.get('detected_colors', [])
        detected_mood = metadata.get('detected_mood', '').title() if metadata.get('detected_mood') else None
        detected_subjects = metadata.get('detected_subjects', [])
        
        # Build style description
        style_description = ""
        if detected_style:
            style_description = f" in {detected_style.lower()} style"
        
        # Build color description
        color_description = ""
        if detected_colors:
            if len(detected_colors) == 1:
                color_description = f" with beautiful {detected_colors[0]} tones"
            elif len(detected_colors) >= 2:
                color_description = f" featuring {detected_colors[0]} and {detected_colors[1]} colors"
        
        return f"""
<h2>🎨 Custom Artist Trading Card{style_description}</h2>

{image_html}

<p>This unique Artist Trading Card showcases custom artwork{color_description}, created in the beloved 2.5" x 3.5" format treasured by collectors worldwide.</p>

<h3>✨ Product Details:</h3>
<ul>
<li><strong>Original Concept:</strong> "{prompt}"</li>
<li><strong>Created by:</strong> {user_name}</li>
<li><strong>Size:</strong> 2.5" x 3.5" (64mm x 89mm) - Standard ATC dimensions</li>
<li><strong>Material:</strong> Premium 350gsm cardstock</li>
<li><strong>Finish:</strong> Smooth matte finish for optimal artwork display</li>
<li><strong>Orientation:</strong> Portrait format (9:16 aspect ratio)</li>
<li><strong>Quality:</strong> Museum-grade printing for lasting beauty</li>
</ul>

<h3>🎨 Artistic Details:</h3>
<ul>
{"<li><strong>Art Style:</strong> " + detected_style + " aesthetic</li>" if detected_style else ""}
{"<li><strong>Color Scheme:</strong> " + ", ".join(detected_colors) + " palette</li>" if detected_colors else ""}
{"<li><strong>Atmosphere:</strong> " + detected_mood + " mood</li>" if detected_mood else ""}
{"<li><strong>Featured Elements:</strong> " + ", ".join(detected_subjects[:3]) + "</li>" if detected_subjects else ""}
<li><strong>Resolution:</strong> High-definition for crisp miniature detail</li>
<li><strong>Uniqueness:</strong> One-of-a-kind custom creation</li>
</ul>

<h3>🎯 Perfect For:</h3>
<ul>
<li>Artist Trading Card collectors and enthusiasts</li>
<li>Art lovers seeking miniature masterpieces</li>
<li>Trading card game players wanting unique artwork</li>
<li>Gift giving for creative individuals</li>
<li>Anyone who appreciates the ATC art tradition</li>
<li>Collectors of custom digital art</li>
</ul>

<h3>📚 About Artist Trading Cards:</h3>
<p>Artist Trading Cards represent a unique art form where creativity meets collectibility. These 2.5" x 3.5" miniature canvases have connected artists worldwide since the 1990s, fostering a global community of art exchange and appreciation.</p>

<p>This custom ATC bridges traditional collecting culture with modern digital artistry, creating a piece that honors both the classic ATC tradition and contemporary creative innovation.</p>

<p>Add this distinctive piece to your collection and experience the magic of miniature art that captures your personal creative vision!</p>
"""

    def _generate_sku(self, user_name: str) -> str:
        """Generate SKU based on username with increment"""
        # Clean username for SKU (remove special characters, limit length)
        clean_username = ''.join(c for c in user_name if c.isalnum())[:10].upper()
        if not clean_username:
            clean_username = "USER"
        
        try:
            # Search for existing products with similar SKUs to find the next increment
            response = self.wcapi.get("products", params={
                "search": clean_username,
                "per_page": 100,
                "orderby": "date",
                "order": "desc"
            })
            
            increment = 1
            if response.status_code == 200:
                products = response.json()
                # Find the highest increment for this username
                for product in products:
                    sku = product.get('sku', '')
                    if sku.startswith(clean_username):
                        # Extract increment number from SKU format: USERNAME001, USERNAME002, etc.
                        try:
                            increment_part = sku[len(clean_username):]
                            if increment_part.isdigit():
                                current_increment = int(increment_part)
                                if current_increment >= increment:
                                    increment = current_increment + 1
                        except (ValueError, IndexError):
                            continue
            
            # Format SKU with zero-padded increment
            sku = f"{clean_username}{increment:03d}"
            logger.info(f"Generated SKU for {user_name}: {sku}")
            return sku
            
        except Exception as e:
            # Fallback to timestamp-based SKU if API call fails
            REDACTED_SECRETf"Error generating SKU, using fallback: {e}")
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            return f"{clean_username}{timestamp[-6:]}"

    def _generate_atc_sku(self, user_name: str) -> str:
        """Generate Artist Trading Card SKU based on username with increment"""
        # Clean username for SKU (remove special characters, limit length)
        clean_username = ''.join(c for c in user_name if c.isalnum())[:8].upper()
        if not clean_username:
            clean_username = "USER"
        
        try:
            # Search for existing ATC products with similar SKUs to find the next increment
            response = self.wcapi.get("products", params={
                "search": f"ATC{clean_username}",
                "per_page": 100,
                "orderby": "date",
                "order": "desc"
            })
            
            increment = 1
            if response.status_code == 200:
                products = response.json()
                # Find the highest increment for this username
                for product in products:
                    sku = product.get('sku', '')
                    if sku.startswith(f"ATC{clean_username}"):
                        # Extract increment number from SKU format: ATCUSERNAME001, ATCUSERNAME002, etc.
                        try:
                            increment_part = sku[len(f"ATC{clean_username}"):]
                            if increment_part.isdigit():
                                current_increment = int(increment_part)
                                if current_increment >= increment:
                                    increment = current_increment + 1
                        except (ValueError, IndexError):
                            continue
            
            # Format ATC SKU with zero-padded increment
            sku = f"ATC{clean_username}{increment:03d}"
            logger.info(f"Generated ATC SKU for {user_name}: {sku}")
            return sku
            
        except Exception as e:
            # Fallback to timestamp-based SKU if API call fails
            REDACTED_SECRETf"Error generating ATC SKU, using fallback: {e}")
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            return f"ATC{clean_username}{timestamp[-6:]}"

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