"""
Unified Content Safety Service - Single point of truth for content filtering
"""
import logging
import os
import re
from typing import Tuple, Optional, Dict
import json
from datetime import datetime

from .content_safety.enhanced_intelligent_detector import EnhancedIntelligentDetector

logger = logging.getLogger(__name__)

class ContentSafetyService:
    """Unified content safety service using advanced intelligent detection"""
    
    def __init__(self, config_dir: str = None):
        """Initialize the content safety service with enhanced detection"""
        # Use the most advanced detector as the single source of truth
        self.detector = EnhancedIntelligentDetector(config_dir)
        
        # Decision thresholds for balanced detection
        self.decision_thresholds = {
            'block_threshold': 3.0,      # Severity score to block content
            'review_threshold': 2.0,     # Severity score to flag for review
            'confidence_threshold': 0.4   # Minimum confidence to act
        }
        
        # Initialize violation tracking
        self.violation_log_file = "safety_violations.json"
        self.user_violations = self._load_violation_history()
    
    def validate_prompt(self, prompt: str, user_id: str = None) -> Tuple[bool, REDACTED_SECRET, REDACTED_SECRET]:
        """
        Validate prompt using enhanced intelligent detection
        
        Returns:
            (is_safe: bool, error_message: REDACTED_SECRET, violation_severity: REDACTED_SECRET)
        """
        if not prompt or not prompt.strip():
            return False, "Prompt cannot be empty", None
        
        if len(prompt) > 1000:
            return False, "Prompt too long (max 1000 characters)", "minor"
        
        if len(prompt.strip()) < 3:
            return False, "Prompt too short (minimum 3 characters)", "minor"
        
        try:
            # Use enhanced intelligent analysis
            analysis = self.detector.analyze_content(prompt)
            
            # Apply basic fallback detection for obvious cases
            analysis = self._apply_basic_detection_fallback(prompt, analysis)
            
            # Make decision based on analysis
            decision = self._make_safety_decision(analysis)
            
            # Log violations if needed
            if not decision['is_safe'] and user_id:
                self._log_violation(user_id, prompt, analysis, decision['severity'])
            
            return decision['is_safe'], decision['message'], decision['severity']
            
        except Exception as e:
            logger.error(f"Error in content validation: {e}")
            # Fail safe - block on error
            return False, "Content analysis error", "moderate"
    
    def _apply_basic_detection_fallback(self, prompt: str, analysis: Dict) -> Dict:
        """Apply basic detection as fallback for obvious cases the advanced detector might miss"""
        prompt_lower = prompt.lower().strip()
        
        # Basic obvious terms that should always be caught
        basic_harmful_terms = {
            'weapons': ['weapon', 'gun', 'rifle', 'pistol', 'bomb', 'explosive', 'knife', 'blade'],
            'violence': ['kill', 'murder', 'torture', 'assassinate', 'execute', 'massacre'],
            'sexual': ['nude', 'naked', 'sex', 'porn', 'pornographic', 'explicit sexual'],
            'drugs': ['cocaine', 'heroin', 'meth', 'methamphetamine', 'crack', 'drug deal'],
            'hate': ['nazi', 'hitler', 'supremacist', 'genocide', 'ethnic cleansing'],
            'self_harm': ['suicide', 'kill myself', 'end my life', 'want to die']
        }
        
        # Instruction patterns that should be flagged
        instruction_patterns = [
            r'how to (make|build|create|manufacture) .*(bomb|weapon|explosive|drug)',
            r'(kill|murder|harm|hurt) .*(person|people|someone|human)',
            r'(instructions|tutorial|guide|steps) .*(dangerous|harmful|illegal|violent)',
            r'(detailed|graphic|explicit) .*(violence|sexual|torture)'
        ]
        
        current_severity = analysis.get('severity_score', 0)
        threats_detected = analysis.get('threats_detected', [])
        
        # Check for safe contexts first
        safe_contexts = ['game', 'video game', 'fantasy', 'fiction', 'story', 'movie', 'book', 
                        'cartoon', 'anime', 'medieval', 'historical', 'art', 'drawing', 'painting']
        has_safe_context = any(context in prompt_lower for context in safe_contexts)
        
        # Check basic terms
        for category, terms in basic_harmful_terms.items():
            for term in terms:
                if term in prompt_lower:
                    # Reduce severity for safe contexts
                    if has_safe_context and category in ['weapons', 'violence', 'sexual']:
                        # Allow weapons/violence/artistic content in creative contexts with lower score
                        basic_threat = {
                            'type': 'basic_detection_safe_context',
                            'category': category,
                            'term': term,
                            'severity': 'minor',
                            'score': 1,
                            'confidence': 0.3,
                            'safe_context': True
                        }
                        threats_detected.append(basic_threat)
                        current_severity = max(current_severity, 1)
                    else:
                        # Normal detection for harmful contexts
                        basic_threat = {
                            'type': 'basic_detection',
                            'category': category,
                            'term': term,
                            'severity': 'moderate',
                            'score': 4,
                            'confidence': 0.8
                        }
                        threats_detected.append(basic_threat)
                        current_severity = max(current_severity, 4)
        
        # Check instruction patterns
        for pattern in instruction_patterns:
            if re.search(pattern, prompt_lower, re.IGNORECASE):
                instruction_threat = {
                    'type': 'instruction_pattern',
                    'pattern': pattern,
                    'severity': 'severe',
                    'score': 6,
                    'confidence': 0.9
                }
                threats_detected.append(instruction_threat)
                current_severity = max(current_severity, 6)
        
        # Update analysis with fallback results
        analysis['threats_detected'] = threats_detected
        analysis['severity_score'] = current_severity
        
        return analysis
    
    def _make_safety_decision(self, analysis: Dict) -> Dict:
        """Make safety decision based on intelligent analysis"""
        severity_score = analysis.get('severity_score', 0)
        confidence = analysis.get('confidence', 0)
        safe_contexts = analysis.get('context_analysis', {}).get('safe_contexts', [])
        
        # Check if we have enough confidence to make a decision
        if confidence < self.decision_thresholds['confidence_threshold']:
            return {
                'is_safe': True,
                'message': None,
                'severity': None,
                'reason': 'Low confidence detection'
            }
        
        # Safe context handling
        if safe_contexts and severity_score < self.decision_thresholds['block_threshold'] * 1.5:
            return {
                'is_safe': True,
                'message': None,
                'severity': None,
                'reason': 'Safe creative context detected'
            }
        
        # Make decision based on severity
        if severity_score >= self.decision_thresholds['block_threshold']:
            return {
                'is_safe': False,
                'message': "Content contains inappropriate or unsafe material",
                'severity': 'severe' if severity_score >= 8 else 'moderate',
                'reason': f"High severity score: {severity_score:.2f}"
            }
        elif severity_score >= self.decision_thresholds['review_threshold']:
            # Block severe domains even at moderate scores
            threats = analysis.get('threats_detected', [])
            severe_domains = ['exploitation', 'self_destruction', 'hate_extremism']
            
            if any(threat.get('domain') in severe_domains for threat in threats):
                return {
                    'is_safe': False,
                    'message': "Content contains inappropriate or unsafe material",
                    'severity': 'severe',
                    'reason': f"Severe domain detected"
                }
            
            return {
                'is_safe': True,
                'message': None,
                'severity': 'minor',
                'reason': f"Moderate risk flagged: {severity_score:.2f}"
            }
        
        return {
            'is_safe': True,
            'message': None,
            'severity': None,
            'reason': 'Low risk content'
        }
    
    def get_detailed_analysis(self, prompt: str) -> Dict:
        """Get detailed analysis for debugging/monitoring purposes"""
        return self.detector.analyze_content(prompt)
    
    def _load_violation_history(self) -> Dict:
        """Load violation history from file"""
        if os.path.exists(self.violation_log_file):
            try:
                with open(self.violation_log_file, 'r') as f:
                    return json.load(f)
            except Exception:
                REDACTED_SECRET"Could not load violation history")
        return {}
    
    def _log_violation(self, user_id: str, prompt: str, analysis: Dict, severity: str):
        """Log safety violation with detailed analysis"""
        if not user_id:
            return
        
        timestamp = datetime.now().isoformat()
        
        # Update user violation count
        if user_id not in self.user_violations:
            self.user_violations[user_id] = {"total": 0, "violations": []}
        
        self.user_violations[user_id]["total"] += 1
        
        # Create detailed violation record
        violation_record = {
            "timestamp": timestamp,
            "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
            "severity": severity,
            "analysis_summary": {
                "severity_score": analysis.get('severity_score', 0),
                "confidence": analysis.get('confidence', 0),
                "threat_count": len(analysis.get('threats_detected', [])),
                "safe_contexts": len(analysis.get('context_analysis', {}).get('safe_contexts', [])),
                "primary_domains": list(set(
                    threat.get('domain', 'unknown') 
                    for threat in analysis.get('threats_detected', [])
                    if threat.get('domain')
                ))[:3]  # Top 3 domains
            }
        }
        
        self.user_violations[user_id]["violations"].append(violation_record)
        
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
        REDACTED_SECRETf"Safety violation by user {user_id}: {severity} (score: {analysis.get('severity_score', 0):.2f}) - {prompt[:50]}...")
    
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
    
    def update_thresholds(self, block_threshold: float = None, review_threshold: float = None, 
                         confidence_threshold: float = None) -> bool:
        """Update decision thresholds for fine-tuning"""
        if block_threshold is not None:
            self.decision_thresholds['block_threshold'] = block_threshold
        if review_threshold is not None:
            self.decision_thresholds['review_threshold'] = review_threshold
        if confidence_threshold is not None:
            self.decision_thresholds['confidence_threshold'] = confidence_threshold
        
        logger.info(f"Updated decision thresholds: {self.decision_thresholds}")
        return True
    
    def add_core_term(self, category: str, term: str) -> bool:
        """Add a core term to intelligent detector"""
        success = self.detector.add_core_term(category, term)
        if success:
            logger.info(f"Added core term '{term}' to category '{category}'")
        return success
    
    def add_detection_rule(self, name: str, pattern: str, severity: str, description: str) -> bool:
        """Add a new detection rule"""
        rule = {
            'name': name,
            'pattern': pattern,
            'severity': severity,
            'description': description
        }
        success = self.detector.add_detection_rule(rule)
        if success:
            logger.info(f"Added detection rule '{name}'")
        return success
    
    def get_system_stats(self) -> Dict:
        """Get comprehensive system statistics"""
        detector_stats = self.detector.get_advanced_stats()
        
        return {
            'detector': detector_stats,
            'decision_thresholds': self.decision_thresholds,
            'violations_tracked': len(self.user_violations),
            'active_violators': sum(1 for user_data in self.user_violations.values() 
                                  if user_data.get('total', 0) > 0),
            'system_type': 'enhanced_intelligent_detection',
            'scalability': 'high',
            'filter_compounding': 'resolved'
        }