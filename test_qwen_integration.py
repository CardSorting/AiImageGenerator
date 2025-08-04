#!/usr/bin/env python3
"""
Test script for qwen/qwen-image integration
Tests the new image generation functionality
"""

import asyncio
import logging
import os
from config import Config
from utils.image_generator import ImageGenerator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_qwen_image_generation():
    """Test qwen/qwen-image image generation"""
    try:
        # Load configuration
        config = Config()
        
        if not config.replicate_api_token:
            logger.error("REPLICATE_API_TOKEN environment variable not set")
            return False
            
        # Initialize image generator
        image_generator = ImageGenerator(config.replicate_api_token)
        
        # Test connection
        logger.info("Testing API connection...")
        connection_test = await image_generator.test_connection()
        if not connection_test:
            logger.error("API connection test failed")
            return False
        logger.info("✅ API connection test successful")
        
        # Test image generation with the bookstore example
        test_prompt = 'Bookstore window display. A sign displays "New Arrivals This Week". Below, a shelf tag with the text "Best-Selling Novels Here". To the side, a colorful poster advertises "Author Meet And Greet on Saturday" with a central portrait of the author. There are four books on the bookshelf, namely "The light between worlds" "When stars are scattered" "The slient patient" "The night circus"'
        
        logger.info("Generating test image...")
        logger.info(f"Prompt: {test_prompt[:100]}...")
        
        result = await image_generator.generate_image(test_prompt, "16:9")
        
        if result and isinstance(result, dict) and 'image_bytes' in result:
            logger.info(f"✅ Image generated successfully!")
            logger.info(f"Image size: {len(result['image_bytes'])} bytes")
            logger.info(f"Model: {result.get('model', 'unknown')}")
            logger.info(f"Aspect ratio: {result.get('aspect_ratio', 'unknown')}")
            
            # Save test image
            test_filename = "test_qwen_output.webp"
            with open(test_filename, "wb") as f:
                f.write(result['image_bytes'])
            logger.info(f"✅ Test image saved as {test_filename}")
            
            return True
        elif result and isinstance(result, dict) and 'error' in result:
            logger.error(f"❌ Image generation failed with error: {result.get('error')}")
            logger.error(f"Error message: {result.get('message', 'Unknown error')}")
            return False
        else:
            logger.error("❌ Image generation returned unexpected result")
            return False
            
    except Exception as e:
        logger.error(f"❌ Test failed with exception: {e}")
        return False

async def main():
    """Main test function"""
    logger.info("🧪 Starting qwen/qwen-image integration test...")
    
    success = await test_qwen_image_generation()
    
    if success:
        logger.info("🎉 All tests passed!")
    else:
        logger.error("💥 Tests failed!")
        
    return success

if __name__ == "__main__":
    asyncio.run(main())