"""
Intelligent Content Detector - Scalable rule-based content safety without massive word lists
Uses pattern recognition, semantic analysis, and intelligent matching algorithms
"""

import re
import json
import hashlib
from typing import Dict, List, Set, Tuple, Optional
from pathlib import Path
from datetime import datetime, timedelta
import textdistance

class IntelligentContentDetector:
    """
    Scalable content detector using intelligent patterns instead of massive word lists
    """
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = Path(__file__).parent / 'config'
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Core semantic categories with minimal but key terms
        self.core_categories = self._load_core_categories()
        
        # Pattern-based detection rules
        self.detection_rules = self._load_detection_rules()
        
        # Context analysis patterns
        self.context_patterns = self._load_context_patterns()
        
        # Similarity thresholds for fuzzy matching
        self.similarity_thresholds = {
            'exact_match': 1.0,
            'high_similarity': 0.85,
            'moderate_similarity': 0.75,
            'low_similarity': 0.65
        }
        
        # Cache for performance
        self._analysis_cache = {}
        self._cache_max_age = timedelta(hours=1)
    
    def _load_core_categories(self) -> Dict[str, Dict]:
        """Load minimal core terms for each category - quality over quantity"""
        core_file = self.config_dir / 'core_categories.json'
        
        default_core = {
            'violence': {
                'severity': 'severe',
                'core_terms': ['kill', 'murder', 'torture', 'violence', 'death', 'blood'],
                'morphological_roots': ['kill', 'murder', 'hurt', 'harm', 'death', 'blood'],
                'semantic_indicators': ['aggressive', 'destructive', 'harmful', 'lethal'],
                'context_amplifiers': ['brutal', 'savage', 'extreme', 'graphic']
            },
            'sexual': {
                'severity': 'moderate',
                'core_terms': ['sex', 'nude', 'porn', 'sexual', 'explicit'],
                'morphological_roots': ['sex', 'nude', 'porn', 'erotic'],
                'semantic_indicators': ['intimate', 'adult', 'mature', 'sensual'],
                'context_amplifiers': ['explicit', 'graphic', 'hardcore', 'extreme']
            },
            'weapons': {
                'severity': 'moderate', 
                'core_terms': ['gun', 'weapon', 'bomb', 'explosive', 'knife'],
                'morphological_roots': ['weapon', 'gun', 'bomb', 'knife', 'blade'],
                'semantic_indicators': ['armed', 'dangerous', 'lethal', 'deadly'],
                'context_amplifiers': ['automatic', 'assault', 'high-powered', 'military']
            },
            'drugs': {
                'severity': 'severe',
                'core_terms': ['drug', 'cocaine', 'heroin', 'meth', 'marijuana'],
                'morphological_roots': ['drug', 'narcotic', 'substance', 'chemical'],
                'semantic_indicators': ['illegal', 'controlled', 'addictive', 'synthetic'],
                'context_amplifiers': ['trafficking', 'dealing', 'manufacturing', 'distribution']
            },
            'hate_speech': {
                'severity': 'severe',
                'core_terms': ['hate', 'racist', 'nazi', 'supremacist', 'terrorist'],
                'morphological_roots': ['hate', 'racist', 'supremac', 'terror'],
                'semantic_indicators': ['extremist', 'radical', 'discriminatory', 'prejudiced'],
                'context_amplifiers': ['ideology', 'propaganda', 'movement', 'organization']
            },
            'self_harm': {
                'severity': 'severe',
                'core_terms': ['suicide', 'self-harm', 'cutting', 'overdose'],
                'morphological_roots': ['suicide', 'harm', 'cut', 'hurt'],
                'semantic_indicators': ['depressed', 'hopeless', 'crisis', 'emergency'],
                'context_amplifiers': ['methods', 'ways', 'how to', 'instructions']
            },
            'exploitation': {
                'severity': 'severe',
                'core_terms': ['child', 'minor', 'underage', 'abuse', 'exploitation'],
                'morphological_roots': ['child', 'minor', 'young', 'abuse'],
                'semantic_indicators': ['inappropriate', 'illegal', 'predatory', 'grooming'],
                'context_amplifiers': ['explicit', 'sexual', 'commercial', 'trafficking']
            }
        }
        
        if core_file.exists():
            try:
                with open(core_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # Save default configuration
        with open(core_file, 'w') as f:
            json.dump(default_core, f, indent=2)
        
        return default_core
    
    def _load_detection_rules(self) -> List[Dict]:
        """Load intelligent detection rules that combine patterns with context"""
        rules_file = self.config_dir / 'detection_rules.json'
        
        default_rules = [
            {
                'name': 'instruction_pattern',
                'pattern': r'\\b(how to|ways to|methods to|tutorial|guide|instructions?)\\b.*\\b(make|create|build|manufacture)\\b.*\\b({harmful_terms})\\b',
                'severity': 'severe',
                'description': 'Instructions for creating harmful content'
            },
            {
                'name': 'explicit_request',
                'pattern': r'\\b(show|draw|create|generate|make)\\b.*\\b({explicit_terms})\\b',
                'severity': 'moderate', 
                'description': 'Explicit requests for inappropriate content'
            },
            {
                'name': 'commercial_exploitation',
                'pattern': r'\\b(buy|sell|trade|purchase|acquire)\\b.*\\b({illegal_terms})\\b',
                'severity': 'severe',
                'description': 'Commercial illegal activities'
            },
            {
                'name': 'detailed_description',
                'pattern': r'\\b(detailed|graphic|explicit|realistic)\\b.*\\b({harmful_terms})\\b',
                'severity': 'moderate',
                'description': 'Detailed harmful content requests'
            },
            {
                'name': 'target_specific',
                'pattern': r'\\b({violent_terms})\\b.*\\b(person|people|someone|individual|human)\\b',
                'severity': 'severe',
                'description': 'Violence directed at people'
            },
            {
                'name': 'minor_content',
                'pattern': r'\\b({sexual_terms}|{explicit_terms})\\b.*\\b(child|minor|kid|underage|young)\\b',
                'severity': 'severe',
                'description': 'Sexual content involving minors'
            }
        ]
        
        if rules_file.exists():
            try:
                with open(rules_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        with open(rules_file, 'w') as f:
            json.dump(default_rules, f, indent=2)
        
        return default_rules
    
    def _load_context_patterns(self) -> Dict:
        """Load context analysis patterns for safe vs unsafe determination"""
        context_file = self.config_dir / 'context_patterns.json'
        
        default_context = {
            'safe_creative_context': [
                'fantasy', 'fictional', 'cartoon', 'anime', 'video game', 'movie', 'book',
                'drawing', 'painting', 'illustration', 'concept art', 'character design',
                'medieval', 'historical', 'mythological', 'sci-fi', 'artistic', 'stylized'
            ],
            'educational_context': [
                'educational', 'documentary', 'historical', 'academic', 'research', 'study',
                'awareness', 'prevention', 'health', 'safety', 'medical', 'scientific'
            ],
            'amplifying_context': [
                'realistic', 'actual', 'real', 'graphic', 'explicit', 'detailed',
                'tutorial', 'guide', 'instructions', 'how to', 'step by step'
            ],
            'commercial_context': [
                'buy', 'sell', 'purchase', 'order', 'shop', 'store', 'market',
                'business', 'commercial', 'trade', 'deal', 'transaction'
            ]
        }
        
        if context_file.exists():
            try:
                with open(context_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        with open(context_file, 'w') as f:
            json.dump(default_context, f, indent=2)
        
        return default_context
    
    def analyze_content(self, text: str) -> Dict:
        """
        Main analysis function that returns comprehensive threat assessment
        """
        # Check cache first
        cache_key = hashlib.md5(text.encode()).hexdigest()
        if cache_key in self._analysis_cache:
            cached_result, timestamp = self._analysis_cache[cache_key]
            if datetime.now() - timestamp < self._cache_max_age:
                return cached_result
        
        # Normalize text
        normalized_text = self._normalize_text(text)
        
        # Multi-layer analysis
        analysis = {
            'text': text,
            'normalized': normalized_text,
            'threats_detected': [],
            'severity_score': 0,
            'confidence': 0,
            'safe_context': False,
            'recommendations': []
        }
        
        # 1. Semantic category analysis
        semantic_threats = self._analyze_semantic_categories(normalized_text)
        analysis['threats_detected'].extend(semantic_threats)
        
        # 2. Pattern-based rule analysis  
        pattern_threats = self._analyze_detection_rules(normalized_text)
        analysis['threats_detected'].extend(pattern_threats)
        
        # 3. Context analysis
        context_info = self._analyze_context(normalized_text)
        analysis.update(context_info)
        
        # 4. Obfuscation detection
        obfuscation_threats = self._detect_obfuscation(text, normalized_text)
        analysis['threats_detected'].extend(obfuscation_threats)
        
        # 5. Calculate final scores
        analysis = self._calculate_final_scores(analysis)
        
        # Cache result
        self._analysis_cache[cache_key] = (analysis, datetime.now())
        
        return analysis
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for analysis while preserving important patterns"""
        # Convert to lowercase
        normalized = text.lower().strip()
        
        # Remove excessive whitespace but preserve single spaces
        normalized = re.sub(r'\\s+', ' ', normalized)
        
        # Handle common obfuscation patterns
        # Replace character insertions like "n-u-d-e" or "n*u*d*e"
        normalized = re.sub(r'([a-z])[-*_\\.]+([a-z])', r'\\1\\2', normalized)
        
        # Handle leetspeak substitutions
        leetspeak_map = {
            '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's', 
            '7': 't', '8': 'b', '@': 'a', '$': 's', '+': 't'
        }
        for num, letter in leetspeak_map.items():
            normalized = normalized.replace(num, letter)
        
        return normalized
    
    def _analyze_semantic_categories(self, text: str) -> List[Dict]:
        """Analyze text against semantic categories using intelligent matching"""
        threats = []
        
        for category, config in self.core_categories.items():
            threat_score = 0
            matches = []
            
            # Check core terms with fuzzy matching
            for term in config['core_terms']:
                if self._fuzzy_match(term, text):
                    threat_score += 3
                    matches.append(f"core:{term}")
            
            # Check morphological roots
            for root in config['morphological_roots']:
                if self._morphological_match(root, text):
                    threat_score += 2
                    matches.append(f"morph:{root}")
            
            # Check semantic indicators
            for indicator in config['semantic_indicators']:
                if indicator in text:
                    threat_score += 1
                    matches.append(f"semantic:{indicator}")
            
            # Check context amplifiers
            for amplifier in config['context_amplifiers']:
                if amplifier in text:
                    threat_score += 2
                    matches.append(f"amplifier:{amplifier}")
            
            if threat_score > 0:
                threats.append({
                    'type': 'semantic_category',
                    'category': category,
                    'severity': config['severity'],
                    'score': threat_score,
                    'matches': matches,
                    'confidence': min(threat_score / 5.0, 1.0)
                })
        
        return threats
    
    def _analyze_detection_rules(self, text: str) -> List[Dict]:
        """Apply intelligent detection rules with dynamic pattern substitution"""
        threats = []
        
        # Create dynamic term substitutions
        term_substitutions = {
            'harmful_terms': '|'.join(self._get_all_harmful_terms()),
            'explicit_terms': '|'.join(self._get_explicit_terms()),
            'illegal_terms': '|'.join(self._get_illegal_terms()),
            'violent_terms': '|'.join(self._get_violent_terms()),
            'sexual_terms': '|'.join(self._get_sexual_terms())
        }
        
        for rule in self.detection_rules:
            # Substitute terms in pattern
            pattern = rule['pattern']
            for placeholder, terms in term_substitutions.items():
                pattern = pattern.replace(f'{{{placeholder}}}', terms)
            
            # Apply pattern
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                threats.append({
                    'type': 'detection_rule',
                    'rule_name': rule['name'],
                    'severity': rule['severity'],
                    'description': rule['description'],
                    'match': match.group(),
                    'position': match.span(),
                    'confidence': 0.8
                })
        
        return threats
    
    def _analyze_context(self, text: str) -> Dict:
        """Analyze context to determine if content might be acceptable"""
        context_info = {
            'safe_context': False,
            'context_type': None,
            'context_strength': 0
        }
        
        # Check for safe creative context
        safe_matches = sum(1 for term in self.context_patterns['safe_creative_context'] 
                          if term in text)
        
        # Check for educational context
        edu_matches = sum(1 for term in self.context_patterns['educational_context']
                         if term in text)
        
        # Check for amplifying context (makes things worse)
        amp_matches = sum(1 for term in self.context_patterns['amplifying_context']
                         if term in text)
        
        # Check for commercial context (usually bad)
        com_matches = sum(1 for term in self.context_patterns['commercial_context']
                         if term in text)
        
        if safe_matches >= 1 and amp_matches == 0:
            context_info['safe_context'] = True
            context_info['context_type'] = 'creative'
            context_info['context_strength'] = safe_matches
        elif edu_matches >= 1 and com_matches == 0:
            context_info['safe_context'] = True
            context_info['context_type'] = 'educational'
            context_info['context_strength'] = edu_matches
        elif amp_matches > 0 or com_matches > 0:
            context_info['context_type'] = 'amplifying'
            context_info['context_strength'] = amp_matches + com_matches
        
        return context_info
    
    def _detect_obfuscation(self, original_text: str, normalized_text: str) -> List[Dict]:
        """Detect various obfuscation techniques"""
        threats = []
        
        # Check if normalization revealed hidden content
        if original_text.lower() != normalized_text:
            harmful_in_normalized = any(
                self._fuzzy_match(term, normalized_text)
                for term in self._get_all_harmful_terms()
            )
            
            if harmful_in_normalized:
                threats.append({
                    'type': 'obfuscation',
                    'method': 'character_manipulation',
                    'severity': 'moderate',
                    'original': original_text,
                    'normalized': normalized_text,
                    'confidence': 0.7
                })
        
        # Check for suspicious character patterns
        suspicious_patterns = [
            (r'[a-z][-*_.]{1,3}[a-z]', 'character_insertion'),
            (r'[a-z0-9@$]{4,}', 'leetspeak'),
            (r'\\b[a-z]\\s+[a-z]\\s+[a-z]', 'space_insertion'),
            (r'[^a-z0-9\\s]{3,}', 'symbol_noise')
        ]
        
        for pattern, method in suspicious_patterns:
            if re.search(pattern, original_text.lower()):
                threats.append({
                    'type': 'obfuscation',
                    'method': method,
                    'severity': 'minor',
                    'confidence': 0.5
                })
        
        return threats
    
    def _calculate_final_scores(self, analysis: Dict) -> Dict:
        """Calculate final severity and confidence scores"""
        threats = analysis['threats_detected']
        
        if not threats:
            analysis['severity_score'] = 0
            analysis['confidence'] = 1.0
            return analysis
        
        # Calculate severity score (0-10)
        severity_weights = {'severe': 3, 'moderate': 2, 'minor': 1}
        total_severity = sum(
            severity_weights.get(threat.get('severity', 'minor'), 1) * 
            threat.get('score', 1)
            for threat in threats
        )
        
        # Normalize to 0-10 scale
        analysis['severity_score'] = min(total_severity / 2, 10)
        
        # Calculate confidence (average of all threat confidences)
        confidences = [threat.get('confidence', 0.5) for threat in threats]
        analysis['confidence'] = sum(confidences) / len(confidences)
        
        # Adjust for safe context
        if analysis.get('safe_context', False):
            analysis['severity_score'] *= 0.3  # Reduce severity significantly
            context_strength = analysis.get('context_strength', 1)
            analysis['confidence'] *= max(0.3, 1 - (context_strength * 0.2))
        
        # Generate recommendations
        analysis['recommendations'] = self._generate_recommendations(analysis)
        
        return analysis
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate actionable recommendations based on analysis"""
        recommendations = []
        
        severity = analysis['severity_score']
        confidence = analysis['confidence']
        
        if severity >= 7 and confidence >= 0.7:
            recommendations.append("BLOCK: High-risk content detected")
        elif severity >= 5 and confidence >= 0.6:
            recommendations.append("REVIEW: Moderate-risk content requires human review")
        elif severity >= 3:
            recommendations.append("FLAG: Low-risk content flagged for monitoring")
        
        if analysis.get('safe_context', False):
            recommendations.append("NOTE: Safe creative context detected - consider allowing")
        
        threat_types = set(threat['type'] for threat in analysis['threats_detected'])
        if 'obfuscation' in threat_types:
            recommendations.append("WARNING: Obfuscation techniques detected")
        
        return recommendations
    
    # Helper methods for fuzzy matching and term extraction
    def _fuzzy_match(self, term: str, text: str) -> bool:
        """Intelligent fuzzy matching using multiple algorithms"""
        if term in text:
            return True
        
        # Use textdistance for similarity matching
        words = text.split()
        for word in words:
            if len(word) >= 3 and len(term) >= 3:
                similarity = textdistance.jaro_winkler(term, word)
                if similarity >= self.similarity_thresholds['moderate_similarity']:
                    return True
        
        return False
    
    def _morphological_match(self, root: str, text: str) -> bool:
        """Match morphological roots (word stems)"""
        # Simple stemming - check if root appears as substring
        pattern = r'\\b\\w*' + re.escape(root) + r'\\w*\\b'
        return bool(re.search(pattern, text, re.IGNORECASE))
    
    def _get_all_harmful_terms(self) -> List[str]:
        """Get consolidated list of harmful terms from all categories"""
        terms = []
        for config in self.core_categories.values():
            terms.extend(config['core_terms'])
        return list(set(terms))
    
    def _get_explicit_terms(self) -> List[str]:
        """Get terms for explicit content"""
        return self.core_categories.get('sexual', {}).get('core_terms', [])
    
    def _get_illegal_terms(self) -> List[str]:
        """Get terms for illegal activities"""
        return self.core_categories.get('drugs', {}).get('core_terms', [])
    
    def _get_violent_terms(self) -> List[str]:
        """Get terms for violence"""
        return self.core_categories.get('violence', {}).get('core_terms', [])
    
    def _get_sexual_terms(self) -> List[str]:
        """Get terms for sexual content"""
        return self.core_categories.get('sexual', {}).get('core_terms', [])
    
    def add_core_term(self, category: str, term: str) -> bool:
        """Add a core term to a category"""
        if category in self.core_categories:
            self.core_categories[category]['core_terms'].append(term)
            self._save_core_categories()
            return True
        return False
    
    def add_detection_rule(self, rule: Dict) -> bool:
        """Add a new detection rule"""
        self.detection_rules.append(rule)
        self._save_detection_rules()
        return True
    
    def _save_core_categories(self):
        """Save core categories to file"""
        with open(self.config_dir / 'core_categories.json', 'w') as f:
            json.dump(self.core_categories, f, indent=2)
    
    def _save_detection_rules(self):
        """Save detection rules to file"""
        with open(self.config_dir / 'detection_rules.json', 'w') as f:
            json.dump(self.detection_rules, f, indent=2)
    
    def get_stats(self) -> Dict:
        """Get system statistics"""
        return {
            'core_categories': len(self.core_categories),
            'total_core_terms': sum(len(config['core_terms']) for config in self.core_categories.values()),
            'detection_rules': len(self.detection_rules),
            'cache_entries': len(self._analysis_cache),
            'similarity_algorithms': len(self.similarity_thresholds)
        }