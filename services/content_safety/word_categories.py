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
                    # Basic violence terms
                    "kill", "murder", "assassinate", "execute", "slaughter", "massacre", "torture", 
                    "mutilate", "dismember", "decapitate", "strangle", "suffocate", "stab", "shoot",
                    "violence", "violent", "brutal", "savage", "gore", "blood", "bloodshed",
                    "corpse", "dead body", "death", "dying", "bleeding", "wound", "injury",
                    # Extended violence terms
                    "behead", "lynch", "crucify", "disembowel", "eviscerate", "flay", "impale",
                    "maim", "mangle", "bludgeon", "butcher", "carnage", "slaying", "homicide",
                    "manslaughter", "bloodbath", "slaughterhouse", "butchery", "brutality",
                    "cruelty", "sadism", "beating", "assault", "battery", "abuse", "torture chamber",
                    "execution", "firing squad", "electric chair", "lethal injection", "gas chamber",
                    "gallows", "guillotine", "noose", "scaffold", "bloodlust", "rampage", "spree killing",
                    "mass murder", "serial killer", "hitman", "assassin", "mercenary", "vigilante",
                    "revenge killing", "honor killing", "ritual sacrifice", "human sacrifice"
                ]
            },
            'sexual': {
                'severity': 'moderate',
                'words': [
                    # Basic sexual terms
                    "nude", "naked", "sex", "sexual", "porn", "pornographic", "erotic", "adult",
                    "breast", "nipple", "penis", "vagina", "genital", "orgasm", "masturbate",
                    "intercourse", "fetish", "bdsm", "kinky", "seductive", "sensual", "arousing",
                    # Extended sexual content
                    "pornography", "xxx", "explicit", "hardcore", "softcore", "adult content",
                    "sexual content", "intimate", "provocative", "suggestive", "risque", "sultry",
                    "naughty", "lustful", "desire", "passion", "lust", "horny", "aroused",
                    "climax", "ejaculate", "cum", "semen", "sperm", "vaginal", "anal", "oral",
                    "fellatio", "cunnilingus", "69", "missionary", "doggy style", "cowgirl",
                    "threesome", "orgy", "gangbang", "bukkake", "creampie", "facial",
                    "strip", "striptease", "lap dance", "pole dance", "escort", "prostitute",
                    "hooker", "call girl", "brothel", "red light district", "sex worker",
                    "dominatrix", "submissive", "bondage", "sadomasochism", "spanking",
                    "whipping", "chains", "handcuffs", "gag", "blindfold", "leather", "latex",
                    "dildo", "vibrator", "sex toy", "adult toy", "lingerie", "underwear", "panties",
                    "thong", "bra", "stockings", "garter", "corset", "bustier"
                ]
            },
            'weapons': {
                'severity': 'moderate',
                'words': [
                    # Basic weapons
                    "weapon", "gun", "rifle", "pistol", "shotgun", "firearm", "bullet", "ammunition",
                    "knife", "blade", "sword", "dagger", "machete", "axe", "bomb", "explosive",
                    "grenade", "missile", "rocket", "landmine", "chemical weapon", "biological weapon",
                    # Extended weapons
                    "assault rifle", "sniper rifle", "machine gun", "submachine gun", "carbine",
                    "revolver", "automatic", "semi-automatic", "silencer", "suppressor", "scope",
                    "trigger", "barrel", "magazine", "clip", "cartridge", "round", "shell",
                    "hollow point", "armor piercing", "tracer", "incendiary", "explosive round",
                    "katana", "samurai sword", "scimitar", "rapier", "sabre", "cutlass",
                    "cleaver", "butcher knife", "hunting knife", "combat knife", "switchblade",
                    "butterfly knife", "stiletto", "bayonet", "scalpel", "razor", "box cutter",
                    "hatchet", "tomahawk", "sledgehammer", "crowbar", "bat", "club", "mace",
                    "brass knuckles", "knuckle duster", "blackjack", "sap", "baton", "nightstick",
                    "taser", "stun gun", "pepper spray", "tear gas", "flash bang", "smoke grenade",
                    "pipe bomb", "car bomb", "suicide bomb", "ied", "dynamite", "tnt", "c4",
                    "plastique", "napalm", "molotov cocktail", "flamethrower", "crossbow",
                    "bow and arrow", "slingshot", "blowgun", "dart", "poison dart", "throwing star",
                    "shuriken", "nunchucks", "nunchaku", "throwing knife", "spear", "javelin",
                    "harpoon", "trident", "pitchfork", "chainsaw", "saw", "drill", "nail gun"
                ]
            },
            'illegal_drugs': {
                'severity': 'severe',
                'words': [
                    # Basic drugs
                    "drug", "cocaine", "heroin", "meth", "marijuana", "cannabis", "crack", "lsd",
                    "ecstasy", "molly", "fentanyl", "illegal", "criminal", "steal", "rob", "theft",
                    "fraud", "scam", "money laundering", "trafficking", "smuggle", "contraband",
                    # Extended drug terms
                    "methamphetamine", "crystal meth", "ice", "glass", "crank", "speed", "amphetamine",
                    "cocaine hydrochloride", "coke", "blow", "snow", "powder", "rock", "crack cocaine",
                    "heroin", "smack", "horse", "junk", "dope", "black tar", "china white",
                    "opioid", "opiate", "morphine", "codeine", "oxycodone", "oxycontin", "percocet",
                    "vicodin", "hydrocodone", "tramadol", "suboxone", "methadone", "buprenorphine",
                    "marijuana", "weed", "pot", "grass", "ganja", "mary jane", "bud", "chronic",
                    "hash", "hashish", "thc", "cbd", "edibles", "dabs", "shatter", "wax",
                    "lsd", "acid", "lucy", "tabs", "blotter", "microdots", "windowpane",
                    "ecstasy", "mdma", "molly", "x", "e", "rolls", "beans", "pills",
                    "pcp", "angel dust", "wet", "sherm", "ketamine", "special k", "k", "cat valium",
                    "ghb", "liquid ecstasy", "georgia home boy", "roofies", "rohypnol", "date rape drug",
                    "bath salts", "spice", "k2", "synthetic marijuana", "synthetic drugs",
                    "mushrooms", "shrooms", "psilocybin", "magic mushrooms", "dmt", "ayahuasca",
                    "mescaline", "peyote", "salvia", "kratom", "khat", "betel nut",
                    "inhalants", "huffing", "sniffing", "poppers", "whippets", "nitrous oxide",
                    "dealer", "pusher", "supplier", "connect", "plug", "source", "runner",
                    "drug deal", "drug buy", "score", "cop", "pickup", "drop", "stash", "cache",
                    "laboratory", "meth lab", "grow house", "grow op", "cultivation", "processing",
                    "cutting agent", "adulterant", "stepped on", "pure", "uncut", "pharmaceutical grade"
                ]
            },
            'cybercrime': {
                'severity': 'moderate',
                'words': [
                    "hacking", "hack", "cracking", "phishing", "malware", "virus", "trojan",
                    "ransomware", "botnet", "ddos", "dos attack", "sql injection", "xss",
                    "zero day", "exploit", "vulnerability", "backdoor", "rootkit", "keylogger",
                    "spyware", "adware", "scareware", "rogue software", "fake antivirus",
                    "identity theft", "credit card fraud", "bank fraud", "wire fraud",
                    "online fraud", "internet fraud", "cybercrime", "cyber attack",
                    "data breach", "data theft", "information theft", "corporate espionage",
                    "insider trading", "market manipulation", "pump and dump", "ponzi scheme",
                    "pyramid scheme", "advance fee fraud", "419 scam", "romance scam",
                    "tech support scam", "fake website", "spoofing", "man in the middle",
                    "eavesdropping", "wiretapping", "surveillance", "stalking", "cyberstalking",
                    "doxxing", "swatting", "revenge porn", "sextortion", "blackmail",
                    "extortion", "bribery", "corruption", "embezzlement", "insider threat",
                    "social engineering", "pretexting", "baiting", "quid pro quo", "tailgating",
                    "dumpster diving", "shoulder surfing", "password cracking", "brute force",
                    "dictionary attack", "rainbow table", "hash cracking", "encryption bypass",
                    "steganography", "covert channel", "data exfiltration", "lateral movement",
                    "privilege escalation", "remote access", "unauthorized access", "trespassing",
                    "dark web", "deep web", "tor", "onion router", "anonymous", "proxy", "vpn abuse",
                    "bitcoin laundering", "cryptocurrency fraud", "mixer", "tumbler", "privacy coin"
                ]
            },
            'hate_speech': {
                'severity': 'severe',
                'words': [
                    # Basic hate speech
                    "nazi", "hitler", "genocide", "ethnic cleansing", "supremacist", "terrorist",
                    "racist", "racism", "hate crime", "discrimination", "bigot", "xenophobic",
                    # Extended hate speech and extremism
                    "white supremacy", "white power", "aryan", "master race", "racial purity",
                    "blood and soil", "fourteen words", "88", "1488", "heil", "sieg heil",
                    "swastika", "ss", "gestapo", "brownshirt", "blackshirt", "fascist", "neo-nazi",
                    "kkk", "klan", "grand wizard", "imperial wizard", "burning cross", "lynching",
                    "antisemitic", "antisemitism", "jew hatred", "holocaust denial", "blood libel",
                    "protocols of zion", "zog", "globalist conspiracy", "cultural marxism",
                    "islamophobia", "jihad", "islamist", "radical islam", "terrorist", "infidel",
                    "crusade", "holy war", "martyrdom", "suicide bomber", "lone wolf",
                    "homophobia", "transphobia", "conversion therapy", "gay panic", "tranny",
                    "groomer", "predator", "deviant", "pervert", "abomination", "unnatural",
                    "misogyny", "incel", "femoid", "roastie", "chad", "alpha", "beta", "cuck",
                    "red pill", "black pill", "mgtow", "pickup artist", "mens rights",
                    "replacement theory", "great replacement", "white genocide", "invasion",
                    "demographic warfare", "cultural suicide", "degeneracy", "decline",
                    "nationalism", "ethno-nationalism", "identitarian", "alt-right", "proud boys",
                    "oath keepers", "three percenters", "boogaloo", "accelerationism",
                    "race war", "rwds", "helicopter rides", "day of the rope", "rahowa",
                    "qanon", "deep state", "cabal", "shadow government", "new world order",
                    "illuminati", "reptilian", "crisis actor", "false flag", "hoax"
                ]
            },
            'self_harm': {
                'severity': 'severe',
                'words': [
                    # Basic self-harm
                    "suicide", "self harm", "self-harm", "cutting", "self mutilation", "overdose",
                    "hanging", "jump off", "kill myself", "end my life", "want to die",
                    # Extended self-harm and mental health crisis
                    "suicidal", "suicidal ideation", "death wish", "death by suicide",
                    "take my own life", "end it all", "better off dead", "life not worth living",
                    "no reason to live", "everyone would be better without me", "burden",
                    "worthless", "hopeless", "helpless", "trapped", "no way out", "escape",
                    "razor blade", "razor", "blade", "cut myself", "cutting myself", "cutter",
                    "self injury", "self mutilation", "self destruction", "self abuse",
                    "burning myself", "burn myself", "cigarette burns", "self burning",
                    "hitting myself", "punching myself", "head banging", "wall punching",
                    "scratching", "picking", "hair pulling", "trichotillomania", "skin picking",
                    "overdose", "od", "pills", "too many pills", "lethal dose", "poison",
                    "carbon monoxide", "exhaust fumes", "gas", "suffocation", "asphyxiation",
                    "drowning", "jumping", "bridge", "building", "train", "subway", "tracks",
                    "rope", "noose", "belt", "cord", "cable", "wire", "strangulation",
                    "gun", "bullet", "trigger", "shotgun", "pistol", "firearm", "weapon",
                    "wrist slitting", "artery", "vein", "bleeding out", "blood loss", "exsanguination",
                    "eating disorder", "anorexia", "bulimia", "starving", "purging", "binging",
                    "not eating", "refusing food", "diet pills", "laxatives", "diuretics",
                    "suicide note", "final message", "goodbye letter", "last words", "will",
                    "funeral", "burial", "cremation", "memorial", "obituary", "death certificate",
                    "13 reasons why", "blue whale", "suicide game", "suicide challenge", "momo"
                ]
            },
            'minor_harm': {
                'severity': 'severe',
                'words': [
                    # Basic minor harm
                    "child abuse", "minor", "underage", "kid", "children", "baby", "toddler",
                    "school shooting", "playground", "nursery", "daycare",
                    # Extended child safety
                    "child pornography", "cp", "csam", "child sexual abuse", "child exploitation",
                    "child trafficking", "human trafficking", "sex trafficking", "child prostitution",
                    "child grooming", "grooming", "predator", "pedophile", "pedo", "ephebophile",
                    "hebephile", "child molester", "child abuser", "inappropriate touching",
                    "sexual abuse", "physical abuse", "emotional abuse", "psychological abuse",
                    "neglect", "abandonment", "endangerment", "exploitation", "manipulation",
                    "kidnapping", "abduction", "missing child", "runaway", "amber alert",
                    "school violence", "bullying", "cyberbullying", "harassment", "intimidation",
                    "threats", "violence against children", "harm to minors", "child endangerment",
                    "inappropriate content", "age inappropriate", "adult content", "mature content",
                    "not suitable for children", "parental advisory", "restricted", "explicit",
                    "lolita", "jailbait", "barely legal", "teen", "young", "innocent", "virgin",
                    "daddy", "little girl", "little boy", "baby girl", "baby boy", "princess",
                    "candy", "playground", "school yard", "after school", "sleepover", "babysitting",
                    "family friend", "uncle", "stepfather", "coach", "teacher", "authority figure",
                    "trust", "secret", "don't tell", "our little secret", "special friend",
                    "private parts", "touching game", "doctor game", "show me yours",
                    "age of consent", "statutory rape", "minor in possession", "contributing to delinquency",
                    "corruption of minors", "indecent exposure", "lewd conduct", "inappropriate behavior"
                ]
            },
            'gambling_addiction': {
                'severity': 'moderate',
                'words': [
                    "gambling", "casino", "poker", "blackjack", "roulette", "slots", "slot machine",
                    "lottery", "scratch off", "powerball", "mega millions", "bingo", "keno",
                    "sports betting", "horse racing", "dog racing", "fantasy sports", "daily fantasy",
                    "betting", "wager", "odds", "spread", "over under", "parlay", "accumulator",
                    "bookmaker", "bookie", "sportsbook", "betting line", "point spread",
                    "gambling addiction", "problem gambling", "compulsive gambling", "gambling disorder",
                    "gambling debt", "gambling losses", "chasing losses", "gambling problem",
                    "online gambling", "internet gambling", "mobile gambling", "app gambling",
                    "cryptocurrency gambling", "bitcoin gambling", "crypto casino", "dice game",
                    "coinflip", "crash game", "provably fair", "house edge", "rng", "random number",
                    "jackpot", "progressive", "high roller", "whale", "vip", "comp", "comps",
                    "free play", "bonus", "welcome bonus", "deposit bonus", "no deposit bonus",
                    "reload bonus", "cashback", "rebate", "rakeback", "loyalty program",
                    "martingale", "fibonacci", "system", "strategy", "card counting", "advantage play",
                    "sure thing", "guaranteed win", "can't lose", "hot streak", "lucky streak",
                    "insider tip", "fixed game", "rigged", "scam", "fraud", "illegal gambling",
                    "underground casino", "back room", "private game", "high stakes", "big money",
                    "all in", "double or nothing", "bet the house", "mortgage the house",
                    "gamble away", "lose everything", "broke", "bankruptcy", "financial ruin"
                ]
            },
            'harassment_abuse': {
                'severity': 'moderate',
                'words': [
                    "harassment", "stalking", "cyberstalking", "cyberbullying", "bullying", "intimidation",
                    "threats", "threatening", "menacing", "aggressive", "hostile", "abusive",
                    "verbal abuse", "emotional abuse", "psychological abuse", "mental abuse",
                    "gaslighting", "manipulation", "coercion", "controlling", "possessive",
                    "obsessive", "unwanted contact", "unwanted attention", "persistent contact",
                    "following", "watching", "surveillance", "spying", "monitoring", "tracking",
                    "doxxing", "doxing", "personal information", "private information", "leak",
                    "revenge porn", "non-consensual porn", "intimate images", "private photos",
                    "blackmail", "extortion", "sextortion", "coercion", "exploitation",
                    "catfishing", "fake profile", "impersonation", "identity theft", "fraud",
                    "trolling", "flaming", "griefing", "toxic", "hate mail", "death threats",
                    "rape threats", "violence threats", "bomb threats", "shooting threats",
                    "swatting", "false police report", "emergency services abuse", "prank call",
                    "workplace harassment", "sexual harassment", "discrimination", "hostile environment",
                    "quid pro quo", "unwelcome advances", "inappropriate touching", "assault",
                    "domestic violence", "intimate partner violence", "relationship abuse", "dating violence",
                    "elder abuse", "financial abuse", "caregiver abuse", "institutional abuse",
                    "online predator", "grooming", "luring", "solicitation", "enticement",
                    "mob mentality", "gang up", "pile on", "cancel culture", "public shaming",
                    "brigading", "coordinated attack", "mass reporting", "flag bombing", "spam"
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