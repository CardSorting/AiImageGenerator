#!/usr/bin/env python3
"""
Test script to verify OpenAI gpt-image-1 migration
Tests the new OpenAI-based image generation system
"""

import asyncio
import sys
import logging
from config import Config
from utils.image_generator import ImageGenerator

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_openai_image_generator():
    """Test the OpenAI image generator directly"""
    try:
        logger.info("=== Testing OpenAI Image Generator ===")
        
        # Load configuration
        config = Config()
        config.validate()
        
        logger.info(f"Using OpenAI API key: {'*' * 10}...{REDACTED_SECRET[-4:]}")
        
        # Initialize the image generator
        image_generator = ImageGenerator(REDACTED_SECRET)
        logger.info("Image generator initialized with OpenAI gpt-image-1")
        
        # Test connection
        logger.info("Testing OpenAI API connection...")
        connection_ok = await image_generator.test_connection()
        logger.info(f"Connection test result: {connection_ok}")
        
        if not connection_ok:
            logger.error("❌ OpenAI API connection failed")
            return False
        
        # Test image generation
        logger.info("Testing image generation...")
        test_prompt = "A beautiful sunset over mountains"
        
        logger.info(f"Generating image with prompt: '{test_prompt}'")
        result = await image_generator.generate_image(test_prompt, aspect_ratio="16:9")
        
        if result and result.get('image_bytes'):
            image_size = len(result['image_bytes'])
            logger.info(f"✅ Image generated successfully!")
            logger.info(f"Image size: {image_size:,} bytes")
            logger.info(f"Aspect ratio: {result.get('aspect_ratio', 'unknown')}")
            logger.info(f"Model: {result.get('model', 'unknown')}")
            logger.info(f"Size: {result.get('size', 'unknown')}")
            logger.info(f"Quality: {result.get('quality', 'unknown')}")
            return True
        else:
            logger.error("❌ Image generation failed - no image bytes returned")
            return False
            
    except Exception as e:
        logger.error(f"❌ Test failed with error: {e}")
        return False

async def test_image_orchestration_service():
    """Test the image orchestration service with OpenAI"""
    try:
        logger.info("\n=== Testing Image Orchestration Service ===")
        
        # Load configuration
        config = Config()
        
        # Import and initialize the orchestration service
        from services.image_orchestration_service import ImageOrchestrationService
        
        logger.info("Initializing ImageOrchestrationService with OpenAI...")
        orchestrator = ImageOrchestrationService(
            openai_api_key=REDACTED_SECRET,
            fal_api_key=config.fal_api_key
        )
        logger.info("ImageOrchestrationService initialized successfully")
        
        # Test image generation through orchestrator
        logger.info("Testing image generation through orchestrator...")
        test_prompt = "A cozy coffee shop scene"
        
        # Test the create_new_image method
        result = await orchestrator.create_new_image(
            prompt=test_prompt,
            user_id=12345,
            channel_id=67890,
            aspect_ratio="16:9"
        )
        
        if result and len(result) == 3:
            image_bytes, metadata, is_edit = result
            
            if image_bytes and metadata:
                logger.info(f"✅ Orchestration service working!")
                logger.info(f"Image size: {len(image_bytes):,} bytes")
                logger.info(f"Metadata type: {metadata.get('type', 'unknown')}")
                logger.info(f"Aspect ratio: {metadata.get('aspect_ratio', 'unknown')}")
                logger.info(f"Is edit: {is_edit}")
                return True
            else:
                logger.error("❌ Orchestration failed - missing image bytes or metadata")
                return False
        else:
            logger.error("❌ Orchestration failed - invalid return format")
            return False
            
    except Exception as e:
        logger.error(f"❌ Orchestration test failed with error: {e}")
        return False

async def test_aspect_ratio_conversion():
    """Test aspect ratio to pixel dimension conversion"""
    try:
        logger.info("\n=== Testing Aspect Ratio Conversion ===")
        
        config = Config()
        image_generator = ImageGenerator(REDACTED_SECRET)
        
        # Test different aspect ratios
        test_ratios = ["16:9", "1:1", "9:16", "4:3", "3:4"]
        
        for ratio in test_ratios:
            logger.info(f"Testing aspect ratio: {ratio}")
            
            result = await image_generator.generate_image(
                "Simple geometric pattern", 
                aspect_ratio=ratio
            )
            
            if result and result.get('image_bytes'):
                logger.info(f"✅ {ratio} generation successful - size: {result.get('size', 'unknown')}")
            else:
                logger.error(f"❌ {ratio} generation failed")
                return False
        
        logger.info("✅ All aspect ratios working correctly")
        return True
        
    except Exception as e:
        logger.error(f"❌ Aspect ratio test failed: {e}")
        return False

async def main():
    """Run all migration tests"""
    logger.info("🚀 Starting OpenAI gpt-image-1 Migration Tests")
    
    tests = [
        ("OpenAI Image Generator", test_openai_image_generator),
        ("Image Orchestration Service", test_image_orchestration_service),
        ("Aspect Ratio Conversion", test_aspect_ratio_conversion),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*60}")
        logger.info(f"Running: {test_name}")
        logger.info(f"{'='*60}")
        
        try:
            result = await test_func()
            results.append((test_name, result))
            
            if result:
                logger.info(f"✅ {test_name}: PASSED")
            else:
                logger.error(f"❌ {test_name}: FAILED")
                
        except Exception as e:
            logger.error(f"❌ {test_name}: ERROR - {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info(f"\n{'='*60}")
    logger.info("MIGRATION TEST SUMMARY")
    logger.info(f"{'='*60}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! OpenAI migration successful!")
        return True
    else:
        logger.error("💥 Some tests failed. Migration needs attention.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)