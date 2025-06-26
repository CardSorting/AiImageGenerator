#!/usr/bin/env python3
"""
Debug script to identify exactly where None metadata occurs in the pipeline
"""
import asyncio
import logging
import traceback
from services.woocommerce.woocommerce_orchestrator import WooCommerceOrchestrator
from utils.metadata_enhancer import ImageMetadataEnhancer

# Set up detailed logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def test_metadata_enhancer_directly():
    """Test the metadata enhancer in isolation"""
    print("=== Testing Metadata Enhancer Directly ===")
    enhancer = ImageMetadataEnhancer()
    
    test_prompt = "big egg big heart"
    test_user = "Bozo"
    test_product_type = "playmat"
    test_aspect_ratio = "16:9"
    
    try:
        result = enhancer.generate_image_metadata(
            prompt=test_prompt,
            user_name=test_user,
            product_type=test_product_type,
            aspect_ratio=test_aspect_ratio
        )
        
        print(f"Direct test result type: {type(result)}")
        print(f"Direct test result is None: {result is None}")
        print(f"Direct test result is dict: {isinstance(result, dict)}")
        
        if result:
            print(f"Direct test keys: {len(result)} items")
            print(f"Direct test title: {result.get('title', 'NO TITLE')}")
        else:
            print("ERROR: Direct test returned None/falsy")
            
    except Exception as e:
        print(f"Direct test exception: {e}")
        traceback.print_exc()

def test_orchestrator_metadata_path():
    """Test the orchestrator's metadata generation path without full initialization"""
    print("\n=== Testing Orchestrator Metadata Path ===")
    
    try:
        # Test just the metadata enhancer initialization in orchestrator context
        enhancer = ImageMetadataEnhancer()
        
        # Simulate the exact call pattern from orchestrator
        test_prompt = "big egg big heart"
        test_user = "Bozo"
        test_product_type = "playmat"
        test_aspect_ratio = "16:9"
        
        print(f"Testing with: prompt='{test_prompt}', user='{test_user}', type='{test_product_type}', ratio='{test_aspect_ratio}'")
        
        enhanced_metadata = enhancer.generate_image_metadata(
            prompt=test_prompt,
            user_name=test_user,
            product_type=test_product_type,
            aspect_ratio=test_aspect_ratio
        )
        
        print(f"Orchestrator path result type: {type(enhanced_metadata)}")
        print(f"Orchestrator path result is None: {enhanced_metadata is None}")
        print(f"Orchestrator path result is dict: {isinstance(enhanced_metadata, dict)}")
        
        # Test the defensive check condition
        if not enhanced_metadata or not isinstance(enhanced_metadata, dict):
            print("ERROR: Defensive check would trigger!")
            print(f"not enhanced_metadata: {not enhanced_metadata}")
            print(f"not isinstance(enhanced_metadata, dict): {not isinstance(enhanced_metadata, dict)}")
        else:
            print("SUCCESS: Defensive check would pass")
            print(f"Title: {enhanced_metadata.get('title', 'NO TITLE')}")
            
    except Exception as e:
        print(f"Orchestrator path exception: {e}")
        traceback.print_exc()

def test_threading_race_condition():
    """Test if there's a threading/async race condition"""
    print("\n=== Testing Threading/Async Race Conditions ===")
    
    async def async_metadata_test():
        enhancer = ImageMetadataEnhancer()
        
        # Run multiple concurrent metadata generations
        tasks = []
        for i in range(10):
            task = asyncio.get_event_loop().run_in_executor(
                None,
                enhancer.generate_image_metadata,
                f"test prompt {i}",
                f"user{i}",
                "playmat",
                "16:9"
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"Task {i} failed: {result}")
            elif result is None:
                print(f"Task {i} returned None!")
            elif not isinstance(result, dict):
                print(f"Task {i} returned non-dict: {type(result)}")
            else:
                print(f"Task {i} success: {len(result)} keys")
    
    try:
        asyncio.run(async_metadata_test())
    except Exception as e:
        print(f"Async test exception: {e}")
        traceback.print_exc()

def test_memory_corruption():
    """Test if there's memory corruption or object mutation"""
    print("\n=== Testing Memory Corruption/Object Mutation ===")
    
    enhancer = ImageMetadataEnhancer()
    
    # Test multiple calls with same instance
    for i in range(5):
        print(f"Call {i+1}:")
        try:
            result = enhancer.generate_image_metadata(
                prompt=f"test prompt {i}",
                user_name=f"user{i}",
                product_type="playmat",
                aspect_ratio="16:9"
            )
            
            print(f"  Result type: {type(result)}")
            print(f"  Result is None: {result is None}")
            
            if result:
                print(f"  Keys count: {len(result)}")
                print(f"  Has title: {'title' in result}")
                title = result.get('title')
                print(f"  Title type: {type(title)}")
                print(f"  Title value: {repr(title)}")
            else:
                print("  ERROR: Got None result!")
                
        except Exception as e:
            print(f"  Exception: {e}")

def main():
    """Run all debugging tests"""
    print("Starting comprehensive metadata pipeline debugging...")
    
    test_metadata_enhancer_directly()
    test_orchestrator_metadata_path()
    test_threading_race_condition()
    test_memory_corruption()
    
    print("\n=== Debugging Summary ===")
    print("If all tests pass but runtime still shows None metadata,")
    print("the issue is likely in the actual orchestrator execution context")
    print("or in variable assignment/memory management during runtime.")

if __name__ == "__main__":
    main()