"""
Test SKU generation fix to prevent duplicate SKU errors
"""
import time
from services.woocommerce.product_types.playmat_factory import PlaymatFactory

def test_sku_uniqueness():
    """Test that SKUs are unique even for same user"""
    print("Testing SKU Uniqueness Fix")
    print("=" * 28)
    
    # Create factory
    factory = PlaymatFactory()
    
    # Generate multiple SKUs for same user
    skus = []
    user_name = "Bozo Egg"
    
    for i in range(5):
        sku = factory.generate_sku(user_name)
        skus.append(sku)
        print(f"Generated SKU {i+1}: {sku}")
        time.sleep(0.001)  # Small delay to ensure timestamp difference
    
    # Check uniqueness
    unique_skus = set(skus)
    print(f"\nTotal SKUs generated: {len(skus)}")
    print(f"Unique SKUs: {len(unique_skus)}")
    
    if len(skus) == len(unique_skus):
        print("✓ SUCCESS: All SKUs are unique!")
        return True
    else:
        print("✗ FAILURE: Duplicate SKUs found!")
        duplicates = [sku for sku in skus if skus.count(sku) > 1]
        print(f"Duplicates: {set(duplicates)}")
        return False

def test_sku_format():
    """Test SKU format is correct"""
    print("\nTesting SKU Format")
    print("=" * 18)
    
    factory = PlaymatFactory()
    
    # Test with different usernames
    test_cases = [
        ("Bozo Egg", "BOZOEGG"),
        ("user123", "USER123"),
        ("test@user!#", "TESTUSER"),
        ("a" * 15, "A" * 10)  # Test truncation
    ]
    
    for original, expected_clean in test_cases:
        sku = factory.generate_sku(original)
        print(f"User: '{original}' -> SKU: {sku}")
        
        # Check format: PLM_CLEANNAME_TIMESTAMP
        parts = sku.split('_')
        if len(parts) == 3 and parts[0] == "PLM" and parts[1] == expected_clean:
            print(f"  ✓ Format correct")
        else:
            print(f"  ✗ Format incorrect, expected PLM_{expected_clean}_XXXXXX")
            return False
    
    return True

def main():
    """Run all SKU tests"""
    print("SKU Generation Fix Validation")
    print("=" * 30)
    
    test1 = test_sku_uniqueness()
    test2 = test_sku_format()
    
    print("\n" + "=" * 30)
    print("TEST RESULTS")
    print("=" * 30)
    
    results = [
        ("SKU Uniqueness", test1),
        ("SKU Format", test2)
    ]
    
    passed = 0
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:15} {status}")
        if result:
            passed += 1
    
    print(f"\nSKU Fix: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 SKU generation fix is working correctly!")
        print("No more duplicate SKU errors should occur.")
    else:
        print("\n⚠ Some SKU tests failed.")

if __name__ == "__main__":
    main()