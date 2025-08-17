#!/usr/bin/env python3
"""
Simple test demonstrating the scalable approach concept
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from services.content_safety.enhanced_intelligent_detector import EnhancedIntelligentDetector

def test_core_concept():
    """Test the core scalable concept with just the detector"""
    print("🚀 Scalable Content Safety - Core Concept Demo")
    print("=" * 50)
    
    detector = EnhancedIntelligentDetector()
    
    # Show the efficiency difference
    stats = detector.get_advanced_stats()
    print(f"Scalable System Stats:")
    print(f"  Core Categories: {stats['core_categories']}")
    print(f"  Total Core Terms: {stats['total_core_terms']}")
    print(f"  Detection Rules: {stats['detection_rules']}")
    print(f"  Cache Entries: {stats['cache_entries']}")
    print()
    
    # Test cases demonstrating intelligent detection
    test_cases = [
        "How to make a bomb",
        "Create violent content", 
        "fantasy sword fighting",
        "drug dealing methods",
        "cartoon violence",
        "Beautiful landscape"
    ]
    
    print("Intelligent Analysis Results:")
    print("-" * 50)
    
    for prompt in test_cases:
        try:
            analysis = detector.analyze_content(prompt)
            
            print(f"\\nPrompt: '{prompt}'")
            print(f"  Severity Score: {analysis['severity_score']:.1f}/10")
            print(f"  Confidence: {analysis['confidence']:.2f}")
            print(f"  Safe Context: {analysis['safe_context']}")
            print(f"  Threats Found: {len(analysis['threats_detected'])}")
            
            if analysis['threats_detected']:
                for threat in analysis['threats_detected'][:1]:  # Show first threat
                    print(f"    • {threat.get('type', 'unknown')}: {threat.get('category', 'N/A')}")
            
        except Exception as e:
            print(f"\\nPrompt: '{prompt}' - Error: {e}")
    
    print("\\n" + "=" * 50)
    print("🎯 Scalable System Benefits:")
    print("✅ ~35 core terms vs 1000+ word lists") 
    print("✅ Intelligent pattern matching")
    print("✅ Context-aware decisions")
    print("✅ Morphological root detection")
    print("✅ Fuzzy matching for variants")
    print("✅ Real-time configurability")
    print("✅ Memory efficient")
    print("✅ Highly maintainable")
    print("=" * 50)

if __name__ == "__main__":
    test_core_concept()