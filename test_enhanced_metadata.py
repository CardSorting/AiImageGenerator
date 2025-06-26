"""
Test script to demonstrate enhanced metadata and alt text functionality
"""
import asyncio
import logging
from utils.metadata_enhancer import ImageMetadataEnhancer
from services.woocommerce_service_v2 import WooCommerceService
import os
from PIL import Image
import io

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    # Create a simple test image
    img = Image.new('RGB', (512, 512), color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

async def test_metadata_enhancer():
    """Test the metadata enhancer with various prompts"""
    enhancer = ImageMetadataEnhancer()
    
    test_prompts = [
        {
            "prompt": "A majestic dragon breathing fire in a fantasy castle with golden armor",
            "user_name": "TestUser",
            "product_type": "playmat",
            "aspect_ratio": "16:9"
        },
        {
            "prompt": "Peaceful forest landscape with emerald trees and morning mist",
            "user_name": "NatureArtist",
            "product_type": "atc",
            "aspect_ratio": "9:16"
        },
        {
            "prompt": "Cyberpunk cityscape with neon lights and futuristic buildings",
            "user_name": "SciFiCreator",
            "product_type": "playmat",
            "aspect_ratio": "16:9"
        },
        {
            "prompt": "Abstract geometric patterns in vibrant rainbow colors",
            "user_name": "AbstractArtist",
            "product_type": "atc",
            "aspect_ratio": "9:16"
        }
    ]
    
    print("\n" + "="*80)
    print("ENHANCED METADATA AND ALT TEXT DEMONSTRATION")
    print("="*80)
    
    for i, test_case in enumerate(test_prompts, 1):
        print(f"\n📝 TEST CASE {i}: {test_case['product_type'].upper()}")
        print("-" * 50)
        print(f"Prompt: {test_case['prompt']}")
        print(f"User: {test_case['user_name']}")
        print(f"Type: {test_case['product_type']}")
        print(f"Aspect Ratio: {test_case['aspect_ratio']}")
        
        # Generate enhanced alt text
        alt_text = enhancer.generate_enhanced_alt_text(
            prompt=test_case['prompt'],
            product_type=test_case['product_type'],
            aspect_ratio=test_case['aspect_ratio'],
            user_name=test_case['user_name']
        )
        
        # Generate comprehensive metadata
        metadata = enhancer.generate_image_metadata(
            prompt=test_case['prompt'],
            user_name=test_case['user_name'],
            product_type=test_case['product_type'],
            aspect_ratio=test_case['aspect_ratio']
        )
        
        print(f"\n🏷️  ENHANCED ALT TEXT:")
        print(f"   {alt_text}")
        
        print(f"\n📊 DETECTED ELEMENTS:")
        print(f"   Style: {metadata.get('detected_style', 'None detected')}")
        print(f"   Colors: {', '.join(metadata.get('detected_colors', [])) or 'None detected'}")
        print(f"   Mood: {metadata.get('detected_mood', 'None detected')}")
        print(f"   Subjects: {', '.join(metadata.get('detected_subjects', [])) or 'None detected'}")
        
        print(f"\n📝 SEO METADATA:")
        print(f"   Title: {metadata['title']}")
        print(f"   Description: {metadata['description'][:100]}...")
        print(f"   Keywords: {', '.join(metadata['seo_keywords'][:5])}...")
        print(f"   Category Tags: {', '.join(metadata['category_tags'][:3])}...")
        
        if i < len(test_prompts):
            print("\n" + "-" * 80)

async def test_woocommerce_integration():
    """Test WooCommerce integration with enhanced metadata (if credentials available)"""
    
    # Check for WooCommerce credentials
    store_url = os.getenv('WOOCOMMERCE_STORE_URL')
    consumer_key = os.getenv('WOOCOMMERCE_CONSUMER_KEY')
    consumer_secret = os.getenv('WOOCOMMERCE_CONSUMER_SECRET')
    wp_username = os.getenv('WP_USERNAME')
    wp_password = os.getenv('WP_PASSWORD')
    
    if not all([store_url, consumer_key, consumer_secret]):
        print("\n⚠️  WooCommerce credentials not available - skipping integration test")
        return
    
    print("\n" + "="*80)
    print("WOOCOMMERCE ENHANCED METADATA INTEGRATION TEST")
    print("="*80)
    
    try:
        # Initialize WooCommerce service
        wc_service = WooCommerceService(
            store_url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret,
            wp_username=wp_username,
            wp_password=wp_password
        )
        
        # Test connection
        if not wc_service.test_connection():
            print("❌ WooCommerce connection failed")
            return
        
        print("✅ WooCommerce connection successful")
        
        # Test enhanced metadata generation
        test_prompt = "Epic fantasy warrior with magical sword and glowing armor"
        test_user = "MetadataTestUser"
        
        print(f"\n🧪 Testing with prompt: '{test_prompt}'")
        print(f"👤 User: {test_user}")
        
        # Generate enhanced metadata
        metadata = wc_service.metadata_enhancer.generate_image_metadata(
            prompt=test_prompt,
            user_name=test_user,
            product_type="playmat",
            aspect_ratio="16:9"
        )
        
        # Generate enhanced tags
        enhanced_tags = wc_service._generate_enhanced_product_tags(metadata, test_user)
        
        # Generate enhanced product description
        enhanced_description = wc_service._generate_enhanced_product_description(
            prompt=test_prompt,
            user_name=test_user,
            metadata=metadata
        )
        
        print(f"\n📊 ENHANCED METADATA RESULTS:")
        print(f"   Detected Style: {metadata.get('detected_style')}")
        print(f"   Detected Colors: {metadata.get('detected_colors')}")
        print(f"   Detected Mood: {metadata.get('detected_mood')}")
        print(f"   SEO Keywords: {len(metadata.get('seo_keywords', []))} keywords")
        
        print(f"\n🏷️  ENHANCED PRODUCT TAGS ({len(enhanced_tags)} tags):")
        for tag in enhanced_tags[:8]:  # Show first 8 tags
            print(f"   • {tag['name']}")
        
        print(f"\n📝 ENHANCED DESCRIPTION PREVIEW:")
        description_preview = enhanced_description.replace('<h2>', '').replace('</h2>', '').replace('<h3>', '').replace('</h3>', '')
        description_preview = description_preview.replace('<li>', '• ').replace('</li>', '').replace('<ul>', '').replace('</ul>', '')
        description_preview = description_preview.replace('<p>', '').replace('</p>', '\n')
        lines = [line.strip() for line in description_preview.split('\n') if line.strip()]
        for line in lines[:10]:  # Show first 10 meaningful lines
            print(f"   {line}")
        print("   ...")
        
        print(f"\n✨ Enhanced metadata provides:")
        print(f"   • SEO-optimized alt text with accessibility features")
        print(f"   • Intelligent style and content detection")
        print(f"   • Categorized tags based on artistic elements")
        print(f"   • Rich product descriptions with detected metadata")
        print(f"   • Improved search discoverability")
        
    except Exception as e:
        print(f"❌ WooCommerce integration test failed: {e}")

async def demonstrate_comparison():
    """Demonstrate before/after comparison of basic vs enhanced metadata"""
    
    print("\n" + "="*80)
    print("BEFORE vs AFTER: BASIC vs ENHANCED METADATA COMPARISON")
    print("="*80)
    
    test_prompt = "Mystical forest guardian with emerald wings and golden staff"
    test_user = "ComparisonUser"
    
    print(f"🧪 Test Prompt: '{test_prompt}'")
    print(f"👤 User: {test_user}")
    
    print(f"\n📊 BEFORE (Basic Metadata):")
    print(f"   Alt Text: Custom gaming playmat artwork")
    print(f"   Tags: Custom Playmat, Gaming Accessories, Digital Art, Created by {test_user}")
    print(f"   Description: Generic product description with prompt")
    print(f"   SEO Value: Limited")
    
    # Generate enhanced metadata
    enhancer = ImageMetadataEnhancer()
    enhanced_alt = enhancer.generate_enhanced_alt_text(
        prompt=test_prompt,
        product_type="playmat",
        aspect_ratio="16:9",
        user_name=test_user
    )
    
    metadata = enhancer.generate_image_metadata(
        prompt=test_prompt,
        user_name=test_user,
        product_type="playmat",
        aspect_ratio="16:9"
    )
    
    print(f"\n✨ AFTER (Enhanced Metadata):")
    print(f"   Alt Text: {enhanced_alt}")
    print(f"   Detected Elements:")
    print(f"     • Style: {metadata.get('detected_style', 'None')}")
    print(f"     • Colors: {', '.join(metadata.get('detected_colors', []))}")
    print(f"     • Mood: {metadata.get('detected_mood', 'None')}")
    print(f"     • Subjects: {', '.join(metadata.get('detected_subjects', []))}")
    print(f"   SEO Keywords: {len(metadata.get('seo_keywords', []))} optimized keywords")
    print(f"   Category Tags: {len(metadata.get('category_tags', []))} intelligent tags")
    
    print(f"\n📈 IMPROVEMENT METRICS:")
    print(f"   • Alt text length: {len(enhanced_alt)} characters (vs ~25 basic)")
    print(f"   • SEO keywords: {len(metadata.get('seo_keywords', []))} (vs 0 basic)")
    print(f"   • Accessibility: Comprehensive description vs generic")
    print(f"   • Searchability: Style/color/mood based vs basic tags only")
    print(f"   • User experience: Rich metadata vs minimal information")

async def main():
    """Run all metadata enhancement demonstrations"""
    print("🚀 Starting Enhanced Metadata and Alt Text Demonstration")
    
    # Test core metadata enhancer functionality
    await test_metadata_enhancer()
    
    # Demonstrate before/after comparison
    await demonstrate_comparison()
    
    # Test WooCommerce integration if available
    await test_woocommerce_integration()
    
    print("\n" + "="*80)
    print("✅ ENHANCED METADATA DEMONSTRATION COMPLETE")
    print("="*80)
    print("Key Benefits Demonstrated:")
    print("• SEO-optimized alt text with accessibility features")
    print("• Intelligent artistic element detection (style, colors, mood)")
    print("• Categorized product tags based on content analysis")
    print("• Rich product descriptions with metadata insights")
    print("• Enhanced discoverability and user experience")
    print("• Comprehensive metadata for better WooCommerce integration")

if __name__ == "__main__":
    asyncio.run(main())