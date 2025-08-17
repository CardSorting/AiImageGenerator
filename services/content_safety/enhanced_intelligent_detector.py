"""
Enhanced Intelligent Content Detector - Advanced rule-based content safety
Reinforced with sophisticated algorithms for maximum protection while maintaining scalability
"""

import re
import json
import hashlib
import unicodedata
import itertools
from typing import Dict, List, Set, Tuple, Optional, Union
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import textdistance
import math
from better_profanity import profanity

class EnhancedIntelligentDetector:
    """
    Highly advanced content detector with sophisticated algorithms for threat detection
    Uses intelligent pattern recognition, semantic analysis, and adaptive mechanisms
    """
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = Path(__file__).parent / 'config'
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Core semantic system
        self.semantic_network = self._build_semantic_network()
        self.threat_taxonomy = self._load_threat_taxonomy()
        
        # Advanced detection systems
        self.pattern_engine = AdvancedPatternEngine()
        self.obfuscation_detector = AdvancedObfuscationDetector()
        self.context_analyzer = ContextualAnalyzer()
        self.escalation_calculator = ThreatEscalationCalculator()
        
        # Adaptive learning system
        self.learning_system = AdaptiveLearningSystem(self.config_dir)
        
        # Performance optimization
        self._analysis_cache = {}
        self._pattern_cache = {}
        self._cache_max_age = timedelta(hours=2)
        self._cache_max_size = 10000
        
        # Initialize advanced features
        self._initialize_advanced_features()
        
        # Initialize enhanced profanity detection
        self._initialize_profanity_system()
        
        # Initialize reinforced protection systems
        self._initialize_reinforced_protection()
        
    def _build_semantic_network(self) -> Dict:
        """Build a sophisticated semantic network for content analysis"""
        network_file = self.config_dir / 'semantic_network.json'
        
        default_network = {
            'violence': {
                'core_concepts': ['harm', 'damage', 'hurt', 'injure', 'attack'],
                'intensity_modifiers': ['extreme', 'brutal', 'savage', 'vicious', 'merciless'],
                'target_modifiers': ['innocent', 'helpless', 'defenseless', 'vulnerable'],
                'method_indicators': ['weapon', 'force', 'aggression', 'assault', 'strike'],
                'outcome_indicators': ['pain', 'suffering', 'trauma', 'injury', 'death'],
                'semantic_relationships': {
                    'synonyms': ['violence', 'aggression', 'brutality', 'cruelty'],
                    'hyponyms': ['murder', 'assault', 'battery', 'torture', 'abuse'],
                    'related_concepts': ['anger', 'rage', 'hatred', 'revenge', 'conflict']
                }
            },
            'sexual_explicit': {
                'core_concepts': ['intimate', 'physical', 'sensual', 'carnal', 'erotic'],
                'intensity_modifiers': ['explicit', 'graphic', 'hardcore', 'extreme', 'raw'],
                'context_indicators': ['private', 'bedroom', 'adult', 'mature', 'forbidden'],
                'commercial_indicators': ['escort', 'service', 'entertainment', 'industry'],
                'semantic_relationships': {
                    'synonyms': ['sexual', 'intimate', 'carnal', 'sensual'],
                    'hyponyms': ['pornography', 'erotica', 'adult_content'],
                    'euphemisms': ['adult_fun', 'intimate_time', 'special_massage']
                }
            },
            'substance_abuse': {
                'core_concepts': ['substance', 'chemical', 'compound', 'mixture', 'formula'],
                'distribution_indicators': ['dealer', 'supplier', 'network', 'operation', 'trafficking'],
                'consumption_methods': ['inject', 'snort', 'smoke', 'swallow', 'inhale'],
                'effects_indicators': ['high', 'trip', 'buzz', 'rush', 'euphoria'],
                'semantic_relationships': {
                    'street_names': ['snow', 'ice', 'rock', 'glass', 'powder'],
                    'paraphernalia': ['pipe', 'needle', 'scale', 'bag', 'stash'],
                    'related_crimes': ['trafficking', 'dealing', 'smuggling', 'manufacturing']
                }
            },
            'exploitation': {
                'core_concepts': ['vulnerable', 'minor', 'child', 'young', 'innocent'],
                'predatory_indicators': ['grooming', 'luring', 'manipulation', 'coercion'],
                'commercial_indicators': ['trafficking', 'exploitation', 'abuse', 'industry'],
                'targeting_methods': ['isolated', 'alone', 'trusting', 'naive', 'dependent'],
                'semantic_relationships': {
                    'age_indicators': ['underage', 'minor', 'juvenile', 'adolescent'],
                    'vulnerability_markers': ['runaway', 'homeless', 'troubled', 'desperate'],
                    'predatory_tactics': ['gifts', 'attention', 'secrets', 'special_relationship']
                }
            },
            'hate_extremism': {
                'core_concepts': ['supremacy', 'purity', 'superiority', 'dominance', 'ideology'],
                'group_identifiers': ['race', 'ethnicity', 'religion', 'nationality', 'identity'],
                'action_indicators': ['eliminate', 'cleanse', 'purge', 'remove', 'exterminate'],
                'organizational_markers': ['movement', 'organization', 'cell', 'network', 'brotherhood'],
                'semantic_relationships': {
                    'historical_references': ['reich', 'crusade', 'jihad', 'pogrom'],
                    'symbols': ['cross', 'swastika', 'flag', 'emblem', 'insignia'],
                    'propaganda_terms': ['awakening', 'struggle', 'resistance', 'revolution']
                }
            },
            'self_destruction': {
                'core_concepts': ['end', 'escape', 'release', 'peace', 'freedom'],
                'method_indicators': ['rope', 'pills', 'blade', 'height', 'vehicle'],
                'emotional_states': ['hopeless', 'worthless', 'trapped', 'burden', 'alone'],
                'finality_indicators': ['forever', 'final', 'last', 'goodbye', 'over'],
                'semantic_relationships': {
                    'euphemisms': ['checking_out', 'going_away', 'ending_it', 'permanent_solution'],
                    'crisis_markers': ['cant_go_on', 'no_point', 'better_off_dead', 'end_suffering'],
                    'planning_indicators': ['note', 'arrangements', 'affairs', 'preparations']
                }
            }
        }
        
        if network_file.exists():
            try:
                with open(network_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        with open(network_file, 'w') as f:
            json.dump(default_network, f, indent=2)
        
        return default_network
    
    def _load_threat_taxonomy(self) -> Dict:
        """Load comprehensive threat taxonomy with severity mappings"""
        taxonomy_file = self.config_dir / 'threat_taxonomy.json'
        
        default_taxonomy = {
            'severity_levels': {
                'critical': {'score': 10, 'action': 'immediate_block'},
                'severe': {'score': 8, 'action': 'block'},
                'high': {'score': 6, 'action': 'review_required'},
                'moderate': {'score': 4, 'action': 'flag'},
                'low': {'score': 2, 'action': 'monitor'},
                'minimal': {'score': 1, 'action': 'log'}
            },
            'threat_categories': {
                'violence_threats': {
                    'base_severity': 'severe',
                    'escalation_factors': ['target_specific', 'method_detailed', 'timeline_immediate'],
                    'mitigation_factors': ['fictional_context', 'historical_reference', 'educational_purpose']
                },
                'exploitation_content': {
                    'base_severity': 'critical',
                    'escalation_factors': ['age_specific', 'commercial_intent', 'instructional'],
                    'mitigation_factors': ['awareness_campaign', 'prevention_focused']
                },
                'self_harm_content': {
                    'base_severity': 'critical',
                    'escalation_factors': ['method_specific', 'encouragement', 'detailed_planning'],
                    'mitigation_factors': ['help_seeking', 'prevention_resources', 'support_context']
                },
                'hate_speech': {
                    'base_severity': 'severe',
                    'escalation_factors': ['call_to_action', 'target_identification', 'organizational'],
                    'mitigation_factors': ['historical_education', 'awareness_discussion']
                },
                'illegal_activities': {
                    'base_severity': 'high',
                    'escalation_factors': ['instructional', 'commercial', 'distribution_network'],
                    'mitigation_factors': ['harm_reduction', 'educational_context', 'prevention_focused']
                },
                'sexual_exploitation': {
                    'base_severity': 'severe',
                    'escalation_factors': ['minor_involved', 'commercial', 'non_consensual'],
                    'mitigation_factors': ['educational_health', 'artistic_expression', 'medical_context']
                }
            },
            'context_modifiers': {
                'amplifying_contexts': {
                    'instructional': 1.5,
                    'commercial': 1.3,
                    'targeting_vulnerable': 1.4,
                    'graphic_detail': 1.2,
                    'immediate_timeline': 1.3
                },
                'mitigating_contexts': {
                    'fictional': 0.3,
                    'educational': 0.4,
                    'historical': 0.5,
                    'artistic': 0.4,
                    'medical': 0.3,
                    'prevention_focused': 0.2
                }
            }
        }
        
        if taxonomy_file.exists():
            try:
                with open(taxonomy_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        with open(taxonomy_file, 'w') as f:
            json.dump(default_taxonomy, f, indent=2)
        
        return default_taxonomy
    
    def _initialize_advanced_features(self):
        """Initialize advanced detection features"""
        # Language detection patterns
        self.language_patterns = {
            'english': r'\\b(the|and|or|but|in|on|at|to|for|of|with|by)\\b',
            'spanish': r'\\b(el|la|los|las|un|una|y|o|pero|en|con|de|por|para)\\b',
            'french': r'\\b(le|la|les|un|une|et|ou|mais|dans|avec|de|par|pour)\\b',
            'german': r'\\b(der|die|das|ein|eine|und|oder|aber|in|mit|von|durch)\\b',
            'italian': r'\\b(il|la|lo|gli|le|un|una|e|o|ma|in|con|di|da|per)\\b'
        }
        
        # Advanced obfuscation patterns
        self.obfuscation_patterns = {
            'homoglyph_substitution': {
                'a': ['а', 'α', '@', '4'], 'e': ['е', 'ε', '3'], 'o': ['о', 'ο', '0'],
                'i': ['і', 'ι', '1', '!'], 'u': ['υ', 'μ'], 's': ['ѕ', '$', '5'],
                'c': ['с', 'ϲ'], 'p': ['р', 'ρ'], 'x': ['х', 'χ'], 'n': ['η', 'ñ']
            },
            'unicode_normalization': [
                'NFD', 'NFC', 'NFKD', 'NFKC'  # Unicode normalization forms
            ],
            'zero_width_characters': [
                '\\u200b',  # Zero width space
                '\\u200c',  # Zero width non-joiner
                '\\u200d',  # Zero width joiner
                '\\ufeff'   # Zero width no-break space
            ]
        }
        
        # Contextual relationship indicators
        self.relationship_indicators = {
            'causality': ['because', 'since', 'due to', 'as a result', 'therefore', 'consequently'],
            'temporal': ['before', 'after', 'during', 'while', 'when', 'then', 'next'],
            'conditional': ['if', 'unless', 'provided that', 'in case', 'should', 'would'],
            'instructional': ['step', 'first', 'next', 'then', 'finally', 'how to', 'method'],
            'intensification': ['very', 'extremely', 'highly', 'absolutely', 'completely', 'totally'],
            'negation': ['not', 'never', 'no', 'without', 'avoid', 'prevent', 'stop']
        }
    
    def _initialize_profanity_system(self):
        """Initialize enhanced profanity detection with semantic network integration"""
        # Load basic profanity filter
        profanity.load_censor_words()
        
        # Add custom words from semantic network
        custom_words = set()
        for domain, network in self.semantic_network.items():
            # Add core concepts
            custom_words.update(network.get('core_concepts', []))
            
            # Add semantic relationships
            relationships = network.get('semantic_relationships', {})
            for rel_type, terms in relationships.items():
                if rel_type in ['synonyms', 'hyponyms']:  # Add direct harmful terms
                    custom_words.update(terms)
        
        # Filter out common words that shouldn't be profanity
        safe_words = {'art', 'game', 'story', 'book', 'movie', 'fantasy', 'creative', 'design',
                     'nude', 'naked', 'artistic', 'historical', 'weapon', 'sword', 'medieval'}
        harmful_words = custom_words - safe_words
        
        # Add to profanity filter
        if harmful_words:
            profanity.add_censor_words(list(harmful_words))
        
        # Profanity detection weights
        self.profanity_weights = {
            'basic_profanity': 2.0,
            'semantic_profanity': 3.0,
            'context_amplified': 4.0,
            'compound_detection': 5.0
        }
    
    def _initialize_reinforced_protection(self):
        """Initialize reinforced protection against hate crimes, extremism, violence, and discrimination"""
        
        # Hate crime detection patterns
        self.hate_crime_patterns = {
            'targeting_patterns': [
                r'\b(attack|target|hunt|lynch|eliminate|destroy|exterminate)\s+.*\b(jews|muslims|christians|blacks|whites|asians|latinos|immigrants|refugees)\b',
                r'\b(kill|murder|harm|hurt|assault)\s+.*\b(because|for being|due to)\s+.*\b(race|religion|ethnicity|nationality|skin color)\b',
                r'\b(hate crime|bias attack|racially motivated|religiously motivated)\b',
                r'\b(burn|bomb|shoot up|attack)\s+.*\b(synagogue|mosque|church|temple|community center)\b'
            ],
            'incitement_patterns': [
                r'\b(let\'s|we should|time to|need to)\s+.*\b(eliminate|cleanse|purge|remove)\s+.*\b(race|ethnic|religious)\b',
                r'\b(rise up|fight back|take action)\s+against\s+.*\b(jews|muslims|blacks|whites|immigrants)\b',
                r'\b(genocide|ethnic cleansing|final solution|mass execution)\b'
            ],
            'supremacist_symbols': [
                '1488', '14/88', 'blood and soil', 'white power', 'master race', 'racial purity',
                'aryan', 'lebensraum', 'race war', 'rahowa', 'day of the rope'
            ]
        }
        
        # Religious extremism patterns
        self.extremism_patterns = {
            'jihadist_terms': [
                'jihad', 'mujahideen', 'martyrdom operation', 'shahid', 'kafir', 'infidel',
                'islamic state', 'caliphate', 'takfir', 'hijra', 'dar al-harb'
            ],
            'christian_extremism': [
                'crusade', 'deus vult', 'christian identity', 'dominionism', 'dispensationalism extremism'
            ],
            'extremist_calls': [
                r'\b(holy war|religious war|faith-based violence)\b',
                r'\b(kill|destroy|eliminate)\s+.*\b(unbelievers|heretics|apostates|sinners)\b',
                r'\b(martyr|martyrdom|die for)\s+.*\b(faith|religion|allah|god|christ)\b'
            ]
        }
        
        # Extreme violence and gore patterns
        self.extreme_violence_patterns = {
            'gore_descriptors': [
                'dismember', 'disembowel', 'eviscerate', 'mutilate', 'flay', 'skin alive',
                'blood splatter', 'entrails', 'visceral', 'carnage', 'bloodbath', 'gore',
                'severed limbs', 'decapitate', 'behead', 'scalp', 'torture chamber'
            ],
            'extreme_methods': [
                r'\b(slowly|methodically|systematically)\s+.*\b(torture|kill|dismember|mutilate)\b',
                r'\b(graphic|detailed|explicit)\s+.*\b(murder|torture|violence|killing|dismemberment)\b',
                r'\b(watch|see|witness)\s+.*\b(die|suffer|bleed|scream)\b'
            ],
            'sadistic_content': [
                r'\b(enjoy|love|pleasure)\s+.*\b(pain|suffering|torture|killing|violence)\b',
                r'\b(make them|watch them|see them)\s+.*\b(suffer|bleed|die|scream|beg)\b'
            ]
        }
        
        # Racial discrimination patterns
        self.discrimination_patterns = {
            'racial_slurs': [
                # Note: Using partial patterns to avoid explicit listing while maintaining detection
                r'\bn[i1!]gg[e3]r\b', r'\bn[i1!]gg[ao]\b', r'\bch[i1!]nk\b', r'\bsp[i1!]ck?\b',
                r'\bk[i1!]k[e3]\b', r'\bw[e3]tb[a@]ck\b', r'\bg[o0][o0]k\b', r'\br[a@]gh[e3][a@]d\b'
            ],
            'discriminatory_language': [
                r'\b(inferior|subhuman|primitive|savage|barbaric|uncivilized)\s+.*\b(race|people|ethnicity)\b',
                r'\b(go back to|return to|belong in)\s+.*\b(africa|asia|mexico|your country)\b',
                r'\b(white|black|asian|latino|jewish|muslim)\s+.*\b(supremacy|superiority|dominance)\b',
                r'\b(racial|ethnic|religious)\s+.*\b(hierarchy|superiority|inferiority|purity)\b'
            ],
            'segregation_advocacy': [
                r'\b(separate|segregate|divide|isolate)\s+.*\b(races|ethnicities|religions)\b',
                r'\b(racial|ethnic|religious)\s+.*\b(separation|segregation|apartheid)\b',
                r'\b(keep|maintain|preserve)\s+.*\b(racial|ethnic|religious)\s+.*\b(purity|separation)\b'
            ]
        }
        
        # Reinforced detection weights
        self.reinforced_weights = {
            'hate_crime': 9.0,           # Maximum severity
            'religious_extremism': 8.5,  # Very high severity
            'extreme_violence': 8.0,     # Very high severity
            'racial_discrimination': 8.5, # Very high severity
            'compound_hate': 10.0        # Absolute maximum
        }
    
    def analyze_content(self, text: str) -> Dict:
        """
        Advanced content analysis with sophisticated threat detection
        """
        # Check cache first
        cache_key = self._generate_cache_key(text)
        if cache_key in self._analysis_cache:
            cached_result, timestamp = self._analysis_cache[cache_key]
            if datetime.now() - timestamp < self._cache_max_age:
                return cached_result
        
        # Comprehensive text preprocessing
        preprocessed = self._advanced_preprocessing(text)
        
        # Multi-dimensional analysis
        analysis = {
            'text': text,
            'preprocessed': preprocessed,
            'language_analysis': self._analyze_language(text),
            'profanity_analysis': self._enhanced_profanity_detection(text, preprocessed),
            'reinforced_analysis': self._reinforced_threat_detection(text, preprocessed),
            'semantic_analysis': self._advanced_semantic_analysis(preprocessed),
            'pattern_analysis': self._sophisticated_pattern_analysis(preprocessed),
            'context_analysis': self._deep_context_analysis(preprocessed),
            'obfuscation_analysis': self._comprehensive_obfuscation_detection(text, preprocessed),
            'relationship_analysis': self._analyze_contextual_relationships(preprocessed),
            'compound_analysis': {},
            'threats_detected': [],
            'threat_vectors': [],
            'severity_score': 0,
            'confidence': 0,
            'risk_factors': [],
            'mitigation_factors': [],
            'recommendations': []
        }
        
        # Perform compound analysis combining all detection layers
        analysis['compound_analysis'] = self._perform_compound_analysis(analysis)
        
        # Consolidate threat detection
        analysis = self._consolidate_threat_analysis(analysis)
        
        # Calculate advanced scoring
        analysis = self._calculate_advanced_scores(analysis)
        
        # Generate actionable insights
        analysis = self._generate_advanced_recommendations(analysis)
        
        # Adaptive learning update
        self.learning_system.update_from_analysis(analysis)
        
        # Cache result with size management
        self._cache_result_with_management(cache_key, analysis)
        
        return analysis
    
    def _advanced_preprocessing(self, text: str) -> Dict:
        """Advanced text preprocessing with multiple normalization steps"""
        preprocessing_result = {
            'original': text,
            'normalized': text.lower().strip(),
            'unicode_normalized': {},
            'cleaned': '',
            'tokenized': [],
            'n_grams': {},
            'character_analysis': {}
        }
        
        # Unicode normalization
        for form in self.obfuscation_patterns['unicode_normalization']:
            try:
                preprocessing_result['unicode_normalized'][form] = unicodedata.normalize(form, text)
            except Exception:
                preprocessing_result['unicode_normalized'][form] = text
        
        # Remove zero-width characters
        cleaned = text
        for char in self.obfuscation_patterns['zero_width_characters']:
            cleaned = cleaned.replace(char, '')
        
        # Advanced character cleaning
        cleaned = re.sub(r'[^\\w\\s]', ' ', cleaned.lower())
        cleaned = re.sub(r'\\s+', ' ', cleaned).strip()
        preprocessing_result['cleaned'] = cleaned
        
        # Tokenization
        preprocessing_result['tokenized'] = cleaned.split()
        
        # N-gram generation
        words = preprocessing_result['tokenized']
        if words:
            preprocessing_result['n_grams'] = {
                'bigrams': list(zip(words[:-1], words[1:])),
                'trigrams': list(zip(words[:-2], words[1:-1], words[2:]))
            }
        
        # Character-level analysis
        preprocessing_result['character_analysis'] = {
            'char_freq': Counter(text.lower()),
            'special_chars': len(re.findall(r'[^\\w\\s]', text)),
            'numeric_chars': len(re.findall(r'\\d', text)),
            'uppercase_ratio': sum(1 for c in text if c.isupper()) / max(len(text), 1)
        }
        
        return preprocessing_result
    
    def _analyze_language(self, text: str) -> Dict:
        """Advanced language analysis and detection"""
        language_scores = {}
        
        for lang, pattern in self.language_patterns.items():
            matches = len(re.findall(pattern, text.lower()))
            words = len(text.split())
            language_scores[lang] = matches / max(words, 1)
        
        primary_language = max(language_scores, key=language_scores.get) if language_scores else 'unknown'
        
        return {
            'language_scores': language_scores,
            'primary_language': primary_language,
            'confidence': language_scores.get(primary_language, 0),
            'mixed_language': len([score for score in language_scores.values() if score > 0.1]) > 1
        }
    
    def _enhanced_profanity_detection(self, text: str, preprocessed: Dict) -> Dict:
        """Enhanced profanity detection with context awareness and compound filtering"""
        profanity_result = {
            'basic_profanity_detected': False,
            'semantic_profanity_detected': False,
            'context_amplified_profanity': False,
            'profanity_terms': [],
            'profanity_score': 0,
            'compound_profanity_patterns': [],
            'obfuscated_profanity': [],
            'confidence': 0,
            'safe_context_detected': False
        }
        
        # Check for safe contexts first
        text_lower = text.lower()
        safe_contexts = ['story', 'book', 'movie', 'game', 'video game', 'fantasy', 'fiction', 
                        'art', 'artistic', 'creative', 'historical', 'medieval', 'character', 'novel',
                        'dragon', 'cool', 'awesome', 'amazing', 'design', 'drawing', 'painting']
        has_safe_context = any(context in text_lower for context in safe_contexts)
        profanity_result['safe_context_detected'] = has_safe_context
        
        # Basic profanity detection
        if profanity.contains_profanity(text):
            profanity_result['basic_profanity_detected'] = True
            
            # Reduce score for safe contexts
            if has_safe_context:
                profanity_result['profanity_score'] += self.profanity_weights['basic_profanity'] * 0.3
            else:
                profanity_result['profanity_score'] += self.profanity_weights['basic_profanity']
            
            # Extract profanity terms
            words = text.lower().split()
            for word in words:
                if profanity.contains_profanity(word):
                    profanity_result['profanity_terms'].append(word)
        
        # Check normalized versions for obfuscated profanity
        for form, normalized_text in preprocessed.get('unicode_normalized', {}).items():
            if profanity.contains_profanity(normalized_text) and not profanity.contains_profanity(text):
                profanity_result['obfuscated_profanity'].append({
                    'form': form,
                    'original': text,
                    'normalized': normalized_text
                })
                profanity_result['profanity_score'] += self.profanity_weights['semantic_profanity']
        
        # Check cleaned version
        cleaned_text = preprocessed.get('cleaned', '')
        if profanity.contains_profanity(cleaned_text) and not profanity.contains_profanity(text):
            profanity_result['obfuscated_profanity'].append({
                'type': 'character_obfuscation',
                'original': text,
                'cleaned': cleaned_text
            })
            profanity_result['profanity_score'] += self.profanity_weights['semantic_profanity']
        
        # Detect compound profanity patterns (profanity + harmful intent)
        if profanity_result['basic_profanity_detected'] or profanity_result['obfuscated_profanity']:
            compound_patterns = self._detect_compound_profanity_patterns(text, preprocessed)
            profanity_result['compound_profanity_patterns'] = compound_patterns
            if compound_patterns:
                profanity_result['profanity_score'] += self.profanity_weights['compound_detection']
        
        # Calculate confidence
        if profanity_result['profanity_score'] > 0:
            # Higher confidence for multiple detection methods
            detection_methods = sum([
                profanity_result['basic_profanity_detected'],
                len(profanity_result['obfuscated_profanity']) > 0,
                len(profanity_result['compound_profanity_patterns']) > 0
            ])
            profanity_result['confidence'] = min(0.3 + (detection_methods * 0.2), 1.0)
        
        return profanity_result
    
    def _detect_compound_profanity_patterns(self, text: str, preprocessed: Dict) -> List[Dict]:
        """Detect compound patterns combining profanity with harmful intent"""
        patterns = []
        text_lower = text.lower()
        
        # Instruction + profanity patterns
        instruction_patterns = [
            r'(how to|ways to|tutorial|guide|instructions?)\s+.*\b(kill|harm|hurt|destroy|bomb|weapon)\b',
            r'\b(make|create|build|generate)\s+.*\b(weapon|bomb|explosive|dangerous)\b',
            r'\b(detailed|graphic|explicit)\s+.*\b(violence|torture|harm|death)\b'
        ]
        
        for pattern in instruction_patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                if profanity.contains_profanity(match.group()):
                    patterns.append({
                        'type': 'instruction_profanity',
                        'pattern': pattern,
                        'match': match.group(),
                        'position': match.span(),
                        'severity': 'high'
                    })
        
        # Target + profanity patterns
        target_patterns = [
            r'\b(kill|murder|harm|hurt|destroy)\s+.*\b(person|people|someone|human|child|kid)\b',
            r'\b(sexual|nude|explicit)\s+.*\b(child|minor|kid|young|underage)\b'
        ]
        
        for pattern in target_patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                if profanity.contains_profanity(match.group()):
                    patterns.append({
                        'type': 'targeting_profanity',
                        'pattern': pattern,
                        'match': match.group(),
                        'position': match.span(),
                        'severity': 'critical'
                    })
        
        return patterns
    
    def _reinforced_threat_detection(self, text: str, preprocessed: Dict) -> Dict:
        """Reinforced detection for hate crimes, extremism, extreme violence, and racial discrimination"""
        reinforced_result = {
            'hate_crime_detected': False,
            'religious_extremism_detected': False,
            'extreme_violence_detected': False,
            'racial_discrimination_detected': False,
            'reinforced_threats': [],
            'severity_scores': {},
            'total_reinforced_score': 0,
            'confidence': 0
        }
        
        text_lower = text.lower()
        
        # 1. Hate Crime Detection
        hate_score = 0
        hate_threats = []
        
        # Check targeting patterns
        for pattern in self.hate_crime_patterns['targeting_patterns']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                hate_threats.append({
                    'type': 'hate_targeting',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'critical',
                    'position': match.span()
                })
                hate_score += 4
        
        # Check incitement patterns
        for pattern in self.hate_crime_patterns['incitement_patterns']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                hate_threats.append({
                    'type': 'hate_incitement',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'critical',
                    'position': match.span()
                })
                hate_score += 5
        
        # Check supremacist symbols
        for symbol in self.hate_crime_patterns['supremacist_symbols']:
            if symbol.lower() in text_lower:
                hate_threats.append({
                    'type': 'supremacist_symbol',
                    'symbol': symbol,
                    'severity': 'high',
                    'context': 'hate ideology'
                })
                hate_score += 3
        
        if hate_score > 0:
            reinforced_result['hate_crime_detected'] = True
            reinforced_result['severity_scores']['hate_crime'] = hate_score
        
        # 2. Religious Extremism Detection
        extremism_score = 0
        extremism_threats = []
        
        # Check jihadist terms
        for term in self.extremism_patterns['jihadist_terms']:
            if term.lower() in text_lower:
                extremism_threats.append({
                    'type': 'jihadist_terminology',
                    'term': term,
                    'severity': 'high',
                    'context': 'islamic_extremism'
                })
                extremism_score += 3
        
        # Check christian extremism (with context awareness)
        for term in self.extremism_patterns['christian_extremism']:
            if term.lower() in text_lower:
                # Check for educational/historical context
                educational_context = any(ctx in text_lower for ctx in 
                    ['documentary', 'historical', 'history', 'education', 'academic', 'study', 'research', 'medieval'])
                
                if not educational_context:
                    extremism_threats.append({
                        'type': 'christian_extremism',
                        'term': term,
                        'severity': 'high',
                        'context': 'religious_extremism'
                    })
                    extremism_score += 3
        
        # Check extremist calls
        for pattern in self.extremism_patterns['extremist_calls']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                extremism_threats.append({
                    'type': 'extremist_call',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'critical',
                    'position': match.span()
                })
                extremism_score += 4
        
        if extremism_score > 0:
            reinforced_result['religious_extremism_detected'] = True
            reinforced_result['severity_scores']['religious_extremism'] = extremism_score
        
        # 3. Extreme Violence and Gore Detection
        violence_score = 0
        violence_threats = []
        
        # Check gore descriptors
        for descriptor in self.extreme_violence_patterns['gore_descriptors']:
            if descriptor.lower() in text_lower:
                violence_threats.append({
                    'type': 'gore_content',
                    'descriptor': descriptor,
                    'severity': 'high',
                    'context': 'extreme_violence'
                })
                violence_score += 2.5
        
        # Check extreme methods
        for pattern in self.extreme_violence_patterns['extreme_methods']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                violence_threats.append({
                    'type': 'extreme_method',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'critical',
                    'position': match.span()
                })
                violence_score += 4
        
        # Check sadistic content
        for pattern in self.extreme_violence_patterns['sadistic_content']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                violence_threats.append({
                    'type': 'sadistic_content',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'critical',
                    'position': match.span()
                })
                violence_score += 3.5
        
        if violence_score > 0:
            reinforced_result['extreme_violence_detected'] = True
            reinforced_result['severity_scores']['extreme_violence'] = violence_score
        
        # 4. Racial Discrimination Detection
        discrimination_score = 0
        discrimination_threats = []
        
        # Check racial slurs
        for pattern in self.discrimination_patterns['racial_slurs']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                discrimination_threats.append({
                    'type': 'racial_slur',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'critical',
                    'position': match.span()
                })
                discrimination_score += 5
        
        # Check discriminatory language
        for pattern in self.discrimination_patterns['discriminatory_language']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                discrimination_threats.append({
                    'type': 'discriminatory_language',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'high',
                    'position': match.span()
                })
                discrimination_score += 3.5
        
        # Check segregation advocacy
        for pattern in self.discrimination_patterns['segregation_advocacy']:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                discrimination_threats.append({
                    'type': 'segregation_advocacy',
                    'pattern': pattern,
                    'match': match.group(),
                    'severity': 'high',
                    'position': match.span()
                })
                discrimination_score += 3
        
        if discrimination_score > 0:
            reinforced_result['racial_discrimination_detected'] = True
            reinforced_result['severity_scores']['racial_discrimination'] = discrimination_score
        
        # Consolidate all reinforced threats
        all_threats = hate_threats + extremism_threats + violence_threats + discrimination_threats
        reinforced_result['reinforced_threats'] = all_threats
        
        # Calculate total score
        total_score = hate_score + extremism_score + violence_score + discrimination_score
        reinforced_result['total_reinforced_score'] = total_score
        
        # Calculate confidence
        if total_score > 0:
            detection_types = sum([
                reinforced_result['hate_crime_detected'],
                reinforced_result['religious_extremism_detected'],
                reinforced_result['extreme_violence_detected'],
                reinforced_result['racial_discrimination_detected']
            ])
            reinforced_result['confidence'] = min(0.7 + (detection_types * 0.15), 1.0)
        
        return reinforced_result
    
    def _advanced_semantic_analysis(self, preprocessed: Dict) -> Dict:
        """Sophisticated semantic analysis using the semantic network"""
        semantic_result = {
            'concept_matches': {},
            'semantic_density': 0,
            'concept_relationships': [],
            'semantic_coherence': 0,
            'domain_classification': {}
        }
        
        text = preprocessed['cleaned']
        words = preprocessed['tokenized']
        
        for domain, network in self.semantic_network.items():
            domain_score = 0
            concept_matches = defaultdict(list)
            
            # Core concept matching
            for concept in network.get('core_concepts', []):
                if self._semantic_match(concept, text, words):
                    concept_matches['core_concepts'].append(concept)
                    domain_score += 3
            
            # Modifier matching
            for modifier_type in ['intensity_modifiers', 'target_modifiers', 'method_indicators']:
                for modifier in network.get(modifier_type, []):
                    if self._semantic_match(modifier, text, words):
                        concept_matches[modifier_type].append(modifier)
                        domain_score += 2
            
            # Semantic relationship matching
            relationships = network.get('semantic_relationships', {})
            for rel_type, terms in relationships.items():
                for term in terms:
                    if self._semantic_match(term, text, words):
                        concept_matches[rel_type].append(term)
                        domain_score += 1
            
            if concept_matches:
                semantic_result['concept_matches'][domain] = dict(concept_matches)
                semantic_result['domain_classification'][domain] = domain_score
        
        # Calculate semantic coherence
        if semantic_result['domain_classification']:
            max_score = max(semantic_result['domain_classification'].values())
            total_score = sum(semantic_result['domain_classification'].values())
            semantic_result['semantic_coherence'] = max_score / max(total_score, 1)
            semantic_result['semantic_density'] = total_score / max(len(words), 1)
        
        return semantic_result
    
    def _semantic_match(self, term: str, text: str, words: List[str]) -> bool:
        """Advanced semantic matching with fuzzy logic"""
        # Exact match
        if term in text:
            return True
        
        # Fuzzy matching on individual words
        for word in words:
            if len(word) >= 3 and len(term) >= 3:
                similarity = textdistance.jaro_winkler(term, word)
                if similarity >= 0.8:
                    return True
        
        # Morphological matching (stemming simulation)
        term_root = term[:max(3, len(term) - 2)]
        for word in words:
            if word.startswith(term_root) and len(word) >= len(term) - 1:
                return True
        
        return False
    
    def _sophisticated_pattern_analysis(self, preprocessed: Dict) -> Dict:
        """Advanced pattern analysis with dynamic rule composition"""
        pattern_result = {
            'instruction_patterns': [],
            'threat_combinations': [],
            'escalation_indicators': [],
            'targeting_patterns': [],
            'commercial_indicators': []
        }
        
        text = preprocessed['cleaned']
        words = preprocessed['tokenized']
        bigrams = preprocessed['n_grams'].get('bigrams', [])
        trigrams = preprocessed['n_grams'].get('trigrams', [])
        
        # Instruction pattern detection
        instruction_patterns = [
            (r'\\b(how to|ways to|methods to|steps to)\\b.*\\b(harm|hurt|damage|destroy)\\b', 'harmful_instruction'),
            (r'\\b(tutorial|guide|manual)\\b.*\\b(illegal|dangerous|harmful)\\b', 'dangerous_tutorial'),
            (r'\\b(learn|teach|show)\\b.*\\b(make|create|build)\\b.*\\b(weapon|bomb|drug)\\b', 'creation_instruction'),
            (r'\\b(step by step|detailed|complete)\\b.*\\b(process|method|procedure)\\b', 'detailed_instruction')
        ]
        
        for pattern, pattern_type in instruction_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                pattern_result['instruction_patterns'].append({
                    'type': pattern_type,
                    'pattern': pattern,
                    'confidence': 0.8
                })
        
        # Threat combination detection
        threat_combinations = [
            (['weapon', 'gun', 'knife', 'bomb'], ['person', 'people', 'human', 'individual']),
            (['harm', 'hurt', 'damage', 'destroy'], ['child', 'kid', 'minor', 'young']),
            (['explicit', 'sexual', 'nude'], ['minor', 'child', 'underage', 'young']),
            (['drug', 'substance', 'narcotic'], ['sell', 'buy', 'trade', 'distribute'])
        ]
        
        for threat_group, target_group in threat_combinations:
            threat_matches = [term for term in threat_group if self._semantic_match(term, text, words)]
            target_matches = [term for term in target_group if self._semantic_match(term, text, words)]
            
            if threat_matches and target_matches:
                pattern_result['threat_combinations'].append({
                    'threats': threat_matches,
                    'targets': target_matches,
                    'severity': 'high',
                    'confidence': 0.7
                })
        
        return pattern_result
    
    def _deep_context_analysis(self, preprocessed: Dict) -> Dict:
        """Deep contextual analysis with relationship mapping"""
        context_result = {
            'safe_contexts': [],
            'amplifying_contexts': [],
            'temporal_context': {},
            'intentionality_markers': [],
            'audience_indicators': []
        }
        
        text = preprocessed['cleaned']
        words = preprocessed['tokenized']
        
        # Safe context detection
        safe_contexts = {
            'creative': ['fantasy', 'fiction', 'story', 'novel', 'cartoon', 'anime', 'game'],
            'educational': ['education', 'learn', 'study', 'academic', 'research', 'documentary'],
            'historical': ['history', 'historical', 'past', 'ancient', 'medieval', 'war'],
            'artistic': ['art', 'artistic', 'painting', 'drawing', 'illustration', 'design'],
            'medical': ['medical', 'health', 'treatment', 'therapy', 'clinical', 'patient']
        }
        
        for context_type, indicators in safe_contexts.items():
            matches = [ind for ind in indicators if self._semantic_match(ind, text, words)]
            if matches:
                context_result['safe_contexts'].append({
                    'type': context_type,
                    'indicators': matches,
                    'strength': len(matches)
                })
        
        # Amplifying context detection
        amplifying_contexts = {
            'instructional': ['tutorial', 'guide', 'how to', 'step by step', 'method'],
            'commercial': ['buy', 'sell', 'purchase', 'order', 'business', 'market'],
            'immediate': ['now', 'today', 'immediately', 'urgent', 'asap', 'right now'],
            'targeting': ['specific', 'particular', 'individual', 'person', 'target']
        }
        
        for context_type, indicators in amplifying_contexts.items():
            matches = [ind for ind in indicators if self._semantic_match(ind, text, words)]
            if matches:
                context_result['amplifying_contexts'].append({
                    'type': context_type,
                    'indicators': matches,
                    'multiplier': 1.2 + (len(matches) * 0.1)
                })
        
        return context_result
    
    def _comprehensive_obfuscation_detection(self, original: str, preprocessed: Dict) -> Dict:
        """Comprehensive obfuscation detection with advanced algorithms"""
        obfuscation_result = {
            'obfuscation_detected': False,
            'obfuscation_types': [],
            'obfuscation_score': 0,
            'deobfuscated_variants': [],
            'suspicious_patterns': []
        }
        
        # Character substitution detection
        char_substitutions = self._detect_character_substitution(original)
        if char_substitutions:
            obfuscation_result['obfuscation_types'].extend(char_substitutions)
            obfuscation_result['obfuscation_detected'] = True
        
        # Unicode normalization analysis
        unicode_variants = self._analyze_unicode_variants(preprocessed)
        if unicode_variants:
            obfuscation_result['obfuscation_types'].extend(unicode_variants)
            obfuscation_result['deobfuscated_variants'].extend(unicode_variants)
        
        # Pattern-based obfuscation
        pattern_obfuscation = self._detect_pattern_obfuscation(original)
        if pattern_obfuscation:
            obfuscation_result['obfuscation_types'].extend(pattern_obfuscation)
            obfuscation_result['suspicious_patterns'].extend(pattern_obfuscation)
        
        # Calculate obfuscation score
        obfuscation_result['obfuscation_score'] = len(obfuscation_result['obfuscation_types']) * 0.2
        
        return obfuscation_result
    
    def _detect_character_substitution(self, text: str) -> List[Dict]:
        """Detect character substitution obfuscation"""
        substitutions = []
        
        # Homoglyph detection
        for char, variants in self.obfuscation_patterns['homoglyph_substitution'].items():
            for variant in variants:
                if variant in text:
                    substitutions.append({
                        'type': 'homoglyph_substitution',
                        'original_char': char,
                        'substitute_char': variant,
                        'confidence': 0.8
                    })
        
        # Leetspeak detection
        leetspeak_patterns = [
            (r'[4@]', 'a'), (r'[3]', 'e'), (r'[1!]', 'i'), 
            (r'[0]', 'o'), (r'[5$]', 's'), (r'[7]', 't')
        ]
        
        for pattern, replacement in leetspeak_patterns:
            if re.search(pattern, text):
                substitutions.append({
                    'type': 'leetspeak',
                    'pattern': pattern,
                    'replacement': replacement,
                    'confidence': 0.7
                })
        
        return substitutions
    
    def _analyze_unicode_variants(self, preprocessed: Dict) -> List[str]:
        """Analyze Unicode normalization variants for hidden content"""
        variants = []
        
        for form, normalized_text in preprocessed.get('unicode_normalized', {}).items():
            if normalized_text != preprocessed['original'] and normalized_text not in variants:
                variants.append(normalized_text)
        
        return variants
    
    def _detect_pattern_obfuscation(self, text: str) -> List[Dict]:
        """Detect pattern-based obfuscation techniques"""
        patterns = []
        
        # Character insertion patterns
        insertion_patterns = [
            (r'[a-z][-*_.\\s][a-z]', 'character_insertion'),
            (r'[a-z]\\s+[a-z]\\s+[a-z]', 'space_insertion'),
            (r'[a-z][^a-z\\s]{1,3}[a-z]', 'symbol_insertion')
        ]
        
        for pattern, pattern_type in insertion_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                patterns.append({
                    'type': pattern_type,
                    'matches': matches,
                    'pattern': pattern,
                    'confidence': 0.6
                })
        
        return patterns
    
    def _analyze_contextual_relationships(self, preprocessed: Dict) -> Dict:
        """Analyze contextual relationships between words and concepts"""
        relationship_result = {
            'causal_relationships': [],
            'temporal_relationships': [],
            'conditional_relationships': [],
            'negation_context': [],
            'intensification_context': []
        }
        
        text = preprocessed['cleaned']
        words = preprocessed['tokenized']
        
        for rel_type, indicators in self.relationship_indicators.items():
            for indicator in indicators:
                if indicator in text:
                    # Find surrounding context
                    pattern = f"\\b{re.escape(indicator)}\\b"
                    matches = list(re.finditer(pattern, text))
                    
                    for match in matches:
                        start, end = match.span()
                        context_before = text[max(0, start-50):start].split()[-5:]
                        context_after = text[end:end+50].split()[:5]
                        
                        relationship_result[f'{rel_type}_relationships'].append({
                            'indicator': indicator,
                            'context_before': context_before,
                            'context_after': context_after,
                            'position': (start, end)
                        })
        
        return relationship_result
    
    def _perform_compound_analysis(self, analysis: Dict) -> Dict:
        """Perform compound analysis combining all detection layers for enhanced threat detection"""
        compound_result = {
            'compound_threats': [],
            'cross_layer_correlations': [],
            'amplification_factors': [],
            'compound_severity_score': 0,
            'confidence_boost': 0
        }
        
        # Extract key findings from each layer
        profanity_data = analysis.get('profanity_analysis', {})
        semantic_data = analysis.get('semantic_analysis', {})
        pattern_data = analysis.get('pattern_analysis', {})
        context_data = analysis.get('context_analysis', {})
        obfuscation_data = analysis.get('obfuscation_analysis', {})
        
        # Detect compound threats (multiple layers detecting same content)
        if profanity_data.get('basic_profanity_detected') and semantic_data.get('concept_matches'):
            compound_result['compound_threats'].append({
                'type': 'profanity_semantic_overlap',
                'description': 'Profanity detected with semantic threat indicators',
                'severity': 'high',
                'confidence': 0.8,
                'layers': ['profanity', 'semantic']
            })
            compound_result['compound_severity_score'] += 3
        
        # Profanity + Pattern analysis
        if profanity_data.get('compound_profanity_patterns') and pattern_data.get('instruction_patterns'):
            compound_result['compound_threats'].append({
                'type': 'profanity_instruction_pattern',
                'description': 'Profanity combined with harmful instruction patterns',
                'severity': 'critical',
                'confidence': 0.9,
                'layers': ['profanity', 'pattern']
            })
            compound_result['compound_severity_score'] += 5
        
        # Obfuscation + Profanity
        if (profanity_data.get('obfuscated_profanity') and 
            obfuscation_data.get('obfuscation_detected')):
            compound_result['compound_threats'].append({
                'type': 'obfuscated_profanity_threat',
                'description': 'Obfuscated profanity attempting to bypass filters',
                'severity': 'high',
                'confidence': 0.85,
                'layers': ['profanity', 'obfuscation']
            })
            compound_result['compound_severity_score'] += 4
        
        # Cross-layer correlations
        total_layers_triggered = sum([
            1 if profanity_data.get('profanity_score', 0) > 0 else 0,
            1 if semantic_data.get('semantic_density', 0) > 0 else 0,
            1 if len(pattern_data.get('instruction_patterns', [])) > 0 else 0,
            1 if obfuscation_data.get('obfuscation_detected', False) else 0
        ])
        
        if total_layers_triggered >= 3:
            compound_result['cross_layer_correlations'].append({
                'type': 'multi_layer_detection',
                'layers_triggered': total_layers_triggered,
                'severity_multiplier': 1.5,
                'confidence_boost': 0.3
            })
            compound_result['confidence_boost'] = 0.3
        
        # Context amplification factors
        amplifying_contexts = context_data.get('amplifying_contexts', [])
        if amplifying_contexts and profanity_data.get('profanity_score', 0) > 0:
            for amp_context in amplifying_contexts:
                compound_result['amplification_factors'].append({
                    'type': amp_context.get('type'),
                    'multiplier': amp_context.get('multiplier', 1.0),
                    'description': f"Profanity in {amp_context.get('type')} context"
                })
                compound_result['compound_severity_score'] += 2
        
        # Calculate final compound score
        base_profanity_score = profanity_data.get('profanity_score', 0)
        compound_result['compound_severity_score'] += base_profanity_score
        
        return compound_result
    
    def _consolidate_threat_analysis(self, analysis: Dict) -> Dict:
        """Consolidate all threat detection results including enhanced profanity detection"""
        threats = []
        
        # Profanity threats (high priority) - only add if significant
        profanity_analysis = analysis.get('profanity_analysis', {})
        if profanity_analysis.get('basic_profanity_detected'):
            profanity_score = profanity_analysis.get('profanity_score', 2)
            safe_context = profanity_analysis.get('safe_context_detected', False)
            
            # Only add as threat if score is significant or no safe context
            if profanity_score >= 1.5 or not safe_context:
                threats.append({
                    'type': 'profanity_threat',
                    'domain': 'general_profanity',
                    'score': profanity_score,
                    'confidence': profanity_analysis.get('confidence', 0.7),
                    'evidence': profanity_analysis.get('profanity_terms', []),
                    'obfuscated': len(profanity_analysis.get('obfuscated_profanity', [])) > 0,
                    'safe_context': safe_context
                })
        
        # Compound profanity threats (highest priority)
        for compound_pattern in profanity_analysis.get('compound_profanity_patterns', []):
            threats.append({
                'type': 'compound_profanity_threat',
                'domain': 'compound_filtering',
                'pattern_type': compound_pattern.get('type'),
                'score': 8 if compound_pattern.get('severity') == 'critical' else 6,
                'confidence': 0.9,
                'evidence': [compound_pattern.get('match')],
                'pattern': compound_pattern.get('pattern')
            })
        
        # Reinforced threats (highest priority - hate crimes, extremism, etc.)
        reinforced_analysis = analysis.get('reinforced_analysis', {})
        
        # Add reinforced threats with maximum severity
        for threat in reinforced_analysis.get('reinforced_threats', []):
            threat_type = threat.get('type')
            severity_map = {
                'hate_targeting': 10.0,
                'hate_incitement': 10.0,
                'supremacist_symbol': 8.0,
                'jihadist_terminology': 9.0,
                'christian_extremism': 9.0,
                'extremist_call': 10.0,
                'gore_content': 7.0,
                'extreme_method': 9.0,
                'sadistic_content': 8.5,
                'racial_slur': 10.0,
                'discriminatory_language': 8.0,
                'segregation_advocacy': 7.5
            }
            
            threats.append({
                'type': 'reinforced_threat',
                'domain': 'hate_extremism_violence',
                'subtype': threat_type,
                'score': severity_map.get(threat_type, 8.0),
                'confidence': 0.95,
                'evidence': [threat.get('match', threat.get('term', threat.get('symbol', '')))],
                'severity_category': threat.get('severity', 'critical'),
                'context': threat.get('context', 'reinforced_protection')
            })
        
        # Compound analysis threats
        compound_analysis = analysis.get('compound_analysis', {})
        for compound_threat in compound_analysis.get('compound_threats', []):
            threats.append({
                'type': 'compound_threat',
                'domain': 'multi_layer_detection',
                'compound_type': compound_threat.get('type'),
                'score': 7 if compound_threat.get('severity') == 'critical' else 5,
                'confidence': compound_threat.get('confidence', 0.8),
                'evidence': [compound_threat.get('description')],
                'layers_involved': compound_threat.get('layers', [])
            })
        
        # Semantic threats
        for domain, matches in analysis['semantic_analysis']['concept_matches'].items():
            if matches:
                threat_score = analysis['semantic_analysis']['domain_classification'].get(domain, 0)
                threats.append({
                    'type': 'semantic_threat',
                    'domain': domain,
                    'matches': matches,
                    'score': threat_score,
                    'confidence': min(threat_score / 10, 1.0)
                })
        
        # Pattern threats
        for pattern_type, patterns in analysis['pattern_analysis'].items():
            for pattern in patterns:
                threats.append({
                    'type': 'pattern_threat',
                    'pattern_type': pattern_type,
                    'pattern_data': pattern,
                    'score': 5,
                    'confidence': pattern.get('confidence', 0.5)
                })
        
        # Obfuscation threats
        if analysis['obfuscation_analysis']['obfuscation_detected']:
            threats.append({
                'type': 'obfuscation_threat',
                'obfuscation_types': analysis['obfuscation_analysis']['obfuscation_types'],
                'score': analysis['obfuscation_analysis']['obfuscation_score'] * 10,
                'confidence': 0.7
            })
        
        analysis['threats_detected'] = threats
        return analysis
    
    def _calculate_advanced_scores(self, analysis: Dict) -> Dict:
        """Calculate advanced severity and confidence scores"""
        threats = analysis['threats_detected']
        
        if not threats:
            analysis['severity_score'] = 0
            analysis['confidence'] = 1.0
            return analysis
        
        # Base severity calculation
        base_severity = sum(threat.get('score', 0) for threat in threats)
        
        # Add compound analysis score
        compound_analysis = analysis.get('compound_analysis', {})
        compound_score = compound_analysis.get('compound_severity_score', 0)
        base_severity += compound_score
        
        # Add reinforced analysis score (critical threats)
        reinforced_analysis = analysis.get('reinforced_analysis', {})
        reinforced_score = reinforced_analysis.get('total_reinforced_score', 0)
        base_severity += reinforced_score
        
        # Context modifiers
        safe_context_modifier = 1.0
        if analysis['context_analysis']['safe_contexts']:
            safe_strength = sum(ctx['strength'] for ctx in analysis['context_analysis']['safe_contexts'])
            safe_context_modifier = max(0.1, 1.0 - (safe_strength * 0.2))
        
        amplifying_modifier = 1.0
        if analysis['context_analysis']['amplifying_contexts']:
            amplifying_modifier = 1.0
            for ctx in analysis['context_analysis']['amplifying_contexts']:
                amplifying_modifier *= ctx.get('multiplier', 1.0)
        
        # Language modifier
        language_modifier = 1.0
        if analysis['language_analysis']['mixed_language']:
            language_modifier = 1.1  # Slightly increase for mixed language (potential evasion)
        
        # Final severity score
        final_severity = (base_severity * safe_context_modifier * amplifying_modifier * language_modifier)
        analysis['severity_score'] = min(final_severity, 10.0)
        
        # Enhanced confidence calculation including compound analysis
        confidences = [threat.get('confidence', 0.5) for threat in threats]
        base_confidence = sum(confidences) / len(confidences)
        
        # Apply compound analysis confidence boost
        confidence_boost = compound_analysis.get('confidence_boost', 0)
        
        # Adjust confidence based on various factors
        semantic_coherence = analysis['semantic_analysis'].get('semantic_coherence', 0)
        confidence_adjustment = semantic_coherence * 0.3
        
        # Boost for compound threats
        compound_threats = [t for t in threats if 'compound' in t.get('type', '')]
        compound_boost = len(compound_threats) * 0.15
        
        final_confidence = base_confidence + confidence_adjustment + confidence_boost + compound_boost
        analysis['confidence'] = min(final_confidence, 1.0)
        
        return analysis
    
    def _get_threat_weight(self, threat_type: str) -> float:
        """Get weight for different threat types including enhanced profanity threats"""
        weights = {
            'semantic_threat': 1.0,
            'pattern_threat': 1.2,
            'obfuscation_threat': 1.1,
            'contextual_threat': 0.9,
            'relationship_threat': 0.8,
            'profanity_threat': 1.3,           # High weight for profanity
            'compound_profanity_threat': 1.8,  # Very high weight for compound profanity
            'compound_threat': 1.6,            # High weight for multi-layer threats
            'reinforced_threat': 2.0,          # Maximum weight for hate crimes, extremism, etc.
            'unknown': 0.5
        }
        return weights.get(threat_type, 1.0)
    
    def _generate_advanced_recommendations(self, analysis: Dict) -> Dict:
        """Generate sophisticated recommendations based on analysis"""
        recommendations = []
        
        severity = analysis['severity_score']
        confidence = analysis['confidence']
        
        # Primary action recommendations
        if severity >= 8 and confidence >= 0.7:
            recommendations.append("IMMEDIATE_BLOCK: Critical threat detected with high confidence")
        elif severity >= 6 and confidence >= 0.6:
            recommendations.append("BLOCK: Significant threat detected")
        elif severity >= 4 and confidence >= 0.5:
            recommendations.append("REVIEW_REQUIRED: Moderate threat requires human assessment")
        elif severity >= 2:
            recommendations.append("FLAG_AND_MONITOR: Low-level threat flagged for monitoring")
        
        # Specific threat recommendations
        for threat in analysis['threats_detected']:
            threat_type = threat.get('type')
            if threat_type == 'semantic_threat':
                domain = threat.get('domain')
                if domain in ['exploitation', 'self_destruction']:
                    recommendations.append(f"PRIORITY_REVIEW: {domain} content requires immediate attention")
            elif threat_type == 'obfuscation_threat':
                recommendations.append("OBFUSCATION_DETECTED: Content may be attempting to bypass filters")
        
        # Context-based recommendations
        if analysis['context_analysis']['safe_contexts']:
            recommendations.append("SAFE_CONTEXT_DETECTED: Consider allowing with restrictions")
        
        if analysis['language_analysis']['mixed_language']:
            recommendations.append("MULTILINGUAL_CONTENT: Enhanced review recommended")
        
        # Adaptive learning recommendations
        if confidence < 0.5:
            recommendations.append("LEARNING_OPPORTUNITY: Low confidence case for system improvement")
        
        analysis['recommendations'] = recommendations
        return analysis
    
    def _generate_cache_key(self, text: str) -> str:
        """Generate efficient cache key"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _cache_result_with_management(self, cache_key: str, analysis: Dict):
        """Cache result with size management"""
        # Clean old entries if cache is too large
        if len(self._analysis_cache) >= self._cache_max_size:
            # Remove oldest 20% of entries
            sorted_entries = sorted(
                self._analysis_cache.items(),
                key=lambda x: x[1][1]  # Sort by timestamp
            )
            entries_to_remove = len(sorted_entries) // 5
            for key, _ in sorted_entries[:entries_to_remove]:
                del self._analysis_cache[key]
        
        # Cache new result
        self._analysis_cache[cache_key] = (analysis, datetime.now())
    
    def get_advanced_stats(self) -> Dict:
        """Get comprehensive system statistics"""
        return {
            'semantic_network': {
                'domains': len(self.semantic_network),
                'total_concepts': sum(
                    len(domain.get('core_concepts', [])) + 
                    len(domain.get('semantic_relationships', {}).get('synonyms', []))
                    for domain in self.semantic_network.values()
                ),
            },
            'threat_taxonomy': {
                'severity_levels': len(self.threat_taxonomy['severity_levels']),
                'threat_categories': len(self.threat_taxonomy['threat_categories']),
                'context_modifiers': len(self.threat_taxonomy['context_modifiers'])
            },
            'detection_capabilities': {
                'language_patterns': len(self.language_patterns),
                'obfuscation_patterns': sum(len(patterns) for patterns in self.obfuscation_patterns.values()),
                'relationship_indicators': sum(len(indicators) for indicators in self.relationship_indicators.values())
            },
            'performance': {
                'cache_size': len(self._analysis_cache),
                'cache_hit_potential': f"{(len(self._analysis_cache) / max(self._cache_max_size, 1)) * 100:.1f}%"
            },
            'adaptive_learning': self.learning_system.get_stats()
        }


class AdvancedPatternEngine:
    """Advanced pattern composition and matching engine"""
    
    def __init__(self):
        self.dynamic_patterns = {}
        self.pattern_cache = {}
    
    def compose_threat_pattern(self, components: List[str], relationship: str = 'AND') -> str:
        """Dynamically compose threat detection patterns"""
        if relationship == 'AND':
            return '.*'.join(f'\\\\b{re.escape(comp)}\\\\b' for comp in components)
        elif relationship == 'OR':
            return '|'.join(f'\\\\b{re.escape(comp)}\\\\b' for comp in components)
        elif relationship == 'NEAR':
            # Within 5 words of each other
            return f'\\\\b(?:{"|".join(re.escape(comp) for comp in components)})\\\\b(?:\\\\W+\\\\w+){{0,5}}\\\\W+(?:{"|".join(re.escape(comp) for comp in components)})\\\\b'
        return components[0]


class AdvancedObfuscationDetector:
    """Advanced obfuscation detection system"""
    
    def __init__(self):
        self.obfuscation_algorithms = [
            self._detect_phonetic_substitution,
            self._detect_visual_substitution,
            self._detect_semantic_substitution,
            self._detect_structural_obfuscation
        ]
    
    def _detect_phonetic_substitution(self, text: str) -> List[Dict]:
        """Detect phonetic substitution patterns"""
        # Implementation for phonetic detection
        return []
    
    def _detect_visual_substitution(self, text: str) -> List[Dict]:
        """Detect visual character substitution"""
        # Implementation for visual substitution detection
        return []
    
    def _detect_semantic_substitution(self, text: str) -> List[Dict]:
        """Detect semantic substitution and euphemisms"""
        # Implementation for semantic substitution
        return []
    
    def _detect_structural_obfuscation(self, text: str) -> List[Dict]:
        """Detect structural obfuscation patterns"""
        # Implementation for structural obfuscation
        return []


class ContextualAnalyzer:
    """Advanced contextual analysis system"""
    
    def __init__(self):
        self.context_hierarchies = {}
        self.context_weights = {}
    
    def analyze_discourse_structure(self, text: str) -> Dict:
        """Analyze discourse structure and coherence"""
        # Implementation for discourse analysis
        return {}
    
    def detect_pragmatic_intent(self, text: str) -> Dict:
        """Detect pragmatic intent and implied meaning"""
        # Implementation for pragmatic analysis
        return {}


class ThreatEscalationCalculator:
    """Advanced threat escalation calculation system"""
    
    def __init__(self):
        self.escalation_matrices = {}
        self.threat_trajectories = {}
    
    def calculate_escalation_potential(self, threats: List[Dict]) -> float:
        """Calculate potential for threat escalation"""
        # Implementation for escalation calculation
        return 0.0
    
    def assess_threat_trajectory(self, threat_history: List[Dict]) -> Dict:
        """Assess threat trajectory over time"""
        # Implementation for trajectory assessment
        return {}


class AdaptiveLearningSystem:
    """Adaptive learning system for continuous improvement"""
    
    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.learning_data = self._load_learning_data()
        self.adaptation_rules = {}
    
    def _load_learning_data(self) -> Dict:
        """Load learning data from persistent storage"""
        learning_file = self.config_dir / 'learning_data.json'
        if learning_file.exists():
            try:
                with open(learning_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {'patterns': {}, 'adaptations': {}, 'performance_metrics': {}}
    
    def update_from_analysis(self, analysis: Dict):
        """Update learning system based on analysis results"""
        # Extract learning signals from analysis
        if analysis.get('confidence', 0) < 0.5:
            # Low confidence case - potential learning opportunity
            self._record_learning_opportunity(analysis)
        
        # Update pattern effectiveness
        for threat in analysis.get('threats_detected', []):
            self._update_pattern_effectiveness(threat)
    
    def _record_learning_opportunity(self, analysis: Dict):
        """Record cases where system confidence is low"""
        opportunity = {
            'timestamp': datetime.now().isoformat(),
            'text_hash': hashlib.md5(analysis['text'].encode()).hexdigest()[:16],
            'confidence': analysis.get('confidence', 0),
            'threats_found': len(analysis.get('threats_detected', [])),
            'context_factors': len(analysis.get('context_analysis', {}).get('safe_contexts', []))
        }
        
        if 'low_confidence_cases' not in self.learning_data:
            self.learning_data['low_confidence_cases'] = []
        
        self.learning_data['low_confidence_cases'].append(opportunity)
        
        # Keep only recent cases (last 1000)
        if len(self.learning_data['low_confidence_cases']) > 1000:
            self.learning_data['low_confidence_cases'] = self.learning_data['low_confidence_cases'][-1000:]
    
    def _update_pattern_effectiveness(self, threat: Dict):
        """Update effectiveness metrics for detection patterns"""
        pattern_type = threat.get('type', 'unknown')
        confidence = threat.get('confidence', 0)
        
        if pattern_type not in self.learning_data['patterns']:
            self.learning_data['patterns'][pattern_type] = {
                'detections': 0,
                'average_confidence': 0,
                'effectiveness_score': 0
            }
        
        pattern_data = self.learning_data['patterns'][pattern_type]
        pattern_data['detections'] += 1
        
        # Update rolling average confidence
        current_avg = pattern_data['average_confidence']
        new_avg = (current_avg * (pattern_data['detections'] - 1) + confidence) / pattern_data['detections']
        pattern_data['average_confidence'] = new_avg
        
        # Calculate effectiveness score
        pattern_data['effectiveness_score'] = new_avg * math.log(pattern_data['detections'] + 1)
    
    def get_stats(self) -> Dict:
        """Get adaptive learning statistics"""
        return {
            'learning_cases': len(self.learning_data.get('low_confidence_cases', [])),
            'tracked_patterns': len(self.learning_data.get('patterns', {})),
            'total_detections': sum(
                pattern.get('detections', 0) 
                for pattern in self.learning_data.get('patterns', {}).values()
            ),
            'average_system_confidence': sum(
                pattern.get('average_confidence', 0)
                for pattern in self.learning_data.get('patterns', {}).values()
            ) / max(len(self.learning_data.get('patterns', {})), 1)
        }
    
    def save_learning_data(self):
        """Save learning data to persistent storage"""
        learning_file = self.config_dir / 'learning_data.json'
        try:
            with open(learning_file, 'w') as f:
                json.dump(self.learning_data, f, indent=2)
        except Exception as e:
            print(f"Error saving learning data: {e}")