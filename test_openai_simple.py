#!/usr/bin/env python3
"""
Simple test to verify OpenAI API connection
"""

import asyncio
import logging
from config import Config
from utils.openai_image_generator import OpenAIImageGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_openai_api():
    try:
        config = Config()
        logger.info(f"Testing OpenAI API with key: ...{REDACTED_SECRET[-4:]}")
        
        generator = OpenAIImageGenerator(REDACTED_SECRET)
        
        # Generate a simple image
        result = await generator.generate_image("red circle", "1:1")
        
        if result and result.get('image_bytes'):
            logger.info(f"✅ Success! Generated {len(result['image_bytes'])} bytes")
            return True
        else:
            logger.error("❌ Failed to generate image")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_openai_api())
    print("SUCCESS" if success else "FAILED")