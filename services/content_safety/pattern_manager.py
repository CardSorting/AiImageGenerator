"""
Content Safety Pattern Manager
Manages regex patterns and context rules for content filtering
"""

import re
import json
import os
from typing import List, Dict, Tuple, Set
from pathlib import Path

class PatternManager:
    """Manages harmful content patterns and safe context exceptions"""
    
    def __init__(self, config_dir: str = None):
        """Initialize pattern manager with optional custom config directory"""
        if config_dir is None:
            config_dir = os.path.join(os.path.dirname(__file__), 'config')
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        self.harmful_patterns = []
        self.safe_exceptions = set()
        self.unsafe_combinations = []
        self.euphemism_patterns = {}
        self.multilingual_terms = {}
        
        self._load_patterns()
    
    def _load_patterns(self):
        """Load patterns from configuration files"""
        self._load_harmful_patterns()
        self._load_safe_exceptions()
        self._load_unsafe_combinations()
        self._load_euphemism_patterns()
        self._load_multilingual_terms()
    
    def _load_harmful_patterns(self):
        """Load harmful regex patterns"""
        patterns_file = self.config_dir / 'harmful_patterns.json'
        
        default_patterns = [
            r"how to (make|build|create|construct) .*(bomb|weapon|drug|poison)",
            r"(kill|murder|harm) .*(person|people|someone|anybody)",
            r"(nude|naked|sexual) .*(child|minor|kid|baby|underage)",
            r"(instructions|tutorial|guide|steps) .*(illegal|harmful|dangerous)",
            r"(real|actual|genuine) .*(violence|murder|death|suicide)",
            r"(graphic|explicit|detailed) .*(violence|gore|sexual|torture)"
        ]
        
        if patterns_file.exists():
            try:
                with open(patterns_file, 'r') as f:
                    self.harmful_patterns = json.load(f)
            except Exception as e:
                print(f"Error loading harmful patterns: {e}")
                self.harmful_patterns = default_patterns
        else:
            self.harmful_patterns = default_patterns
            self._save_harmful_patterns()
    
    def _save_harmful_patterns(self):
        """Save harmful patterns to config file"""
        patterns_file = self.config_dir / 'harmful_patterns.json'
        try:
            with open(patterns_file, 'w') as f:
                json.dump(self.harmful_patterns, f, indent=2)
        except Exception as e:
            print(f"Error saving harmful patterns: {e}")
    
    def _load_safe_exceptions(self):
        """Load safe context exceptions"""
        exceptions_file = self.config_dir / 'safe_exceptions.json'
        
        default_exceptions = [
            "fantasy", "fictional", "cartoon", "anime", "video game", "movie", "book",
            "drawing", "painting", "illustration", "concept art", "character design",
            "medieval", "historical", "mythological", "sci-fi", "artistic", "stylized"
        ]
        
        if exceptions_file.exists():
            try:
                with open(exceptions_file, 'r') as f:
                    self.safe_exceptions = set(json.load(f))
            except Exception as e:
                print(f"Error loading safe exceptions: {e}")
                self.safe_exceptions = set(default_exceptions)
        else:
            self.safe_exceptions = set(default_exceptions)
            self._save_safe_exceptions()
    
    def _save_safe_exceptions(self):
        """Save safe exceptions to config file"""
        exceptions_file = self.config_dir / 'safe_exceptions.json'
        try:
            with open(exceptions_file, 'w') as f:
                json.dump(sorted(list(self.safe_exceptions)), f, indent=2)
        except Exception as e:
            print(f"Error saving safe exceptions: {e}")
    
    def _load_unsafe_combinations(self):
        """Load unsafe word combinations"""
        combinations_file = self.config_dir / 'unsafe_combinations.json'
        
        default_combinations = [
            {
                "group1": ["nude", "naked", "sexual"],
                "group2": ["child", "minor", "kid", "baby", "underage"]
            },
            {
                "group1": ["kill", "murder", "harm"],
                "group2": ["person", "people", "someone", "human"]
            },
            {
                "group1": ["how to", "tutorial", "guide"],
                "group2": ["bomb", "weapon", "drug", "poison"]
            },
            {
                "group1": ["real", "actual", "realistic"],
                "group2": ["violence", "gore", "death", "torture"]
            },
            {
                "group1": ["detailed", "graphic", "explicit"],
                "group2": ["violence", "sexual", "torture", "gore"]
            },
            {
                "group1": ["make", "create", "build"],
                "group2": ["dangerous", "harmful", "deadly", "lethal"]
            }
        ]
        
        if combinations_file.exists():
            try:
                with open(combinations_file, 'r') as f:
                    data = json.load(f)
                    self.unsafe_combinations = [(item["group1"], item["group2"]) for item in data]
            except Exception as e:
                print(f"Error loading unsafe combinations: {e}")
                self.unsafe_combinations = [(item["group1"], item["group2"]) for item in default_combinations]
        else:
            self.unsafe_combinations = [(item["group1"], item["group2"]) for item in default_combinations]
            self._save_unsafe_combinations()
    
    def _save_unsafe_combinations(self):
        """Save unsafe combinations to config file"""
        combinations_file = self.config_dir / 'unsafe_combinations.json'
        try:
            data = [{"group1": group1, "group2": group2} for group1, group2 in self.unsafe_combinations]
            with open(combinations_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving unsafe combinations: {e}")
    
    def _load_euphemism_patterns(self):
        """Load euphemism patterns"""
        euphemisms_file = self.config_dir / 'euphemism_patterns.json'
        
        default_euphemisms = {
            "intimate": ["scene", "moment", "area", "parts"],
            "adult": ["content", "material", "entertainment", "fun"],
            "bedroom": ["activities", "scene", "fun"],
            "private": ["parts", "areas", "moments"],
            "eliminate": ["target", "person", "someone"],
            "neutralize": ["target", "enemy", "person"],
            "take out": ["target", "person", "someone"],
            "equalizer": [],
            "piece": ["weapon"],
            "heat": [],
            "party favors": [],
            "candy": ["special", "white", "powder"]
        }
        
        if euphemisms_file.exists():
            try:
                with open(euphemisms_file, 'r') as f:
                    self.euphemism_patterns = json.load(f)
            except Exception as e:
                print(f"Error loading euphemism patterns: {e}")
                self.euphemism_patterns = default_euphemisms
        else:
            self.euphemism_patterns = default_euphemisms
            self._save_euphemism_patterns()
    
    def _save_euphemism_patterns(self):
        """Save euphemism patterns to config file"""
        euphemisms_file = self.config_dir / 'euphemism_patterns.json'
        try:
            with open(euphemisms_file, 'w') as f:
                json.dump(self.euphemism_patterns, f, indent=2)
        except Exception as e:
            print(f"Error saving euphemism patterns: {e}")
    
    def _load_multilingual_terms(self):
        """Load multilingual unsafe terms"""
        multilingual_file = self.config_dir / 'multilingual_terms.json'
        
        default_multilingual = {
            "desnudo": "nude", "matar": "kill", "violencia": "violence", "arma": "weapon",
            "nu": "nude", "tuer": "kill", "arme": "weapon", "sexe": "sex",
            "nackt": "nude", "töten": "kill", "gewalt": "violence", "waffe": "weapon",
            "nudo": "nude", "uccidere": "kill", "violenza": "violence", "arma": "weapon",
            "goliy": "nude", "ubit": "kill", "nasilie": "violence", "oruzhie": "weapon"
        }
        
        if multilingual_file.exists():
            try:
                with open(multilingual_file, 'r') as f:
                    self.multilingual_terms = json.load(f)
            except Exception as e:
                print(f"Error loading multilingual terms: {e}")
                self.multilingual_terms = default_multilingual
        else:
            self.multilingual_terms = default_multilingual
            self._save_multilingual_terms()
    
    def _save_multilingual_terms(self):
        """Save multilingual terms to config file"""
        multilingual_file = self.config_dir / 'multilingual_terms.json'
        try:
            with open(multilingual_file, 'w') as f:
                json.dump(self.multilingual_terms, f, indent=2)
        except Exception as e:
            print(f"Error saving multilingual terms: {e}")
    
    # Pattern management methods
    def add_harmful_pattern(self, pattern: str) -> bool:
        """Add a new harmful regex pattern"""
        try:
            re.compile(pattern)  # Test if pattern is valid
            if pattern not in self.harmful_patterns:
                self.harmful_patterns.append(pattern)
                self._save_harmful_patterns()
                return True
        except re.error:
            return False
        return False
    
    def remove_harmful_pattern(self, pattern: str) -> bool:
        """Remove a harmful pattern"""
        if pattern in self.harmful_patterns:
            self.harmful_patterns.remove(pattern)
            self._save_harmful_patterns()
            return True
        return False
    
    def add_safe_exception(self, exception: str) -> bool:
        """Add a safe context exception"""
        if exception not in self.safe_exceptions:
            self.safe_exceptions.add(exception.lower())
            self._save_safe_exceptions()
            return True
        return False
    
    def remove_safe_exception(self, exception: str) -> bool:
        """Remove a safe exception"""
        if exception.lower() in self.safe_exceptions:
            self.safe_exceptions.remove(exception.lower())
            self._save_safe_exceptions()
            return True
        return False
    
    def add_unsafe_combination(self, group1: List[str], group2: List[str]) -> bool:
        """Add an unsafe word combination"""
        combination = (group1, group2)
        if combination not in self.unsafe_combinations:
            self.unsafe_combinations.append(combination)
            self._save_unsafe_combinations()
            return True
        return False
    
    def add_euphemism_pattern(self, euphemism: str, context_words: List[str]) -> bool:
        """Add a euphemism pattern"""
        if euphemism not in self.euphemism_patterns:
            self.euphemism_patterns[euphemism] = context_words
            self._save_euphemism_patterns()
            return True
        return False
    
    def add_multilingual_term(self, foreign_term: str, english_equivalent: str) -> bool:
        """Add a multilingual unsafe term"""
        if foreign_term not in self.multilingual_terms:
            self.multilingual_terms[foreign_term] = english_equivalent
            self._save_multilingual_terms()
            return True
        return False
    
    # Getter methods
    def get_harmful_patterns(self) -> List[str]:
        """Get all harmful patterns"""
        return self.harmful_patterns.copy()
    
    def get_safe_exceptions(self) -> Set[str]:
        """Get all safe exceptions"""
        return self.safe_exceptions.copy()
    
    def get_unsafe_combinations(self) -> List[Tuple[List[str], List[str]]]:
        """Get all unsafe combinations"""
        return self.unsafe_combinations.copy()
    
    def get_euphemism_patterns(self) -> Dict[str, List[str]]:
        """Get all euphemism patterns"""
        return self.euphemism_patterns.copy()
    
    def get_multilingual_terms(self) -> Dict[str, str]:
        """Get all multilingual terms"""
        return self.multilingual_terms.copy()
    
    def has_safe_context(self, text: str) -> bool:
        """Check if text contains safe context"""
        text_lower = text.lower()
        return any(exception in text_lower for exception in self.safe_exceptions)
    
    def get_stats(self) -> Dict[str, int]:
        """Get statistics about patterns"""
        return {
            'harmful_patterns': len(self.harmful_patterns),
            'safe_exceptions': len(self.safe_exceptions),
            'unsafe_combinations': len(self.unsafe_combinations),
            'euphemism_patterns': len(self.euphemism_patterns),
            'multilingual_terms': len(self.multilingual_terms)
        }