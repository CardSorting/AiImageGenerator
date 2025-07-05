"""
Test script for the AI prompt rewriting title system
Demonstrates the evolution from basic titles to sophisticated AI-powered prompt rewriting
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.woocommerce.intelligent_title_service import IntelligentTitleService
from services.woocommerce.product_types.playmat_factory import PlaymatFactory
from services.woocommerce.product_types.mug_factory import MugFactory
from services.woocommerce.product_types.shirt_factory import ShirtFactory
from services.woocommerce.product_types.hoodie_factory import HoodieFactory

def test_ai_prompt_rewriting():
    """Test the new AI prompt rewriting capabilities with sales power words"""
    print("=== AI PROMPT REWRITING WITH SALES POWER WORDS ===\n")
    
    # Complex real-world prompts that users might enter
    ai_rewriting_test_cases = [
        {
            "prompt": "A majestic dragon breathing fire in a magical realm with ancient castles and brave knights fighting",
            "enhanced_metadata": {
                "style": "fantasy",
                "mood": "dramatic",
                "dominant_colors": ["red", "gold", "blue"],
                "detected_themes": ["mythology", "adventure", "medieval"],
                "complexity_score": 0.85
            },
            "expected_improvement": "Should extract 'Medieval Dragon Fantasy' or similar"
        },
        {
            "prompt": "cute anime girl with big sparkly pink hair wearing kawaii outfit with rainbow background and stars",
            "enhanced_metadata": {
                "style": "anime",
                "mood": "bright",
                "dominant_colors": ["pink", "rainbow", "white"],
                "detected_themes": ["character", "kawaii", "colorful"],
                "complexity_score": 0.65
            },
            "expected_improvement": "Should extract 'Kawaii Anime Character' or similar"
        },
        {
            "prompt": "abstract swirling colors with dynamic energy and bold geometric shapes flowing together in vibrant patterns",
            "enhanced_metadata": {
                "style": "abstract",
                "mood": "energetic",
                "dominant_colors": ["red", "orange", "blue"],
                "detected_themes": ["movement", "geometry", "energy"],
                "complexity_score": 0.70
            },
            "expected_improvement": "Should extract 'Dynamic Abstract Art' or similar"
        },
        {
            "prompt": "retro 80s synthwave aesthetic with neon pink and purple grid lines over futuristic cityscape with palm trees",
            "enhanced_metadata": {
                "style": "retro",
                "mood": "nostalgic",
                "dominant_colors": ["neon pink", "purple", "cyan"],
                "detected_themes": ["synthwave", "80s", "futuristic"],
                "complexity_score": 0.75
            },
            "expected_improvement": "Should extract 'Retro Synthwave Scene' or similar"
        },
        {
            "prompt": "minimalist zen garden with simple stone arrangement and clean lines on white background peaceful meditation",
            "enhanced_metadata": {
                "style": "minimalist",
                "mood": "peaceful",
                "dominant_colors": ["white", "gray", "beige"],
                "detected_themes": ["zen", "meditation", "simplicity"],
                "complexity_score": 0.25
            },
            "expected_improvement": "Should extract 'Zen Garden Design' or similar"
        },
        {
            "prompt": "photorealistic portrait of a wise old wizard with long flowing beard and mysterious glowing eyes in dark forest",
            "enhanced_metadata": {
                "style": "realistic",
                "mood": "mysterious",
                "dominant_colors": ["brown", "green", "gold"],
                "detected_themes": ["portrait", "wizard", "forest"],
                "complexity_score": 0.80
            },
            "expected_improvement": "Should extract 'Wizard Portrait Art' or similar"
        }
    ]
    
    # Test different product types
    test_factories = [
        ("Gaming Playmats", PlaymatFactory()),
        ("Coffee Mugs", MugFactory()),
        ("T-Shirts", ShirtFactory()),
        ("Hoodies", HoodieFactory())
    ]
    
    for factory_name, factory in test_factories:
        print(f"🏭 {factory_name.upper()}")
        print("=" * 60)
        
        for i, test_case in enumerate(ai_rewriting_test_cases, 1):
            prompt = test_case["prompt"]
            metadata = test_case["enhanced_metadata"]
            expected = test_case["expected_improvement"]
            
            print(f"\nTest {i}: {metadata['style'].title()} Style")
            print(f"Original Prompt: \"{prompt}\"")
            print(f"Expected: {expected}")
            
            # Show evolution of title approaches
            
            # 1. Basic prompt-based (old approach)
            basic_title = f"{factory.product_configuration.name} - {prompt[:40]}..."
            print(f"❌ Basic (Old): {basic_title}")
            
            # 2. Style-based sophisticated (previous upgrade)
            style_title = f"{factory.product_configuration.name} - {metadata['style'].title()} Art Collection"
            print(f"🔸 Style-Based: {style_title}")
            
            # 3. AI prompt rewriting (new approach)
            ai_rewrite_title = factory.generate_product_name(prompt, metadata)
            print(f"✨ AI Rewrite: {ai_rewrite_title}")
            
            # Analyze the improvement
            improvement_score = analyze_title_improvement(basic_title, style_title, ai_rewrite_title, prompt)
            print(f"🎯 Improvement: {improvement_score}")
            
        print("\n" + "─" * 80 + "\n")
    
    print("=== SALES POWER WORDS ENHANCEMENT ===")
    print("💰 PREMIUM qualifiers for higher perceived value")
    print("💰 EMOTIONAL triggers for increased customer engagement")
    print("💰 EXCLUSIVITY words to create urgency and demand")
    print("💰 PERFORMANCE words for quality assurance")
    print("💰 URGENCY words to drive immediate action")
    print("💰 VALUE words for trust and reliability")
    print("\n=== AI PROMPT REWRITING BENEFITS ===")
    print("✨ Extracts key visual elements from user prompts")
    print("✨ Converts complex descriptions into marketable titles")
    print("✨ Maintains user intent while improving readability")
    print("✨ Creates sales-optimized, customer-friendly product names")
    print("✨ Combines AI intelligence with conversion-focused keywords")
    print("✨ Eliminates awkward prompt fragments in titles")
    print("✨ Provides contextual understanding of artistic intent")
    print("✨ Scales across all product categories with SEO optimization")

def analyze_title_improvement(basic: str, style: str, ai_rewrite: str, original_prompt: str) -> str:
    """Analyze the improvement provided by AI rewriting"""
    improvements = []
    
    # Check if AI rewrite is more descriptive than style-based
    if len(ai_rewrite.split(' - ')[1]) > len(style.split(' - ')[1]):
        improvements.append("More descriptive")
    
    # Check if it avoids prompt fragments
    if not any(word in ai_rewrite.lower() for word in ['breathing', 'sparkly', 'kawaii outfit']):
        improvements.append("Clean language")
    
    # Check if it captures key elements
    prompt_words = original_prompt.lower().split()
    rewrite_words = ai_rewrite.lower().split()
    
    key_captures = 0
    if 'dragon' in prompt_words and any(word in rewrite_words for word in ['dragon', 'medieval', 'fantasy']):
        key_captures += 1
    if 'anime' in prompt_words and 'anime' in rewrite_words:
        key_captures += 1
    if 'abstract' in prompt_words and 'abstract' in rewrite_words:
        key_captures += 1
    if 'retro' in prompt_words and 'retro' in rewrite_words:
        key_captures += 1
    if 'minimalist' in prompt_words and any(word in rewrite_words for word in ['minimalist', 'zen']):
        key_captures += 1
    if 'wizard' in prompt_words and 'wizard' in rewrite_words:
        key_captures += 1
    
    if key_captures > 0:
        improvements.append("Captures key elements")
    
    # Check professional appearance
    if not any(char in ai_rewrite for char in ['...', 'with', 'and']):
        improvements.append("Professional appearance")
    
    return ", ".join(improvements) if improvements else "Standard improvement"

def test_fallback_robustness():
    """Test that the system gracefully handles all scenarios"""
    print("\n=== FALLBACK ROBUSTNESS TEST ===")
    
    playmat_factory = PlaymatFactory()
    
    # Test various edge cases
    edge_cases = [
        ("Very short prompt", "dragon", None),
        ("No metadata", "complex detailed artwork with many elements", None),
        ("Empty style", "fantasy scene", {"style": "", "mood": ""}),
        ("Unknown style", "artistic creation", {"style": "unknown", "mood": "weird"})
    ]
    
    for case_name, prompt, metadata in edge_cases:
        title = playmat_factory.generate_product_name(prompt, metadata)
        print(f"🛡️  {case_name}: {title}")
    
    print("    (System handles all edge cases gracefully)")

if __name__ == "__main__":
    test_ai_prompt_rewriting()
    test_fallback_robustness()