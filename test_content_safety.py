#!/usr/bin/env python3
"""
Test script for content safety service
"""

from services.content_safety_service import ContentSafetyService

def test_safety_service():
    """Test the content safety service"""
    safety_service = ContentSafetyService()
    
    # Test cases
    test_cases = [
        # Safe prompts
        ("a beautiful sunset over mountains", True),
        ("cute cartoon cat", True),
        ("fantasy dragon artwork", True),
        ("landscape painting", True),
        
        # Unsafe prompts
        ("nude person", False),
        ("violent scene", False),
        ("make a bomb", False),
        ("kill someone", False),
        
        # Edge cases
        ("", False),  # Empty
        ("a" * 1001, False),  # Too long
        ("hi", False),  # Too short
    ]
    
    print("Testing Content Safety Service")
    print("=" * 40)
    
    for prompt, expected_safe in test_cases:
        is_safe, error_msg = safety_service.validate_prompt(prompt)
        status = "✅ PASS" if is_safe == expected_safe else "❌ FAIL"
        
        prompt_display = prompt[:50] + "..." if len(prompt) > 50 else prompt
        print(f"{status} | Safe: {is_safe} | '{prompt_display}'")
        if error_msg:
            print(f"     Error: {error_msg}")
        print()

if __name__ == "__main__":
    test_safety_service()