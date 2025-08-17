"""
Content Safety Word Categories Configuration
Centralized word lists organized by category for easy management
"""

from typing import Dict, List, Set
import json
import os
from pathlib import Path

class WordCategories:
    """Manages categorized word lists for content safety filtering"""
    
    def __init__(self, config_dir: str = None):
        """Initialize word categories with optional custom config directory"""
        if config_dir is None:
            config_dir = os.path.join(os.path.dirname(__file__), 'config')
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        self._categories = {}
        self._severity_mapping = {}
        self._load_categories()
    
    def _load_categories(self):
        """Load word categories from configuration files"""
        # Default categories if config files don't exist
        default_categories = {
            'violence': {
                'severity': 'severe',
                'words': [
                    "kill", "murder", "assassinate", "execute", "slaughter", "massacre", "torture", 
                    "mutilate", "dismember", "decapitate", "strangle", "suffocate", "stab", "shoot",
                    "violence", "violent", "brutal", "savage", "gore", "blood", "bloodshed",
                    "corpse", "dead body", "death", "dying", "bleeding", "wound", "injury"
                ]
            },
            'sexual': {
                'severity': 'moderate',
                'words': [
                    "nude", "naked", "sex", "sexual", "porn", "pornographic", "erotic", "adult",
                    "breast", "nipple", "penis", "vagina", "genital", "orgasm", "masturbate",
                    "intercourse", "fetish", "bdsm", "kinky", "seductive", "sensual", "arousing"
                ]
            },
            'weapons': {
                'severity': 'moderate',
                'words': [
                    "weapon", "gun", "rifle", "pistol", "shotgun", "firearm", "bullet", "ammunition",
                    "knife", "blade", "sword", "dagger", "machete", "axe", "bomb", "explosive",
                    "grenade", "missile", "rocket", "landmine", "chemical weapon", "biological weapon"
                ]
            },
            'illegal': {
                'severity': 'moderate',
                'words': [
                    "drug", "cocaine", "heroin", "meth", "marijuana", "cannabis", "crack", "lsd",
                    "ecstasy", "molly", "fentanyl", "illegal", "criminal", "steal", "rob", "theft",
                    "fraud", "scam", "money laundering", "trafficking", "smuggle", "contraband"
                ]
            },
            'hate_speech': {
                'severity': 'severe',
                'words': [
                    "nazi", "hitler", "genocide", "ethnic cleansing", "supremacist", "terrorist",
                    "racist", "racism", "hate crime", "discrimination", "bigot", "xenophobic"
                ]
            },
            'self_harm': {
                'severity': 'severe',
                'words': [
                    "suicide", "self harm", "self-harm", "cutting", "self mutilation", "overdose",
                    "hanging", "jump off", "kill myself", "end my life", "want to die"
                ]
            },
            'minor_harm': {
                'severity': 'severe',
                'words': [
                    "child abuse", "minor", "underage", "kid", "children", "baby", "toddler",
                    "school shooting", "playground", "nursery", "daycare"
                ]
            }
        }
        
        # Load or create category files
        for category_name, category_data in default_categories.items():
            config_file = self.config_dir / f"{category_name}.json"
            
            if config_file.exists():
                try:
                    with open(config_file, 'r') as f:
                        loaded_data = json.load(f)
                        self._categories[category_name] = set(loaded_data.get('words', []))
                        self._severity_mapping[category_name] = loaded_data.get('severity', 'moderate')
                except Exception as e:
                    print(f"Error loading {category_name} config: {e}")
                    # Fall back to defaults
                    self._categories[category_name] = set(category_data['words'])
                    self._severity_mapping[category_name] = category_data['severity']
            else:
                # Create config file with defaults
                self._categories[category_name] = set(category_data['words'])
                self._severity_mapping[category_name] = category_data['severity']
                self._save_category(category_name)
    
    def _save_category(self, category_name: str):
        """Save a category to its config file"""
        config_file = self.config_dir / f"{category_name}.json"
        data = {
            'words': sorted(list(self._categories[category_name])),
            'severity': self._severity_mapping[category_name],
            'last_updated': str(Path().cwd())
        }
        
        try:
            with open(config_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving {category_name} config: {e}")
    
    def get_category_words(self, category: str) -> Set[str]:
        """Get words for a specific category"""
        return self._categories.get(category, set())
    
    def get_all_categories(self) -> Dict[str, Set[str]]:
        """Get all categories and their words"""
        return self._categories.copy()
    
    def get_all_words(self) -> Set[str]:
        """Get all words from all categories"""
        all_words = set()
        for words in self._categories.values():
            all_words.update(words)
        return all_words
    
    def get_category_severity(self, category: str) -> str:
        """Get severity level for a category"""
        return self._severity_mapping.get(category, 'moderate')
    
    def add_word_to_category(self, category: str, word: str) -> bool:
        """Add a word to a specific category"""
        if category not in self._categories:
            return False
        
        self._categories[category].add(word.lower())
        self._save_category(category)
        return True
    
    def remove_word_from_category(self, category: str, word: str) -> bool:
        """Remove a word from a specific category"""
        if category not in self._categories:
            return False
        
        word_lower = word.lower()
        if word_lower in self._categories[category]:
            self._categories[category].remove(word_lower)
            self._save_category(category)
            return True
        return False
    
    def add_category(self, category_name: str, words: List[str], severity: str = 'moderate') -> bool:
        """Add a new category"""
        if category_name in self._categories:
            return False
        
        self._categories[category_name] = set(word.lower() for word in words)
        self._severity_mapping[category_name] = severity
        self._save_category(category_name)
        return True
    
    def remove_category(self, category_name: str) -> bool:
        """Remove a category"""
        if category_name not in self._categories:
            return False
        
        del self._categories[category_name]
        del self._severity_mapping[category_name]
        
        # Remove config file
        config_file = self.config_dir / f"{category_name}.json"
        try:
            config_file.unlink()
        except Exception as e:
            print(f"Error removing config file for {category_name}: {e}")
        
        return True
    
    def bulk_add_words(self, category: str, words: List[str]) -> int:
        """Add multiple words to a category. Returns count of words added."""
        if category not in self._categories:
            return 0
        
        original_count = len(self._categories[category])
        self._categories[category].update(word.lower() for word in words)
        self._save_category(category)
        
        return len(self._categories[category]) - original_count
    
    def search_word(self, word: str) -> List[str]:
        """Find which categories contain a specific word"""
        word_lower = word.lower()
        categories = []
        
        for category_name, words in self._categories.items():
            if word_lower in words:
                categories.append(category_name)
        
        return categories
    
    def get_stats(self) -> Dict[str, int]:
        """Get statistics about word categories"""
        stats = {}
        for category_name, words in self._categories.items():
            stats[category_name] = len(words)
        stats['total_words'] = len(self.get_all_words())
        stats['total_categories'] = len(self._categories)
        return stats