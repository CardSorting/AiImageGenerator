"""
Test script to validate the new product factories
Tests Magnet, Poster, Tote Bag, and Coasters factories
"""
import logging
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.abspath('.'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_new_factories():
    """Test all new product factories"""
    logger.info("=== Testing New Product Factories ===")
    
    try:
        # Import new factories
        from services.woocommerce.product_types.magnet_factory import MagnetFactory
        from services.woocommerce.product_types.poster_factory import PosterFactory
        from services.woocommerce.product_types.tote_bag_factory import ToteBagFactory
        from services.woocommerce.product_types.coasters_factory import CoastersFactory
        
        # Test data
        test_prompt = "Beautiful sunset landscape with mountains"
        test_user_name = "TestUser"
        test_user_id = 12345
        test_description = "Test product description"
        test_tags = [{"name": "test-tag"}]
        test_metadata = {
            "style_analysis": {
                "primary_style": "Landscape Art"
            }
        }
        
        factories = [
            ("Magnet", MagnetFactory()),
            ("Poster", PosterFactory()),
            ("Tote Bag", ToteBagFactory()),
            ("Coasters", CoastersFactory())
        ]
        
        for factory_name, factory in factories:
            logger.info(f"\n--- Testing {factory_name} Factory ---")
            
            # Test factory initialization
            logger.info(f"✅ {factory_name} factory initialized")
            
            # Test product type key
            product_type = factory.get_product_type_key()
            logger.info(f"✅ Product type: {product_type}")
            
            # Test product configuration
            config = factory.product_configuration
            logger.info(f"✅ Product name: {config.name}")
            logger.info(f"✅ Product price: ${config.price}")
            logger.info(f"✅ Product category: {config.category}")
            logger.info(f"✅ SKU prefix: {config.sku_prefix}")
            
            # Test product data creation
            try:
                product_data = factory.create_product_data(
                    prompt=test_prompt,
                    user_name=test_user_name,
                    user_id=test_user_id,
                    description=test_description,
                    tags=test_tags,
                    enhanced_metadata=test_metadata
                )
                
                logger.info(f"✅ Product data created successfully")
                logger.info(f"✅ Product name: {product_data['name']}")
                logger.info(f"✅ Product SKU: {product_data['sku']}")
                logger.info(f"✅ Product price: ${product_data['regular_price']}")
                logger.info(f"✅ Product categories: {product_data['categories']}")
                logger.info(f"✅ Product tags: {len(product_data['tags'])} tags")
                logger.info(f"✅ Product attributes: {len(product_data.get('attributes', []))} attributes")
                
            except Exception as e:
                logger.error(f"❌ Failed to create product data for {factory_name}: {e}")
                return False
        
        logger.info("\n=== Testing Product Category Mapping Service ===")
        
        try:
            from services.woocommerce.product_category_mapping_service import ProductCategoryMappingService
            
            mapping_service = ProductCategoryMappingService()
            logger.info("✅ Product category mapping service initialized")
            
            # Test new category mappings
            new_categories = ["magnet", "poster", "tote_bag", "coasters"]
            
            for category in new_categories:
                try:
                    factory_instance = mapping_service.get_factory_for_category(category)
                    if factory_instance:
                        logger.info(f"✅ {category} → {factory_instance.__class__.__name__}")
                    else:
                        logger.error(f"❌ No factory found for category: {category}")
                        return False
                except Exception as e:
                    logger.error(f"❌ Error getting factory for {category}: {e}")
                    return False
            
        except Exception as e:
            logger.error(f"❌ Failed to test product category mapping: {e}")
            return False
        
        logger.info("\n🎉 All new factories tested successfully!")
        return True
        
    except ImportError as e:
        logger.error(f"❌ Import error: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        return False

def main():
    """Run all tests"""
    success = test_new_factories()
    
    if success:
        logger.info("\n✅ All tests passed! New factories are ready for use.")
    else:
        logger.error("\n❌ Some tests failed. Please check the logs above.")
    
    return success

if __name__ == "__main__":
    main()