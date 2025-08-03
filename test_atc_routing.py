#!/usr/bin/env python3
"""
Test script to verify ATC routing fix
Tests that Artist Trading Cards are properly routed and don't default to playmat
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.woocommerce.extensible_product_factory import ExtensibleProductFactory
from services.seo_queue_manager import SEOQueueManager

def test_aspect_ratio_mappings():
    """Test that aspect ratios correctly map to product types"""
    factory = ExtensibleProductFactory()
    
    # Test cases: aspect_ratio -> expected_product_type
    test_cases = [
        ("9:16", "atc"),        # Portrait - should map to ATC
        ("3:4", "atc"),         # Portrait variation - should map to ATC  
        ("16:9", "playmat"),    # Landscape - should map to playmat
        ("1:1", "shirt"),       # Square - should map to shirt (not playmat!)
        ("4:3", "notebook"),    # Classic - should map to notebook
    ]
    
    print("Testing ExtensibleProductFactory aspect ratio mappings:")
    all_passed = True
    
    for aspect_ratio, expected_type in test_cases:
        try:
            actual_type = factory.determine_product_type(aspect_ratio)
            if actual_type == expected_type:
                print(f"✅ {aspect_ratio} -> {actual_type} (correct)")
            else:
                print(f"❌ {aspect_ratio} -> {actual_type}, expected {expected_type}")
                all_passed = False
        except Exception as e:
            print(f"❌ {aspect_ratio} -> ERROR: {e}")
            all_passed = False
    
    return all_passed

def test_seo_queue_manager_mappings():
    """Test that SEO queue manager has consistent mappings"""
    seo_manager = SEOQueueManager()
    
    test_cases = [
        ("9:16", "atc"),        # Portrait - should map to ATC
        ("3:4", "atc"),         # Portrait variation - should map to ATC
        ("16:9", "playmat"),    # Landscape - should map to playmat
        ("1:1", "shirt"),       # Square - should map to shirt (not playmat!)
        ("4:3", "notebook"),    # Classic - should map to notebook
    ]
    
    print("\nTesting SEOQueueManager aspect ratio mappings:")
    all_passed = True
    
    for aspect_ratio, expected_type in test_cases:
        try:
            actual_type = seo_manager._determine_product_type(aspect_ratio)
            if actual_type == expected_type:
                print(f"✅ {aspect_ratio} -> {actual_type} (correct)")
            else:
                print(f"❌ {aspect_ratio} -> {actual_type}, expected {expected_type}")
                all_passed = False
        except Exception as e:
            print(f"❌ {aspect_ratio} -> ERROR: {e}")
            all_passed = False
    
    return all_passed

def test_atc_factory_configuration():
    """Test that ATC factory is properly configured"""
    factory = ExtensibleProductFactory()
    
    print("\nTesting ATC factory configuration:")
    
    # Test that ATC factory exists
    if "atc" in factory._product_factories:
        atc_factory = factory._product_factories["atc"]
        config = atc_factory.product_configuration
        
        print(f"✅ ATC factory registered")
        print(f"✅ ATC category: {config.category}")
        print(f"✅ ATC price: ${config.price}")
        print(f"✅ ATC SKU prefix: {config.sku_prefix}")
        
        # Verify it's not using playmat category
        if config.category != "Gaming Playmats":
            print(f"✅ ATC uses correct category (not playmat category)")
            return True
        else:
            print(f"❌ ATC is using playmat category: {config.category}")
            return False
    else:
        print(f"❌ ATC factory not registered")
        return False

def test_button_mappings():
    """Test that ATC can be triggered from button interactions"""
    factory = ExtensibleProductFactory()
    
    print("\nTesting ATC button mappings:")
    
    button_tests = [
        ("atc", "atc"),
        ("trading_card", "atc"),
        ("card", "atc")
    ]
    
    all_passed = True
    for button_category, expected_type in button_tests:
        result = factory.map_button_category_to_product_type(button_category)
        if result == expected_type:
            print(f"✅ Button '{button_category}' -> {result}")
        else:
            print(f"❌ Button '{button_category}' -> {result}, expected {expected_type}")
            all_passed = False
    
    return all_passed

if __name__ == "__main__":
    print("🧪 Testing ATC Routing Fix")
    print("=" * 50)
    
    test1 = test_aspect_ratio_mappings()
    test2 = test_seo_queue_manager_mappings() 
    test3 = test_atc_factory_configuration()
    test4 = test_button_mappings()
    
    print("\n" + "=" * 50)
    if all([test1, test2, test3, test4]):
        print("🎉 All tests PASSED! ATC routing should work correctly now.")
        print("\nKey improvements:")
        print("• Portrait images (9:16, 3:4) now route to ATC")
        print("• Square images (1:1) now route to shirt instead of playmat")
        print("• SEO queue manager mappings are consistent with product factory")
        print("• ATC can be triggered via button interactions")
        print("• ATC factory uses 'Collectible Trading Cards' category")
    else:
        print("❌ Some tests FAILED! Check the output above for details.")
        sys.exit(1)