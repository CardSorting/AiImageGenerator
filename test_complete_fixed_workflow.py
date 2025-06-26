"""
Test complete workflow with SKU fix to verify product upload works
"""
import asyncio
import logging
from services.woocommerce_service_v2 import WooCommerceService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image() -> bytes:
    """Create a minimal test PNG image"""
    from io import BytesIO
    from PIL import Image
    
    # Create a simple 100x100 red image
    img = Image.new('RGB', (100, 100), color='red')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()

async def test_complete_workflow_with_sku_fix():
    """Test complete workflow with new SKU generation"""
    print("Testing Complete Workflow with SKU Fix")
    print("=" * 40)
    
    try:
        # Initialize WooCommerce service
        woocommerce_service = WooCommerceService()
        print("✓ WooCommerce service initialized")
        
        # Test WooCommerce connection
        if not woocommerce_service.test_connection():
            print("✗ WooCommerce connection failed")
            return False
        
        print("✓ WooCommerce connection successful")
        
        # Create test image data
        image_data = create_test_image()
        print("✓ Test image created")
        
        # Enhanced metadata for testing
        enhanced_metadata = {
            "detected_style": "digital art",
            "dominant_colors": ["red", "crimson"],
            "detected_mood": "bold",
            "detected_subjects": ["abstract", "geometric"],
            "seo_keywords": ["art", "design", "red"],
            "category_tags": ["modern", "abstract"]
        }
        
        # Sync image with new SKU generation
        print("\nTesting image sync with fixed SKU generation...")
        success = await woocommerce_service.sync_image(
            user_id=999999,
            user_name="SKU Test User",
            prompt="test sku fix red abstract",
            image_data=image_data,
            enhanced_metadata=enhanced_metadata,
            product_type="playmat",
            aspect_ratio="16:9"
        )
        
        if success:
            print("✓ Image sync successful with new SKU generation")
            print("✓ No duplicate SKU errors occurred")
            return True
        else:
            print("✗ Image sync failed")
            return False
            
    except Exception as e:
        logger.error(f"Workflow test failed: {e}")
        print(f"✗ Test failed with error: {e}")
        return False

def test_sku_generation_integration():
    """Test SKU generation in product factories"""
    print("\nTesting SKU Generation Integration")
    print("=" * 35)
    
    try:
        from services.woocommerce.product_types.playmat_factory import PlaymatFactory
        
        factory = PlaymatFactory()
        print("✓ Playmat factory initialized")
        
        # Generate multiple SKUs to test uniqueness
        test_users = ["SKU Test User", "Another User", "Test@User!"]
        generated_skus = []
        
        for user in test_users:
            sku = factory.generate_sku(user)
            generated_skus.append(sku)
            print(f"✓ Generated SKU for '{user}': {sku}")
        
        # Check all SKUs are unique
        if len(generated_skus) == len(set(generated_skus)):
            print("✓ All SKUs are unique")
            return True
        else:
            print("✗ Duplicate SKUs found")
            return False
            
    except Exception as e:
        print(f"✗ SKU integration test failed: {e}")
        return False

async def main():
    """Run all workflow tests"""
    print("Complete Workflow Test with SKU Fix")
    print("=" * 36)
    
    # Test 1: SKU generation integration
    test1_result = test_sku_generation_integration()
    
    # Test 2: Complete workflow test
    test2_result = await test_complete_workflow_with_sku_fix()
    
    print("\n" + "=" * 36)
    print("TEST RESULTS")
    print("=" * 36)
    
    results = [
        ("SKU Generation Integration", test1_result),
        ("Complete Workflow with SKU Fix", test2_result)
    ]
    
    passed = 0
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:30} {status}")
        if result:
            passed += 1
    
    print(f"\nWorkflow Test: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 Complete workflow is now working!")
        print("The SKU fix has resolved the duplicate SKU errors.")
        print("Product uploads should now succeed without issues.")
    else:
        print("\n⚠ Some workflow tests failed.")
        if not test2_result:
            print("Check WooCommerce credentials and connectivity.")

if __name__ == "__main__":
    asyncio.run(main())