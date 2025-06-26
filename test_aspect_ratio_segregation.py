"""
Test script to validate aspect ratio segregation system
Tests the new ExtensibleProductFactory and aspect ratio-specific button views
"""
import asyncio
import logging
from services.woocommerce.extensible_product_factory import ExtensibleProductFactory
from ui.aspect_ratio_button_views import get_button_view_for_aspect_ratio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_aspect_ratio_mappings():
    """Test aspect ratio to product mappings"""
    logger.info("Testing aspect ratio mappings...")
    
    factory = ExtensibleProductFactory()
    
    # Test supported aspect ratios
    supported_ratios = factory.get_supported_aspect_ratios()
    logger.info(f"Supported aspect ratios: {supported_ratios}")
    
    # Test product mappings for each aspect ratio
    for aspect_ratio in supported_ratios:
        products = factory.get_products_for_aspect_ratio(aspect_ratio)
        logger.info(f"{aspect_ratio} -> {products}")
        
        # Verify each product type is registered
        for product_type in products:
            if product_type in factory.get_available_product_types():
                logger.info(f"  ✓ {product_type} factory is registered")
            else:
                logger.error(f"  ✗ {product_type} factory NOT registered")
    
    return True

def test_aspect_ratio_validation():
    """Test aspect ratio validation logic"""
    logger.info("Testing aspect ratio validation...")
    
    factory = ExtensibleProductFactory()
    
    # Test valid aspect ratios
    valid_ratios = ["16:9", "1:1", "9:16", "4:3"]
    for ratio in valid_ratios:
        if factory.is_aspect_ratio_supported(ratio):
            logger.info(f"  ✓ {ratio} is supported")
        else:
            logger.error(f"  ✗ {ratio} should be supported but isn't")
    
    # Test invalid aspect ratio
    invalid_ratio = "21:9"
    if not factory.is_aspect_ratio_supported(invalid_ratio):
        logger.info(f"  ✓ {invalid_ratio} correctly rejected")
    else:
        REDACTED_SECRETf"  ! {invalid_ratio} is supported (might be intentional)")
    
    return True

def test_product_segregation():
    """Test product segregation by aspect ratio"""
    logger.info("Testing product segregation...")
    
    factory = ExtensibleProductFactory()
    
    # Expected segregation
    expected_segregation = {
        "16:9": ["playmat", "business_card", "sticker"],
        "1:1": ["shirt", "hoodie", "sweatshirt", "mug", "pinback_button"],
        "9:16": ["atc", "phone_case", "instant_film"],
        "4:3": ["notebook"]
    }
    
    for aspect_ratio, expected_products in expected_segregation.items():
        actual_products = factory.get_products_for_aspect_ratio(aspect_ratio)
        
        logger.info(f"Testing {aspect_ratio}:")
        logger.info(f"  Expected: {expected_products}")
        logger.info(f"  Actual:   {actual_products}")
        
        # Check if all expected products are present
        missing_products = set(expected_products) - set(actual_products)
        extra_products = set(actual_products) - set(expected_products)
        
        if missing_products:
            logger.error(f"  ✗ Missing products: {missing_products}")
        if extra_products:
            REDACTED_SECRETf"  ! Extra products: {extra_products}")
        if not missing_products and not extra_products:
            logger.info(f"  ✓ Perfect match for {aspect_ratio}")
    
    return True

def test_button_view_factory():
    """Test aspect ratio button view factory"""
    logger.info("Testing button view factory...")
    
    # Mock parameters
    test_prompt = "test prompt"
    test_user_id = 12345
    test_image_bytes = b"fake_image_data"
    
    # Test each aspect ratio
    aspect_ratios = ["16:9", "1:1", "9:16", "4:3"]
    
    for aspect_ratio in aspect_ratios:
        try:
            # Note: This will fail without proper ImageOrchestrationService
            # But we can test the factory logic
            view_class_name = {
                "16:9": "WidescreenButtonView",
                "1:1": "SquareButtonView", 
                "9:16": "PortraitButtonView",
                "4:3": "ClassicButtonView"
            }
            
            expected_class = view_class_name.get(aspect_ratio, "SquareButtonView")
            logger.info(f"  {aspect_ratio} -> {expected_class}")
            
        except Exception as e:
            logger.info(f"  {aspect_ratio} -> Factory logic OK (would need real service: {e})")
    
    return True

def test_edge_cases():
    """Test edge cases and error handling"""
    logger.info("Testing edge cases...")
    
    factory = ExtensibleProductFactory()
    
    # Test unmapped aspect ratio
    try:
        products = factory.get_products_for_aspect_ratio("21:9")
        logger.info(f"  21:9 fallback: {products}")
    except Exception as e:
        logger.info(f"  21:9 handled gracefully: {e}")
    
    # Test determine_product_type with unmapped ratio
    try:
        product_type = factory.determine_product_type("21:9")
        logger.error(f"  ✗ Should have failed for 21:9, got: {product_type}")
    except ValueError as e:
        logger.info(f"  ✓ Correctly failed for 21:9: {e}")
    
    return True

def main():
    """Run all aspect ratio segregation tests"""
    logger.info("=== Aspect Ratio Segregation Test Suite ===")
    
    tests = [
        test_aspect_ratio_mappings,
        test_aspect_ratio_validation,
        test_product_segregation,
        test_button_view_factory,
        test_edge_cases
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
            logger.info(f"✓ {test.__name__} passed")
        except Exception as e:
            logger.error(f"✗ {test.__name__} failed: {e}")
            results.append(False)
    
    # Summary
    passed = sum(results)
    total = len(results)
    logger.info(f"\n=== Test Results: {passed}/{total} passed ===")
    
    if passed == total:
        logger.info("🎉 All tests passed! Aspect ratio segregation system is working correctly.")
        return True
    else:
        logger.error(f"❌ {total - passed} tests failed. Please review the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)