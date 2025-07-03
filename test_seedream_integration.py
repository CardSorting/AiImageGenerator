#!/usr/bin/env python3
"""
Test Seedream 3 image generation integration
"""
import asyncio
import os
import sys
from utils.seedream_image_generator import SeedreamImageGenerator
from config import Config

async def test_seedream_integration():
    """Test the Seedream 3 image generation"""
    print("Testing Seedream 3 integration...")
    
    # Initialize configuration
    config = Config()
    try:
        config.validate()
        print("✅ Configuration validation passed")
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False
    
    # Initialize Seedream generator
    try:
        generator = SeedreamImageGenerator(config.replicate_api_token)
        print("✅ Seedream generator initialized")
    except Exception as e:
        print(f"❌ Generator initialization error: {e}")
        return False
    
    # Test connection
    try:
        connection_ok = await generator.test_connection()
        if connection_ok:
            print("✅ Replicate API connection successful")
        else:
            print("❌ Replicate API connection failed")
            return False
    except Exception as e:
        print(f"❌ Connection test error: {e}")
        return False
    
    # Test image generation
    try:
        print("🎨 Testing image generation...")
        result = await generator.generate_image(
            prompt="A beautiful sunset over mountains",
            aspect_ratio="16:9"
        )
        
        if result and result.get('image_data'):
            print(f"✅ Image generated successfully!")
            print(f"   - Size: {len(result['image_data'])} bytes")
            print(f"   - Aspect ratio: {result.get('aspect_ratio')}")
            print(f"   - Metadata: {result.get('metadata', {})}")
            return True
        else:
            print("❌ Image generation failed - no image data returned")
            return False
            
    except Exception as e:
        print(f"❌ Image generation error: {e}")
        return False

def main():
    """Main test function"""
    try:
        success = asyncio.run(test_seedream_integration())
        if success:
            print("\n🎉 All tests passed! Seedream 3 integration is working correctly.")
            sys.exit(0)
        else:
            print("\n❌ Tests failed. Please check the errors above.")
            sys.exit(1)
    except Exception as e:
        print(f"Test execution error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()