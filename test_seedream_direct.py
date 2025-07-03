#!/usr/bin/env python3
"""
Direct test of Seedream 3 integration to verify binary data handling
"""
import asyncio
import os
from utils.seedream_image_generator import SeedreamImageGenerator

async def test_seedream_direct():
    """Test Seedream 3 direct integration"""
    print("Testing Seedream 3 direct integration...")
    
    # Get API key
    api_key = os.getenv('REPLICATE_API_TOKEN')
    if not api_key:
        print("Error: REPLICATE_API_TOKEN not found")
        return False
    
    # Initialize generator
    generator = SeedreamImageGenerator(api_key)
    
    # Simple test prompt
    prompt = "a red apple on a white background"
    
    print(f"Generating image with prompt: {prompt}")
    
    try:
        result = await generator.generate_image(prompt, "1:1")
        
        print(f"Raw result: {result}")
        print(f"Result type: {type(result)}")
        
        if result and result.get('image_bytes'):
            image_bytes = result['image_bytes']
            print(f"✓ Success! Generated image: {len(image_bytes)} bytes")
            print(f"  Metadata: {result.get('revised_prompt', 'N/A')}")
            print(f"  Aspect ratio: {result.get('aspect_ratio', 'N/A')}")
            print(f"  Model: {result.get('model', 'N/A')}")
            return True
        else:
            print("✗ Failed: No image data returned")
            if result:
                print(f"  Result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_seedream_direct())