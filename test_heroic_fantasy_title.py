#!/usr/bin/env python3
"""
Test the AI prompt rewriting system specifically for heroic fantasy prompts
to ensure it generates relevant titles instead of random seasonal titles like "Solar"
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.woocommerce.intelligent_title_service import IntelligentTitleService

def test_heroic_fantasy_prompt():
    """Test the specific heroic fantasy prompt that generated 'Solar Ultimate Artistry'"""
    
    print("=== HEROIC FANTASY PROMPT TITLE GENERATION TEST ===\n")
    
    # The exact prompt that caused the issue
    original_prompt = "A heroic fantasy artwork in Donato Giancola's art style, Gideon Jura, muscular warrior in white and gold armor, glowing with protective magic, ancient temple ruins background, classical painting technique, divine lighting effects, noble heroic stance"
    
    print(f"Original Prompt: {original_prompt}")
    print("\n" + "─" * 80)
    
    # Initialize the intelligent title service
    title_service = IntelligentTitleService()
    
    # Test different product types
    product_types = ['playmat', 'mug', 'hoodie']
    
    for product_type in product_types:
        print(f"\n🏭 TESTING {product_type.upper()}")
        print("=" * 60)
        
        # Generate title using AI prompt rewriting (primary method)
        title = title_service.generate_sophisticated_title(
            product_type=product_type,
            base_name=f"Premium Gaming Playmat" if product_type == 'playmat' else f"Premium Custom Art {product_type.title()}",
            enhanced_metadata={
                'style': 'fantasy',
                'mood': 'heroic', 
                'dominant_colors': ['gold', 'white'],
                'detected_themes': ['warrior', 'temple', 'divine'],
                'complexity_score': 0.8
            },
            user_context={'username': 'testuser'},
            original_prompt=original_prompt
        )
        
        print(f"✨ Generated Title: {title}")
        
        # Check if title is appropriate
        inappropriate_words = ['solar', 'summer', 'radiance', 'bright']
        appropriate_words = ['heroic', 'fantasy', 'warrior', 'divine', 'epic', 'legendary']
        
        has_inappropriate = any(word in title.lower() for word in inappropriate_words)
        has_appropriate = any(word in title.lower() for word in appropriate_words)
        
        if has_inappropriate:
            print(f"❌ ISSUE: Contains inappropriate seasonal words")
        elif has_appropriate:
            print(f"✅ GOOD: Contains relevant fantasy/heroic words")
        else:
            print(f"⚠️  NEUTRAL: Generic title but not inappropriate")
        
        print(f"🔍 Analysis:")
        print(f"   - Contains seasonal words: {has_inappropriate}")
        print(f"   - Contains fantasy words: {has_appropriate}")
        print(f"   - Length: {len(title)} characters")

def test_ai_system_status():
    """Test if the AI system is properly initialized"""
    print("\n=== AI SYSTEM STATUS ===")
    
    title_service = IntelligentTitleService()
    
    if hasattr(title_service, 'model') and title_service.model:
        print("✅ Gemini AI model is properly initialized")
        print("✅ AI prompt rewriting should work")
    else:
        print("❌ Gemini AI model is NOT initialized")
        print("❌ System will fall back to seasonal titles (causing 'Solar' issue)")
    
    # Test a simple AI call if model is available
    if hasattr(title_service, 'model') and title_service.model:
        try:
            test_title = title_service._generate_ai_prompt_rewrite_title(
                "heroic fantasy warrior",
                "playmat", 
                "Premium Gaming Playmat"
            )
            if test_title:
                print(f"✅ AI prompt rewriting test successful: {test_title}")
            else:
                print("⚠️  AI prompt rewriting returned None")
        except Exception as e:
            print(f"❌ AI prompt rewriting failed: {e}")

if __name__ == "__main__":
    test_ai_system_status()
    test_heroic_fantasy_prompt()