"""
Test script to verify the duplication fix for AI title generation
Tests the specific case where "Premium Gaming Playmat – Ultimate Primal Wilderness Playmat" was generated
"""
import os
from services.woocommerce.intelligent_title_service import IntelligentTitleService

def test_title_duplication_fix():
    """Test that product type duplication is fixed"""
    
    # Test the specific prompt that caused duplication
    test_prompt = "A nature fantasy illustration in Rebecca Guay's style, Garruk Wildspeaker, rugged beast master with tribal tattoos, surrounded by forest creatures, dense woodland background, earthy green and brown tones, primal wilderness aesthetic"
    
    # Test different product types
    test_cases = [
        ('playmat', 'Premium Gaming Playmat'),
        ('mug', 'Premium Custom Art Mug'),
        ('hoodie', 'Premium Custom Art Hoodie'),
        ('shirt', 'Premium Custom Art Shirt'),
    ]
    
    print("=== TITLE DUPLICATION FIX TEST ===")
    print(f"Original Prompt: {test_prompt}")
    print("─" * 80)
    
    for product_type, base_name in test_cases:
        print(f"\n🏭 TESTING {product_type.upper()}")
        print("=" * 60)
        
        # Initialize the title service
        title_service = IntelligentTitleService()
        
        # Generate title
        title = title_service.generate_sophisticated_title(
            product_type=product_type,
            base_name=base_name,
            original_prompt=test_prompt
        )
        
        print(f"✨ Generated Title: {title}")
        
        # Check for duplications
        title_lower = title.lower()
        has_duplication = False
        
        # Check for product type duplications
        if product_type in title_lower:
            words = title_lower.split()
            product_type_count = words.count(product_type)
            if product_type_count > 1:
                has_duplication = True
                print(f"❌ DUPLICATION DETECTED: '{product_type}' appears {product_type_count} times")
        
        # Check for other product types
        product_types = ['playmat', 'mug', 'hoodie', 'shirt', 'phone case', 'notebook', 'pin', 'sweatshirt']
        for pt in product_types:
            if pt in title_lower:
                print(f"⚠️  WARNING: Contains product type '{pt}' in description")
        
        if not has_duplication:
            print("✅ GOOD: No product type duplication detected")
        
        print(f"🔍 Length: {len(title)} characters")

def test_validation_function():
    """Test the validation function directly"""
    print("\n=== VALIDATION FUNCTION TEST ===")
    
    title_service = IntelligentTitleService()
    
    test_cases = [
        ("Ultimate Primal Wilderness Playmat", "Should be rejected for containing 'playmat'"),
        ("Amazing Fantasy Warrior Mug", "Should be rejected for containing 'mug'"),
        ("Ultimate Primal Wilderness Fantasy", "Should be accepted - no product type"),
        ("Epic Divine Warrior Fantasy", "Should be accepted - no product type"),
        ("Stunning Kawaii Anime Character", "Should be accepted - no product type"),
    ]
    
    for test_rewrite, description in test_cases:
        result = title_service._validate_prompt_rewrite(test_rewrite, "test prompt")
        status = "✅ PASSED" if result else "❌ REJECTED"
        print(f"{status}: '{test_rewrite}' - {description}")

if __name__ == "__main__":
    test_title_duplication_fix()
    test_validation_function()