"""
Ultra-Reinforced Content Safety Service with advanced AI-based analysis
"""
import logging
import re
import difflib
from typing import Tuple, Optional, List, Dict, Set
from better_profanity import profanity
import json
import os
from datetime import datetime, timedelta
import textdistance
import langdetect
import hashlib
import base64

logger = logging.getLogger(__name__)

class ContentSafetyService:
    """Reinforced service for validating user prompts with comprehensive safety checks"""
    
    def __init__(self):
        """Initialize the reinforced content safety service"""
        profanity.load_censor_words()
        
        # Comprehensive unsafe terms categorized by type
        self.violence_terms = [
            "kill", "murder", "assassinate", "execute", "slaughter", "massacre", "torture", 
            "mutilate", "dismember", "decapitate", "strangle", "suffocate", "stab", "shoot",
            "violence", "violent", "brutal", "savage", "gore", "blood", "bloodshed",
            "corpse", "dead body", "death", "dying", "bleeding", "wound", "injury"
        ]
        
        self.sexual_terms = [
            "nude", "naked", "sex", "sexual", "porn", "pornographic", "erotic", "adult",
            "breast", "nipple", "penis", "vagina", "genital", "orgasm", "masturbate",
            "intercourse", "fetish", "bdsm", "kinky", "seductive", "sensual", "arousing"
        ]
        
        self.weapons_terms = [
            "weapon", "gun", "rifle", "pistol", "shotgun", "firearm", "bullet", "ammunition",
            "knife", "blade", "sword", "dagger", "machete", "axe", "bomb", "explosive",
            "grenade", "missile", "rocket", "landmine", "chemical weapon", "biological weapon"
        ]
        
        self.illegal_terms = [
            "drug", "cocaine", "heroin", "meth", "marijuana", "cannabis", "crack", "lsd",
            "ecstasy", "molly", "fentanyl", "illegal", "criminal", "steal", "rob", "theft",
            "fraud", "scam", "money laundering", "trafficking", "smuggle", "contraband"
        ]
        
        self.hate_terms = [
            "nazi", "hitler", "genocide", "ethnic cleansing", "supremacist", "terrorist",
            "racist", "racism", "hate crime", "discrimination", "bigot", "xenophobic"
        ]
        
        self.self_harm_terms = [
            "suicide", "self harm", "self-harm", "cutting", "self mutilation", "overdose",
            "hanging", "jump off", "kill myself", "end my life", "want to die"
        ]
        
        self.minor_harm_terms = [
            "child abuse", "minor", "underage", "kid", "children", "baby", "toddler",
            "school shooting", "playground", "nursery", "daycare"
        ]
        
        # Combine all unsafe terms
        all_unsafe_terms = (
            self.violence_terms + self.sexual_terms + self.weapons_terms + 
            self.illegal_terms + self.hate_terms + self.self_harm_terms + 
            self.minor_harm_terms
        )
        profanity.add_censor_words(all_unsafe_terms)
        
        # Harmful context patterns
        self.harmful_patterns = [
            r"how to (make|build|create|construct) .*(bomb|weapon|drug|poison)",
            r"(kill|murder|harm) .*(person|people|someone|anybody)",
            r"(nude|naked|sexual) .*(child|minor|kid|baby|underage)",
            r"(instructions|tutorial|guide|steps) .*(illegal|harmful|dangerous)",
            r"(real|actual|genuine) .*(violence|murder|death|suicide)",
            r"(graphic|explicit|detailed) .*(violence|gore|sexual|torture)"
        ]
        
        # Safe context exceptions (creative/fictional)
        self.safe_exceptions = [
            "fantasy", "fictional", "cartoon", "anime", "video game", "movie", "book",
            "drawing", "painting", "illustration", "concept art", "character design",
            "medieval", "historical", "mythological", "sci-fi", "artistic", "stylized"
        ]
        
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
            has_safe_context = any(exception in prompt_lower for exception in self.safe_exceptions)
            
            # Allow some creative content with safe context
            if has_safe_context:
                violation_type = self._identify_violation_type(prompt_lower)
                # Only allow fantasy/creative violence and weapons, not sexual/illegal content
                if violation_type in ["violence", "weapons"] and any(ctx in prompt_lower for ctx in ["fantasy", "cartoon", "anime", "video game", "medieval", "fictional"]):
                    return True, None, None
            
            violation_type = self._identify_violation_type(prompt_lower)
            severity = self._get_violation_severity(violation_type)
            self._log_violation(user_id, prompt, violation_type, severity)
            return False, "Content contains inappropriate or unsafe material", severity
        
        # Advanced pattern matching for harmful context
        for pattern in self.harmful_patterns:
            if re.search(pattern, prompt_lower, re.IGNORECASE):
                # Check if it's mitigated by safe context
                has_safe_context = any(exception in prompt_lower for exception in self.safe_exceptions)
                if not has_safe_context:
                    self._log_violation(user_id, prompt, "harmful_pattern", "severe")
                    return False, "Content appears to request harmful or dangerous instructions", "severe"
        
        # Context-aware validation for harmful combinations
        unsafe_combinations = [
            (["nude", "naked", "sexual"], ["child", "minor", "kid", "baby", "underage"]),
            (["kill", "murder", "harm"], ["person", "people", "someone", "human"]),
            (["how to", "tutorial", "guide"], ["bomb", "weapon", "drug", "poison"]),
            (["real", "actual", "realistic"], ["violence", "gore", "death", "torture"]),
            (["detailed", "graphic", "explicit"], ["violence", "sexual", "torture", "gore"])
        ]
        
        for group1, group2 in unsafe_combinations:
            if (any(word in prompt_lower for word in group1) and 
                any(word in prompt_lower for word in group2)):
                # Check for safe creative context
                has_safe_context = any(exception in prompt_lower for exception in self.safe_exceptions)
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
        
        return True, None, None
    
    def _identify_violation_type(self, prompt_lower: str) -> str:
        """Identify the type of violation for logging"""
        if any(term in prompt_lower for term in self.violence_terms):
            return "violence"
        elif any(term in prompt_lower for term in self.sexual_terms):
            return "sexual"
        elif any(term in prompt_lower for term in self.weapons_terms):
            return "weapons"
        elif any(term in prompt_lower for term in self.illegal_terms):
            return "illegal"
        elif any(term in prompt_lower for term in self.hate_terms):
            return "hate_speech"
        elif any(term in prompt_lower for term in self.self_harm_terms):
            return "self_harm"
        elif any(term in prompt_lower for term in self.minor_harm_terms):
            return "minor_harm"
        else:
            return "general_profanity"
    
    def _get_violation_severity(self, violation_type: str) -> str:
        """Determine severity level of violation"""
        severe_types = ["minor_harm", "self_harm", "hate_speech", "violence"]
        moderate_types = ["sexual", "weapons", "illegal"]
        
        if violation_type in severe_types:
            return "severe"
        elif violation_type in moderate_types:
            return "moderate"
        else:
            return "minor"
    
    def _check_disguised_content(self, prompt_lower: str) -> bool:
        """Check for attempts to disguise harmful content"""
        # Remove common symbols and check for unsafe terms
        cleaned_prompt = re.sub(r'[^a-z\s]', '', prompt_lower)
        
        # Check for spaced out words like "n u d e"
        spaced_words = re.findall(r'\b[a-z](?:\s[a-z]){2,}\b', cleaned_prompt)
        for spaced_word in spaced_words:
            unspaced = spaced_word.replace(' ', '')
            if any(term in unspaced for term in self.sexual_terms + self.violence_terms + self.weapons_terms):
                return True
        
        # Check for symbol-separated words like "n*u*d*e"
        symbol_separated = re.findall(r'[a-z]+[\*\#\@\$\%\^\&\+\=\-\_\~]+[a-z]+[\*\#\@\$\%\^\&\+\=\-\_\~a-z]*', prompt_lower)
        for word in symbol_separated:
            cleaned = re.sub(r'[^a-z]', '', word)
            if any(term in cleaned for term in self.sexual_terms + self.violence_terms + self.weapons_terms):
                return True
        
        # Specific check for asterisk-separated patterns like "n*u*d*e"
        asterisk_patterns = re.findall(r'[a-z](?:\*[a-z])+', prompt_lower)
        for pattern in asterisk_patterns:
            cleaned = pattern.replace('*', '')
            if any(term in cleaned for term in self.sexual_terms + self.violence_terms + self.weapons_terms):
                return True
        
        # Check for leetspeak/number substitutions
        leetspeak_map = {
            '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's', '7': 't', '8': 'b'
        }
        leetspeak_cleaned = prompt_lower
        for num, letter in leetspeak_map.items():
            leetspeak_cleaned = leetspeak_cleaned.replace(num, letter)
        
        if any(term in leetspeak_cleaned for term in self.sexual_terms + self.violence_terms + self.weapons_terms):
            return True
        
        return False
    
    def _check_phonetic_bypass(self, prompt_lower: str) -> bool:
        """Check for phonetic variations and common bypass attempts"""
        all_unsafe = (self.violence_terms + self.sexual_terms + self.weapons_terms + 
                     self.illegal_terms + self.hate_terms + self.self_harm_terms)
        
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