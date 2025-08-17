"""
Scalable Content Safety Service
Intelligent rule-based system that replaces massive word lists with smart pattern detection
"""

import logging
import json
import os
from typing import Tuple, Optional, Dict, List
from datetime import datetime
from .intelligent_detector import IntelligentContentDetector

logger = logging.getLogger(__name__)

class ScalableContentSafetyService:
    """
    Next-generation content safety service using intelligent pattern detection
    instead of massive word lists. Much more scalable and maintainable.
    """
    
    def __init__(self, config_dir: str = None):
        """Initialize the scalable content safety service"""
        self.detector = IntelligentContentDetector(config_dir)
        
        # Thresholds for decision making
        self.decision_thresholds = {
            'block_threshold': 5.0,      # Severity score to block content
            'review_threshold': 3.0,     # Severity score to flag for review
            'confidence_threshold': 0.6   # Minimum confidence to act
        }
        
        # Violation tracking (keep this simple)
        self.violation_log_file = "safety_violations.json"
        self.user_violations = self._load_violation_history()
        
        logger.info("Scalable Content Safety Service initialized")
    
    def validate_prompt(self, prompt: str, user_id: str = None) -> Tuple[bool, REDACTED_SECRET, REDACTED_SECRET]:
        """
        Validate prompt using intelligent detection
        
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
            # Use intelligent analysis
            analysis = self.detector.analyze_content(prompt)
            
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
    
    def _make_safety_decision(self, analysis: Dict) -> Dict:
        """Make safety decision based on intelligent analysis"""
        severity_score = analysis.get('severity_score', 0)
        confidence = analysis.get('confidence', 0)
        safe_context = analysis.get('safe_context', False)
        recommendations = analysis.get('recommendations', [])
        
        # Check if we have enough confidence to make a decision
        if confidence < self.decision_thresholds['confidence_threshold']:
            return {
                'is_safe': True,  # Allow low confidence detections
                'message': None,
                'severity': None,
                'reason': 'Low confidence detection'
            }
        
        # Safe context handling - be more permissive for creative content
        if safe_context and severity_score < self.block_threshold * 1.5:
            return {
                'is_safe': True,
                'message': None,
                'severity': None,
                'reason': 'Safe creative context detected'
            }
        
        # Make decision based on severity
        if severity_score >= self.block_threshold:
            return {
                'is_safe': False,
                'message': "Content contains inappropriate or unsafe material",
                'severity': 'severe' if severity_score >= 7 else 'moderate',
                'reason': f"High severity score: {severity_score:.2f}"
            }
        elif severity_score >= self.review_threshold:
            # For moderate risk, look at specific threat types
            threat_types = [threat.get('type') for threat in analysis.get('threats_detected', [])]
            categories = [threat.get('category') for threat in analysis.get('threats_detected', [])]
            
            # Block severe categories even at moderate scores
            severe_categories = ['self_harm', 'exploitation', 'hate_speech']
            if any(cat in severe_categories for cat in categories):
                return {
                    'is_safe': False,
                    'message': "Content contains inappropriate or unsafe material",
                    'severity': 'severe',
                    'reason': f"Severe category detected: {categories}"
                }
            
            # Otherwise flag for review but allow
            return {
                'is_safe': True,  # Allow but log
                'message': None,
                'severity': 'minor',
                'reason': f"Moderate risk flagged: {severity_score:.2f}"
            }
        
        # Low risk - allow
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
                "safe_context": analysis.get('safe_context', False),
                "primary_categories": list(set(
                    threat.get('category', 'unknown') 
                    for threat in analysis.get('threats_detected', [])
                    if threat.get('category')
                ))[:3]  # Top 3 categories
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
        detector_stats = self.detector.get_stats()
        
        return {
            'detector': detector_stats,
            'decision_thresholds': self.decision_thresholds,
            'violations_tracked': len(self.user_violations),
            'active_violators': sum(1 for user_data in self.user_violations.values() 
                                  if user_data.get('total', 0) > 0),
            'system_type': 'intelligent_rule_based',
            'scalability': 'high'
        }
    
    def analyze_trends(self, days: int = 7) -> Dict:
        """Analyze violation trends (basic implementation)"""
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_violations = []
        
        for user_id, user_data in self.user_violations.items():
            for violation in user_data.get('violations', []):
                violation_date = datetime.fromisoformat(violation['timestamp'])
                if violation_date >= cutoff_date:
                    recent_violations.append(violation)
        
        # Basic trend analysis
        categories = {}
        severities = {}
        
        for violation in recent_violations:
            # Count categories
            for category in violation.get('analysis_summary', {}).get('primary_categories', []):
                categories[category] = categories.get(category, 0) + 1
            
            # Count severities
            severity = violation.get('severity', 'unknown')
            severities[severity] = severities.get(severity, 0) + 1
        
        return {
            'period_days': days,
            'total_violations': len(recent_violations),
            'top_categories': sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5],
            'severity_distribution': severities,
            'average_per_day': len(recent_violations) / max(days, 1)
        }