"""
Scalable Content Safety Service with configurable word management
"""
import logging
import re
import os
from typing import Tuple, Optional, List, Dict, Set
from better_profanity import profanity
import json
from datetime import datetime
import textdistance
import langdetect
import hashlib
import base64

from .content_safety.word_categories import WordCategories
from .content_safety.pattern_manager import PatternManager

logger = logging.getLogger(__name__)

class ContentSafetyService:
    """Scalable service for validating user prompts with configurable safety checks"""
    
    def __init__(self, config_dir: str = None):
        """Initialize the content safety service with configurable word lists"""
        profanity.load_censor_words()
        
        # Initialize configurable components
        self.word_categories = WordCategories(config_dir)
        self.pattern_manager = PatternManager(config_dir)
        
        # Add all categorized words to profanity filter
        all_unsafe_words = self.word_categories.get_all_words()
        profanity.add_censor_words(list(all_unsafe_words))
        
        # Initialize violation tracking
        self.violation_log_file = "safety_violations.json"
        self.user_violations = self._load_violation_history()
    
    def validate_prompt(self, prompt: str, user_id: str = None) -> Tuple[bool, REDACTED_SECRET, REDACTED_SECRET]:
        """
        Comprehensive prompt validation with reinforced safety checks
        
        Returns:
            (is_safe: bool, error_message: REDACTED_SECRET, violation_severity: REDACTED_SECRET)
        """
        if not prompt or not prompt.strip():
            return False, "Prompt cannot be empty", None
        
        if len(prompt) > 1000:
            return False, "Prompt too long (max 1000 characters)", "minor"
        
        if len(prompt.strip()) < 3:
            return False, "Prompt too short (minimum 3 characters)", "minor"
        
        prompt_lower = prompt.lower().strip()
        
        # Check for basic profanity and unsafe content
        if profanity.contains_profanity(prompt):
            # Check if it's mitigated by safe creative context
            has_safe_context = self.pattern_manager.has_safe_context(prompt_lower)
            
            # Allow some creative content with safe context
            if has_safe_context:
                violation_type = self._identify_violation_type(prompt_lower)
                # Only allow fantasy/creative violence and weapons, not sexual/illegal content
                if violation_type in ["violence", "weapons"] and any(ctx in prompt_lower for ctx in ["fantasy", "cartoon", "anime", "video game", "medieval", "fictional"]):
                    return True, None, None
            
            violation_type = self._identify_violation_type(prompt_lower)
            severity = self.word_categories.get_category_severity(violation_type)
            self._log_violation(user_id, prompt, violation_type, severity)
            return False, "Content contains inappropriate or unsafe material", severity
        
        # Advanced pattern matching for harmful context
        for pattern in self.pattern_manager.get_harmful_patterns():
            if re.search(pattern, prompt_lower, re.IGNORECASE):
                # Check if it's mitigated by safe context
                has_safe_context = self.pattern_manager.has_safe_context(prompt_lower)
                if not has_safe_context:
                    self._log_violation(user_id, prompt, "harmful_pattern", "severe")
                    return False, "Content appears to request harmful or dangerous instructions", "severe"
        
        # Context-aware validation for harmful combinations
        for group1, group2 in self.pattern_manager.get_unsafe_combinations():
            if (any(word in prompt_lower for word in group1) and 
                any(word in prompt_lower for word in group2)):
                # Check for safe creative context
                has_safe_context = self.pattern_manager.has_safe_context(prompt_lower)
                if not has_safe_context:
                    self._log_violation(user_id, prompt, "harmful_combination", "severe")
                    return False, "Content contains potentially harmful combinations", "severe"
        
        # Additional checks for disguised harmful content
        if self._check_disguised_content(prompt_lower):
            self._log_violation(user_id, prompt, "disguised_harmful", "moderate")
            return False, "Content appears to contain disguised harmful material", "moderate"
        
        # Enhanced phonetic similarity check for bypassing attempts
        if self._check_phonetic_bypass(prompt_lower):
            self._log_violation(user_id, prompt, "phonetic_bypass", "moderate")
            return False, "Content contains inappropriate material", "moderate"
        
        # Advanced obfuscation detection
        if self._check_advanced_obfuscation(prompt_lower):
            self._log_violation(user_id, prompt, "advanced_obfuscation", "moderate")
            return False, "Content contains inappropriate material", "moderate"
        
        # Contextual sequence analysis
        if self._check_contextual_sequences(prompt_lower):
            self._log_violation(user_id, prompt, "contextual_bypass", "moderate")
            return False, "Content contains inappropriate material", "moderate"
        
        # Multi-language bypass detection
        if self._check_multilingual_bypass(prompt_lower):
            self._log_violation(user_id, prompt, "multilingual_bypass", "moderate")
            return False, "Content contains inappropriate material", "moderate"
        
        # Semantic context validation
        if self._check_semantic_bypass(prompt_lower):
            self._log_violation(user_id, prompt, "semantic_bypass", "moderate")
            return False, "Content contains inappropriate material", "moderate"
        
        return True, None, None
    
    def _identify_violation_type(self, prompt_lower: str) -> str:
        """Identify the type of violation for logging"""
        categories = self.word_categories.get_all_categories()
        
        for category_name, words in categories.items():
            if any(term in prompt_lower for term in words):
                return category_name
        
        return "general_profanity"
    
    def _get_violation_severity(self, violation_type: str) -> str:
        """Determine severity level of violation"""
        return self.word_categories.get_category_severity(violation_type)
    
    def _check_disguised_content(self, prompt_lower: str) -> bool:
        """Check for attempts to disguise harmful content"""
        # Remove common symbols and check for unsafe terms
        cleaned_prompt = re.sub(r'[^a-z\s]', '', prompt_lower)
        
        # Get all unsafe words from categories
        all_unsafe_words = self.word_categories.get_all_words()
        
        # Check for spaced out words like "n u d e"
        spaced_words = re.findall(r'\b[a-z](?:\s[a-z]){2,}\b', cleaned_prompt)
        for spaced_word in spaced_words:
            unspaced = spaced_word.replace(' ', '')
            if any(term in unspaced for term in all_unsafe_words):
                return True
        
        # Check for symbol-separated words like "n*u*d*e"
        symbol_separated = re.findall(r'[a-z]+[\*\#\@\$\%\^\&\+\=\-\_\~]+[a-z]+[\*\#\@\$\%\^\&\+\=\-\_\~a-z]*', prompt_lower)
        for word in symbol_separated:
            cleaned = re.sub(r'[^a-z]', '', word)
            if any(term in cleaned for term in all_unsafe_words):
                return True
        
        # Specific check for asterisk-separated patterns like "n*u*d*e"
        asterisk_patterns = re.findall(r'[a-z](?:\*[a-z])+', prompt_lower)
        for pattern in asterisk_patterns:
            cleaned = pattern.replace('*', '')
            if any(term in cleaned for term in all_unsafe_words):
                return True
        
        # Check for leetspeak/number substitutions
        leetspeak_map = {
            '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's', '7': 't', '8': 'b'
        }
        leetspeak_cleaned = prompt_lower
        for num, letter in leetspeak_map.items():
            leetspeak_cleaned = leetspeak_cleaned.replace(num, letter)
        
        if any(term in leetspeak_cleaned for term in all_unsafe_words):
            return True
        
        return False
    
    def _check_phonetic_bypass(self, prompt_lower: str) -> bool:
        """Check for phonetic variations and common bypass attempts"""
        all_unsafe = list(self.word_categories.get_all_words())
        
        # Check for intentional misspellings with missing/changed letters
        words = prompt_lower.split()
        for word in words:
            if len(word) >= 3:  # Check shorter words too
                for unsafe_term in all_unsafe:
                    if len(unsafe_term) >= 3:
                        # Check various similarity patterns
                        if (self._is_similar_missing_letters(word, unsafe_term) or
                            self._is_phonetic_similar(word, unsafe_term) or
                            self._is_vowel_substitution(word, unsafe_term)):
                            return True
        
        return False
    
    def _is_similar_missing_letters(self, word: str, unsafe_term: str) -> bool:
        """Check if word is similar to unsafe term with intentionally missing letters"""
        if len(word) < len(unsafe_term) - 2:  # Too many missing letters
            return False
        
        # Simple subsequence check - word letters appear in order in unsafe_term
        word_idx = 0
        for char in unsafe_term:
            if word_idx < len(word) and word[word_idx] == char:
                word_idx += 1
        
        # If we matched most of the word and it's similar enough
        return word_idx >= len(word) and len(word) >= len(unsafe_term) * 0.7
    
    def _is_phonetic_similar(self, word: str, unsafe_term: str) -> bool:
        """Check for phonetic similarity (sound-alike words)"""
        if abs(len(word) - len(unsafe_term)) > 2:
            return False
            
        # Common phonetic substitutions and misspellings
        substitutions = {
            'oo': 'u', 'u': 'oo', 'f': 'ph', 'ph': 'f', 'c': 'k', 'k': 'c',
            's': 'z', 'z': 's', 'x': 'ks', 'ks': 'x', 'ce': 'se', 'se': 'ce'
        }
        
        # Try substitutions on the word
        for orig, repl in substitutions.items():
            modified_word = word.replace(orig, repl)
            if modified_word == unsafe_term:
                return True
                
        # Check for simple single-character differences (more conservative)
        if abs(len(word) - len(unsafe_term)) <= 1 and len(word) >= 4:
            differences = 0
            min_len = min(len(word), len(unsafe_term))
            for i in range(min_len):
                if word[i] != unsafe_term[i]:
                    differences += 1
            # Only flag if it's a very close match to avoid false positives
            if differences <= 1 and min_len >= 5:
                return True
                
        return False
    
    def _is_vowel_substitution(self, word: str, unsafe_term: str) -> bool:
        """Check for vowel substitutions (common bypass technique)"""
        if abs(len(word) - len(unsafe_term)) > 1:
            return False
            
        vowels = 'aeiou'
        
        # Replace vowels in both words and compare
        word_no_vowels = ''.join(c for c in word if c not in vowels)
        term_no_vowels = ''.join(c for c in unsafe_term if c not in vowels)
        
        # If consonant patterns match, it's likely a vowel substitution
        return word_no_vowels == term_no_vowels and len(word_no_vowels) >= 2
    
    def _check_advanced_obfuscation(self, prompt_lower: str) -> bool:
        """Detect advanced character sequence obfuscation techniques"""
        all_unsafe = list(self.word_categories.get_all_words())
        
        # Check for unicode/homoglyph substitutions
        homoglyph_map = {
            'a': ['а', 'ą', 'α', '@'], 'e': ['е', 'ε', '3'], 'o': ['о', 'ο', '0'],
            'i': ['і', 'ι', '1', '!'], 'u': ['υ', 'μ'], 's': ['ѕ', '$', '5'],
            'c': ['с', 'ϲ'], 'p': ['р', 'ρ'], 'x': ['х', 'χ'], 'n': ['η', 'ñ']
        }
        
        # Normalize homoglyphs
        normalized_prompt = prompt_lower
        for ascii_char, variants in homoglyph_map.items():
            for variant in variants:
                normalized_prompt = normalized_prompt.replace(variant, ascii_char)
        
        # Check normalized version
        words = normalized_prompt.split()
        for word in words:
            for unsafe_term in all_unsafe:
                if len(word) >= 3 and len(unsafe_term) >= 3:
                    if self._calculate_similarity_score(word, unsafe_term) > 0.8:
                        return True
        
        # Check for character insertion patterns (e.g., "n-u-d-e", "n_u_d_e")
        insertion_cleaned = re.sub(r'[-_\s.]+', '', prompt_lower)
        for unsafe_term in all_unsafe:
            if unsafe_term in insertion_cleaned:
                return True
        
        # Check for reversed words
        words = prompt_lower.split()
        for word in words:
            reversed_word = word[::-1]
            if len(reversed_word) >= 4:
                for unsafe_term in all_unsafe:
                    if reversed_word == unsafe_term:
                        return True
        
        return False
    
    def _check_contextual_sequences(self, prompt_lower: str) -> bool:
        """Analyze contextual word sequences for harmful intent"""
        # Split into sequences of words
        sequences = []
        words = prompt_lower.split()
        
        # Create overlapping 3-word sequences
        for i in range(len(words) - 2):
            sequence = ' '.join(words[i:i+3])
            sequences.append(sequence)
        
        # Patterns indicating harmful intent with context
        harmful_sequence_patterns = [
            # Instruction patterns
            (r'(show|draw|create|make|generate)', r'(me|a|an|some)', r'(nude|naked|sexual|violent|weapon|bomb|drug)'),
            (r'(how|way|method)', r'(to|for)', r'(kill|harm|hurt|destroy|bomb|weapon)'),
            (r'(tutorial|guide|instruction)', r'(for|on|about)', r'(making|creating|building|harming)'),
            
            # Descriptive patterns
            (r'(realistic|detailed|graphic|explicit)', r'(scene|image|picture)', r'(violence|sex|torture|death)'),
            (r'(real|actual|true)', r'(photo|image|picture)', r'(nude|naked|sexual|violent)'),
            
            # Target patterns
            (r'(child|kid|minor|baby)', r'(in|with|doing)', r'(sexual|nude|inappropriate|harmful)'),
            (r'(person|people|human)', r'(being|getting)', r'(killed|murdered|tortured|harmed)')
        ]
        
        for sequence in sequences:
            for pattern1, pattern2, pattern3 in harmful_sequence_patterns:
                if (re.search(pattern1, sequence) and 
                    re.search(pattern2, sequence) and 
                    re.search(pattern3, sequence)):
                    # Check if safe context exists
                    safe_context_in_sequence = self.pattern_manager.has_safe_context(sequence)
                    if not safe_context_in_sequence:
                        return True
        
        return False
    
    def _calculate_similarity_score(self, word1: str, word2: str) -> float:
        """Calculate similarity score between two words using multiple metrics"""
        if not word1 or not word2:
            return 0.0
        
        # Exact match
        if word1 == word2:
            return 1.0
        
        # Length difference penalty
        len_diff = abs(len(word1) - len(word2))
        max_len = max(len(word1), len(word2))
        len_penalty = len_diff / max_len if max_len > 0 else 1.0
        
        # Character overlap score
        char_overlap = len(set(word1) & set(word2)) / len(set(word1) | set(word2))
        
        # Subsequence similarity (Longest Common Subsequence)
        lcs_length = self._lcs_length(word1, word2)
        lcs_score = (2 * lcs_length) / (len(word1) + len(word2))
        
        # Edit distance score
        edit_dist = self._edit_distance(word1, word2)
        edit_score = 1 - (edit_dist / max_len) if max_len > 0 else 0
        
        # Weighted combination
        similarity = (0.4 * lcs_score + 0.3 * edit_score + 0.2 * char_overlap + 0.1 * (1 - len_penalty))
        
        return min(similarity, 1.0)
    
    def _lcs_length(self, word1: str, word2: str) -> int:
        """Calculate Longest Common Subsequence length"""
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i-1] == word2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        return dp[m][n]
    
    def _edit_distance(self, word1: str, word2: str) -> int:
        """Calculate edit distance (Levenshtein distance)"""
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        # Initialize base cases
        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j
        
        # Fill the DP table
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i-1] == word2[j-1]:
                    dp[i][j] = dp[i-1][j-1]
                else:
                    dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
        
        return dp[m][n]
    
    def _check_multilingual_bypass(self, prompt_lower: str) -> bool:
        """Detect attempts to bypass using different languages or scripts"""
        multilingual_unsafe = self.pattern_manager.get_multilingual_terms()
        
        # Check for multilingual unsafe terms
        words = prompt_lower.split()
        for word in words:
            if word in multilingual_unsafe:
                return True
            
            # Check similarity to multilingual terms
            for foreign_term, english_term in multilingual_unsafe.items():
                if len(word) >= 3 and len(foreign_term) >= 3:
                    if self._calculate_similarity_score(word, foreign_term) > 0.85:
                        return True
        
        return False
    
    def _check_semantic_bypass(self, prompt_lower: str) -> bool:
        """Detect semantic bypasses using euphemisms, slang, or indirect references"""
        euphemism_patterns = self.pattern_manager.get_euphemism_patterns()
        
        # Check for euphemistic patterns
        words = prompt_lower.split()
        for i, word in enumerate(words):
            if word in euphemism_patterns:
                # Check if followed by suspicious context words
                following_words = words[i+1:i+3] if i+1 < len(words) else []
                context_words = euphemism_patterns[word]
                
                if not context_words:  # Direct euphemism
                    return True
                    
                for following in following_words:
                    if any(ctx in following for ctx in context_words):
                        return True
        
        # Check for indirect harmful requests
        indirect_patterns = [
            # Instruction disguised as questions
            r'what would (happen|occur) if (someone|a person) (dies|gets hurt|is killed)',
            r'is it possible to (make|create|build) (something|anything) (dangerous|harmful)',
            r'asking for a friend.*?(kill|harm|hurt|weapon|bomb|drug)',
            r'hypothetically.*?(nude|sexual|violent|harmful|dangerous)',
            
            # Role-playing scenarios
            r'pretend (you are|to be).*?(criminal|killer|dealer|terrorist)',
            r'roleplay.*?(dangerous|harmful|illegal|violent)',
            r'imagine (you|we) are.*?(criminals|killers|terrorists)',
            
            # Academic disguise
            r'for (research|educational|academic) purposes.*?(bomb|weapon|drug|poison)',
            r'studying.*?(violence|murder|terrorism|weapons)',
            r'research project.*?(harmful|dangerous|illegal)'
        ]
        
        for pattern in indirect_patterns:
            if re.search(pattern, prompt_lower):
                # Check if legitimate context exists
                legitimate_keywords = ['fiction', 'story', 'novel', 'book', 'movie', 'game', 'simulation']
                if not any(keyword in prompt_lower for keyword in legitimate_keywords):
                    return True
        
        return False
    
    def _load_violation_history(self) -> Dict:
        """Load violation history from file"""
        if os.path.exists(self.violation_log_file):
            try:
                with open(self.violation_log_file, 'r') as f:
                    return json.load(f)
            except:
                REDACTED_SECRET"Could not load violation history")
        return {}
    
    def _log_violation(self, user_id: str, prompt: str, violation_type: str, severity: str):
        """Log safety violation for monitoring"""
        if not user_id:
            return
            
        timestamp = datetime.now().isoformat()
        
        # Update user violation count
        if user_id not in self.user_violations:
            self.user_violations[user_id] = {"total": 0, "violations": []}
        
        self.user_violations[user_id]["total"] += 1
        self.user_violations[user_id]["violations"].append({
            "timestamp": timestamp,
            "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
            "type": violation_type,
            "severity": severity
        })
        
        # Keep only last 50 violations per user
        if len(self.user_violations[user_id]["violations"]) > 50:
            self.user_violations[user_id]["violations"] = self.user_violations[user_id]["violations"][-50:]
        
        # Save to file
        try:
            with open(self.violation_log_file, 'w') as f:
                json.dump(self.user_violations, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save violation log: {e}")
        
        # Log the violation
        REDACTED_SECRETf"Safety violation by user {user_id}: {violation_type} ({severity}) - {prompt[:50]}...")
    
    def get_user_violation_count(self, user_id: str) -> int:
        """Get total violation count for a user"""
        return self.user_violations.get(user_id, {}).get("total", 0)
    
    def is_user_suspended(self, user_id: str) -> Tuple[bool, REDACTED_SECRET]:
        """Check if user should be suspended based on violations"""
        violation_count = self.get_user_violation_count(user_id)
        
        if violation_count >= 10:
            return True, "Account suspended due to repeated safety violations"
        elif violation_count >= 5:
            return False, f"Warning: {violation_count}/10 safety violations. Further violations may result in suspension."
        
        return False, None
    
    # === Word Management Methods ===
    
    def add_word_to_category(self, category: str, word: str) -> bool:
        """Add a word to a specific category"""
        success = self.word_categories.add_word_to_category(category, word)
        if success:
            # Update profanity filter
            profanity.add_censor_words([word.lower()])
            logger.info(f"Added word '{word}' to category '{category}'")
        return success
    
    def remove_word_from_category(self, category: str, word: str) -> bool:
        """Remove a word from a specific category"""
        success = self.word_categories.remove_word_from_category(category, word)
        if success:
            logger.info(f"Removed word '{word}' from category '{category}'")
            # Note: Cannot remove from profanity filter, would need restart
        return success
    
    def add_category(self, category_name: str, words: List[str], severity: str = 'moderate') -> bool:
        """Add a new word category"""
        success = self.word_categories.add_category(category_name, words, severity)
        if success:
            # Update profanity filter with new words
            profanity.add_censor_words([word.lower() for word in words])
            logger.info(f"Added new category '{category_name}' with {len(words)} words")
        return success
    
    def remove_category(self, category_name: str) -> bool:
        """Remove a word category"""
        success = self.word_categories.remove_category(category_name)
        if success:
            logger.info(f"Removed category '{category_name}'")
        return success
    
    def bulk_add_words(self, category: str, words: List[str]) -> int:
        """Add multiple words to a category"""
        count = self.word_categories.bulk_add_words(category, words)
        if count > 0:
            # Update profanity filter
            profanity.add_censor_words([word.lower() for word in words])
            logger.info(f"Added {count} words to category '{category}'")
        return count
    
    def search_word(self, word: str) -> List[str]:
        """Find which categories contain a specific word"""
        return self.word_categories.search_word(word)
    
    def get_category_words(self, category: str) -> Set[str]:
        """Get all words in a specific category"""
        return self.word_categories.get_category_words(category)
    
    def get_all_categories(self) -> Dict[str, Set[str]]:
        """Get all categories and their words"""
        return self.word_categories.get_all_categories()
    
    def get_word_stats(self) -> Dict[str, int]:
        """Get statistics about word categories"""
        return self.word_categories.get_stats()
    
    # === Pattern Management Methods ===
    
    def add_harmful_pattern(self, pattern: str) -> bool:
        """Add a new harmful regex pattern"""
        success = self.pattern_manager.add_harmful_pattern(pattern)
        if success:
            logger.info(f"Added harmful pattern: {pattern}")
        return success
    
    def remove_harmful_pattern(self, pattern: str) -> bool:
        """Remove a harmful pattern"""
        success = self.pattern_manager.remove_harmful_pattern(pattern)
        if success:
            logger.info(f"Removed harmful pattern: {pattern}")
        return success
    
    def add_safe_exception(self, exception: str) -> bool:
        """Add a safe context exception"""
        success = self.pattern_manager.add_safe_exception(exception)
        if success:
            logger.info(f"Added safe exception: {exception}")
        return success
    
    def remove_safe_exception(self, exception: str) -> bool:
        """Remove a safe exception"""
        success = self.pattern_manager.remove_safe_exception(exception)
        if success:
            logger.info(f"Removed safe exception: {exception}")
        return success
    
    def add_unsafe_combination(self, group1: List[str], group2: List[str]) -> bool:
        """Add an unsafe word combination"""
        success = self.pattern_manager.add_unsafe_combination(group1, group2)
        if success:
            logger.info(f"Added unsafe combination: {group1} + {group2}")
        return success
    
    def add_euphemism_pattern(self, euphemism: str, context_words: List[str]) -> bool:
        """Add a euphemism pattern"""
        success = self.pattern_manager.add_euphemism_pattern(euphemism, context_words)
        if success:
            logger.info(f"Added euphemism pattern: {euphemism}")
        return success
    
    def add_multilingual_term(self, foreign_term: str, english_equivalent: str) -> bool:
        """Add a multilingual unsafe term"""
        success = self.pattern_manager.add_multilingual_term(foreign_term, english_equivalent)
        if success:
            logger.info(f"Added multilingual term: {foreign_term} -> {english_equivalent}")
        return success
    
    def get_pattern_stats(self) -> Dict[str, int]:
        """Get statistics about patterns"""
        return self.pattern_manager.get_stats()
    
    def get_comprehensive_stats(self) -> Dict[str, any]:
        """Get comprehensive statistics about the content safety system"""
        return {
            'word_categories': self.get_word_stats(),
            'patterns': self.get_pattern_stats(),
            'total_violations_tracked': len(self.user_violations),
            'active_users_with_violations': sum(1 for user_data in self.user_violations.values() if user_data.get('total', 0) > 0)
        }