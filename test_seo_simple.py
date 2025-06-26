#!/usr/bin/env python3
"""
Simple test to verify SEO optimization is working correctly
"""
from services.woocommerce.product_types.playmat_factory import PlaymatFactory
from services.woocommerce.product_types.shirt_factory import ShirtFactory
from services.woocommerce.product_types.mug_factory import MugFactory

def test_seo_optimization():
    """Test that product factories are using SEO-optimized titles"""
    
    print("Testing SEO-optimized product factories...")
    
    # Test data
    test_prompt = "fantasy dragon castle"
    test_metadata = {
        'detected_style': 'Fantasy Art',
        'dominant_colors': ['red', 'gold', 'black'],
        'mood': 'epic and majestic'
    }
    
    factories = [
        ("Playmat", PlaymatFactory()),
        ("Shirt", ShirtFactory()),
        ("Mug", MugFactory())
    ]
    
    for name, factory in factories:
        try:
            product_data = factory.create_product_data(
                prompt=test_prompt,
                user_name='TestUser',
                user_id=12345,
                description='Test description',
                tags=[{'name': 'Test'}],
                enhanced_metadata=test_metadata
            )
            
            title = product_data.get('name', 'No title')
            category = product_data.get('categories', [{}])[0].get('name', 'No category')
            price = product_data.get('regular_price', 'No price')
            
            print(f"{name}:")
            print(f"  Title: {title}")
            print(f"  Category: {category}")
            print(f"  Price: ${price}")
            
            # Verify no prompt text in title
            if test_prompt.lower() in title.lower():
                print(f"  ❌ FAIL: Prompt text found in title")
            else:
                print(f"  ✅ PASS: No prompt text in title")
            
            print()
            
        except Exception as e:
            print(f"{name}: ❌ FAIL - {e}")
            print()
    
    print("SEO optimization test completed!")

if __name__ == "__main__":
    test_seo_optimization()