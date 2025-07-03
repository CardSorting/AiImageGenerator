#!/usr/bin/env python3
"""
Test script to validate complete Seedream 3 integration with Discord bot
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.seedream_image_generator import SeedreamImageGenerator
from services.image_generation_service import ImageGenerationService
from services.image_orchestration_service import ImageOrchestrationService
from config import Config

async def test_seedream_integration():
    """Test complete Seedream 3 integration pipeline"""
    print("Testing complete Seedream 3 integration...")
    
    # Initialize configuration
    config = Config()
    config.validate()
    
    # Test 1: Direct Seedream generator
    print("\n1. Testing SeedreamImageGenerator...")
    generator = SeedreamImageGenerator(config.replicate_api_token)
    
    result = await generator.generate_image("a red apple on white background", "1:1")
    if result and 'image_bytes' in result:
        print(f"✓ Direct generator working - {len(result['image_bytes'])} bytes")
    else:
        print("✗ Direct generator failed")
        if result:
            print(f"Result: {result}")
    
    # Test 2: Image Generation Service
    print("\n2. Testing ImageGenerationService...")
    gen_service = ImageGenerationService(config.replicate_api_token)
    
    result = await gen_service.generate_new_image("a blue butterfly", "16:9")
    if result and 'image_bytes' in result:
        print(f"✓ Generation service working - {len(result['image_bytes'])} bytes")
    elif result and 'error' in result:
        print(f"✗ Generation service returned error: {result['error']}")
        print(f"Message: {result.get('message', 'No message')}")
    else:
        print("✗ Generation service failed")
    
    # Test 3: Error handling
    print("\n3. Testing error handling...")
    # Test with invalid parameters to trigger error handling
    result = await gen_service.generate_new_image("", "invalid_ratio")
    if result and 'error' in result:
        print(f"✓ Error handling working - Error: {result['error']}")
    else:
        print("✗ Error handling not working as expected")
    
    print("\nIntegration test completed!")

if __name__ == "__main__":
    asyncio.run(test_seedream_integration())