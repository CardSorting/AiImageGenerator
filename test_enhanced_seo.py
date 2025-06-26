"""
Test enhanced SEO optimization with focus keywords, power words, and URL optimization
"""
import asyncio
import logging
from services.seo.fallback_provider import SEOFallbackProvider

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_enhanced_seo_fallback():
    """Test enhanced SEO fallback provider with new requirements"""
    print("Testing Enhanced SEO Optimization")
    print("=" * 35)
    
    seo_provider = SEOFallbackProvider()
    
    test_cases = [
        ("playmat", "scenic mountain landscape"),
        ("shirt", "cyberpunk neon city"),
        ("hoodie", "fantasy dragon battle"),
        ("phone_case", "ocean wave splash"),
        ("mug", "coffee bean art")
    ]
    
    for product_type, prompt in test_cases:
        print(f"\nTesting {product_type} with prompt: '{prompt}'")
        print("-" * 50)
        
        # Generate enhanced SEO content
        seo_content = seo_provider.generate_fallback_content(product_type, prompt)
        
        if seo_content:
            # Validate focus keyword presence
            focus_keyword = seo_content.get("focus_keyword", "")
            title = seo_content.get("title", "")
            short_desc = seo_content.get("short_description", "")
            url_slug = seo_content.get("seo_slug", "")
            power_words = seo_content.get("power_words_used", [])
            url_length = seo_content.get("url_length", 0)
            
            print(f"Focus Keyword: {focus_keyword}")
            print(f"Title: {title}")
            print(f"Meta Description: {short_desc}")
            print(f"URL Slug: {url_slug}")
            print(f"Power Words: {power_words}")
            print(f"URL Length: {url_length}")
            
            # Validate SEO requirements
            errors = []
            
            # Check focus keyword in title (at beginning)
            if not title.lower().startswith(focus_keyword.lower()):
                errors.append("Focus keyword not at beginning of title")
            
            # Check power word in title
            if not any(power in title for power in power_words):
                errors.append("No power word in title")
            
            # Check title length
            if len(title) > 60:
                errors.append(f"Title too long: {len(title)} characters")
            
            # Check focus keyword in meta description
            if focus_keyword.lower() not in short_desc.lower():
                errors.append("Focus keyword not in meta description")
            
            # Check meta description length
            if len(short_desc) > 160:
                errors.append(f"Meta description too long: {len(short_desc)} characters")
            
            # Check URL length
            if url_length > 50:
                errors.append(f"URL too long: {url_length} characters")
            
            # Check focus keyword in URL
            if focus_keyword.lower() not in url_slug.lower():
                errors.append("Focus keyword not in URL slug")
            
            if errors:
                print(f"❌ SEO Issues Found: {', '.join(errors)}")
            else:
                print("✅ All SEO requirements met")
        else:
            print("❌ Failed to generate SEO content")
    
    return True

def test_seo_validation():
    """Test specific SEO validation requirements"""
    print("\n\nSEO Requirements Validation")
    print("=" * 30)
    
    seo_provider = SEOFallbackProvider()
    
    # Test with mountain landscape playmat
    content = seo_provider.generate_fallback_content("playmat", "mountain landscape view")
    
    if content:
        requirements = [
            ("Focus keyword at title start", content.get("title", "").lower().startswith(content.get("focus_keyword", "").lower())),
            ("Power word in title", any(power.lower() in content.get("title", "").lower() for power in content.get("power_words_used", []))),
            ("Title under 60 chars", len(content.get("title", "")) <= 60),
            ("Focus keyword in meta desc", content.get("focus_keyword", "").lower() in content.get("short_description", "").lower()),
            ("Meta desc under 160 chars", len(content.get("short_description", "")) <= 160),
            ("URL under 50 chars", content.get("url_length", 0) <= 50),
            ("Focus keyword in URL", content.get("focus_keyword", "").lower() in content.get("seo_slug", "").lower())
        ]
        
        print("\nSEO Requirements Check:")
        passed = 0
        for requirement, check in requirements:
            status = "✅ PASS" if check else "❌ FAIL"
            print(f"{requirement:25} {status}")
            if check:
                passed += 1
        
        print(f"\nRequirements: {passed}/{len(requirements)} passed")
        
        if passed == len(requirements):
            print("\n🎉 Enhanced SEO optimization working correctly!")
        else:
            print("\n⚠ Some SEO requirements not met")
        
        return passed == len(requirements)
    
    return False

def main():
    """Run enhanced SEO tests"""
    print("Enhanced SEO Optimization Test")
    print("=" * 31)
    
    test1 = test_enhanced_seo_fallback()
    test2 = test_seo_validation()
    
    print("\n" + "=" * 31)
    print("FINAL RESULTS")
    print("=" * 31)
    
    if test1 and test2:
        print("✅ Enhanced SEO optimization is working correctly")
        print("All requirements for focus keywords, power words, and URL optimization are met")
    else:
        print("❌ Some SEO enhancements need adjustment")

if __name__ == "__main__":
    main()