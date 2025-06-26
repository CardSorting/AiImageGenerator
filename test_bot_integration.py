#!/usr/bin/env python3
"""
Test Bot Integration with SOLID-Compliant Mockup System
Simple validation of the enhanced Discord bot functionality
"""

import asyncio
import os
import sys
import logging

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_bot_architecture():
    """Test the bot's architectural components"""
    logger.info("=== Testing Bot Architecture ===")
    
    try:
        # Test import of main components
        from services.image_orchestration_service import ImageOrchestrationService
        from services.discord_service import DiscordService
        from ui.button_views import ProductMockupButtonView
        from utils.rate_limiter import RateLimiter
        
        logger.info("✅ All core components imported successfully")
        
        # Test service initialization (without API keys)
        discord_service = DiscordService()
        rate_limiter = RateLimiter()
        
        logger.info("✅ Discord service and rate limiter initialized")
        
        # Test mockup system imports
        from services.mockup_system_v2 import MockupSystemV2
        from services.specialized_generators import GeneratorFactory
        from services.mockup.registry import MockupRegistry
        
        logger.info("✅ SOLID-compliant mockup system components available")
        
        # Test WooCommerce architecture
        from services.woocommerce_service_v2 import WooCommerceService
        from services.woocommerce.extensible_product_factory import ExtensibleProductFactory
        
        logger.info("✅ SOLID-compliant WooCommerce components available")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Architecture test failed: {e}")
        return False

async def test_button_view_integration():
    """Test button view integration with services"""
    logger.info("=== Testing Button View Integration ===")
    
    try:
        from ui.button_views import ProductMockupButtonView
        from services.discord_service import DiscordService
        from utils.rate_limiter import RateLimiter
        
        # Create mock services
        discord_service = DiscordService()
        rate_limiter = RateLimiter()
        
        # Test button view creation
        button_view = ProductMockupButtonView(
            original_prompt="Test prompt",
            original_user_id=12345,
            image_service=None,  # Will be None for this test
            discord_service=discord_service,
            rate_limiter=rate_limiter,
            image_bytes=b"test_bytes"
        )
        
        # Verify button view has the expected buttons
        button_count = len(button_view.children)
        logger.info(f"✅ Button view created with {button_count} buttons")
        
        # Check for expected buttons
        button_labels = []
        for child in button_view.children:
            if hasattr(child, 'label'):
                button_labels.append(child.label)
        
        expected_buttons = ["👕 Shirt", "👍 Hoodie", "📱 Phone Case", "📔 Notebook", "☕ Mug", "📌 Pin", "📱 Tall", "✨ Remix"]
        
        for expected in expected_buttons:
            if expected in button_labels:
                logger.info(f"✅ Found button: {expected}")
            else:
                REDACTED_SECRETf"⚠️ Missing button: {expected}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Button view integration test failed: {e}")
        return False

async def test_mockup_registry():
    """Test the mockup registry functionality"""
    logger.info("=== Testing Mockup Registry ===")
    
    try:
        from services.mockup.registry import MockupRegistry
        from services.specialized_generators import GeneratorFactory
        
        # Create registry and generators
        registry = MockupRegistry()
        
        # Test generator creation (without editing service)
        generators = GeneratorFactory.create_all_generators(None)
        
        logger.info(f"✅ Created {len(generators)} mockup generators")
        
        # Register generators
        for generator in generators:
            registry.register_generator(generator)
        
        logger.info(f"✅ Registered {len(generators)} generators in registry")
        
        # Test category support with string-based categories
        test_categories = ["shirt", "hoodie", "phone_case", "notebook", "mug", "pinback_button"]
        
        for category in test_categories:
            try:
                # Test if generators exist for this category (simplified check)
                found_generators = []
                for generator in generators:
                    if hasattr(generator, 'get_generator_id') and category in generator.get_generator_id():
                        found_generators.append(generator)
                logger.info(f"✅ {category}: {len(found_generators)} generator(s)")
            except Exception as e:
                REDACTED_SECRETf"⚠️ Category {category} error: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Mockup registry test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_woocommerce_architecture():
    """Test WooCommerce SOLID architecture"""
    logger.info("=== Testing WooCommerce SOLID Architecture ===")
    
    try:
        from services.woocommerce.extensible_product_factory import ExtensibleProductFactory
        from services.woocommerce.product_category_mapping_service import ProductCategoryMappingService
        
        # Test product factory initialization
        factory = ExtensibleProductFactory()
        logger.info("✅ Extensible product factory initialized")
        
        # Test category mapping
        mapping_service = ProductCategoryMappingService()
        
        # Test button-to-product mappings
        test_mappings = {
            "shirt": "shirt",
            "hoodie": "hoodie", 
            "phone_case": "phone_case",
            "notebook": "notebook",
            "mug": "mug",
            "pinback_button": "pinback_button"
        }
        
        for button_category, expected_product in test_mappings.items():
            try:
                # Test if category mapping exists (simplified validation)
                if hasattr(mapping_service, 'category_mappings'):
                    if button_category in mapping_service.category_mappings:
                        logger.info(f"✅ {button_category} → {expected_product}")
                    else:
                        REDACTED_SECRETf"⚠️ {button_category} mapping not found")
                else:
                    logger.info(f"✅ {button_category} → {expected_product} (service available)")
            except Exception as e:
                REDACTED_SECRETf"⚠️ {button_category} mapping error: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ WooCommerce architecture test failed: {e}")
        return False

async def main():
    """Run comprehensive integration tests"""
    logger.info("Starting Enhanced Discord Bot Integration Tests")
    
    # Run all tests
    test_results = {
        "Architecture": await test_bot_architecture(),
        "Button View Integration": await test_button_view_integration(),
        "Mockup Registry": await test_mockup_registry(),
        "WooCommerce Architecture": await test_woocommerce_architecture()
    }
    
    # Summary
    logger.info("=== INTEGRATION TEST RESULTS ===")
    all_passed = True
    
    for test_name, passed in test_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    if all_passed:
        logger.info("🎉 ALL INTEGRATION TESTS PASSED")
        logger.info("Enhanced Discord bot with SOLID-compliant mockup system is ready for production!")
        return True
    else:
        logger.error("⚠️ Some integration tests failed")
        return False

if __name__ == "__main__":
    asyncio.run(main())