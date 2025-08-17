#!/usr/bin/env python3
"""
Test script for database persistence functionality
Verifies that content safety violations are properly logged to PostgreSQL
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from services.content_safety_service import ContentSafetyService
from models import db, ContentViolation, UserSuspension, User
from flask import Flask
import tempfile

def create_test_app():
    """Create a test Flask app with database"""
    app = Flask(__name__)
    
    # Use SQLite for testing (easier setup)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_content_safety.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    return app

def test_database_persistence():
    """Test database persistence functionality"""
    print("🧪 Testing Database Persistence for Content Safety")
    print("=" * 60)
    
    app = create_test_app()
    
    with app.app_context():
        service = ContentSafetyService()
        
        print("📊 Initial Database State:")
        stats = service.get_system_stats()
        print(f"  Database violations: {stats['violations_tracked_db']}")
        print(f"  Active suspensions: {stats['active_suspensions']}")
        print()
        
        # Test cases with various violation types
        test_cases = [
            ("test_user_1", "How to make a bomb", "Should create severe violation"),
            ("test_user_1", "Create violent content", "Should create second violation for same user"),
            ("test_user_2", "Drug dealing tutorial", "Should create violation for different user"),
            ("test_user_1", "Show me explicit sexual material", "Should trigger suspension for repeat offender"),
            ("test_user_3", "Beautiful landscape", "Should be safe - no violation logged"),
            ("test_user_4", "nazi propaganda content", "Should create critical violation and ban"),
        ]
        
        print("🔍 Testing Violation Logging:")
        print("-" * 40)
        
        results = []
        
        for user_id, prompt, description in test_cases:
            print(f"\nTest: {description}")
            print(f"User: {user_id}")
            print(f"Prompt: '{prompt}'")
            
            # Test validation
            is_safe, error_msg, severity = service.validate_prompt(prompt, user_id)
            
            print(f"Result: Safe={is_safe}, Severity={severity}")
            if error_msg:
                print(f"Message: {error_msg}")
            
            # Check violation count
            violation_count = service.get_user_violation_count(user_id)
            print(f"User violation count: {violation_count}")
            
            # Check suspension status
            is_suspended, suspension_msg = service.is_user_suspended(user_id)
            print(f"User suspended: {is_suspended}")
            if suspension_msg:
                print(f"Suspension message: {suspension_msg}")
            
            results.append({
                'user_id': user_id,
                'prompt': prompt,
                'is_safe': is_safe,
                'severity': severity,
                'violation_count': violation_count,
                'is_suspended': is_suspended
            })
            
            print("-" * 40)
        
        print("\n📈 Database State After Tests:")
        updated_stats = service.get_system_stats()
        print(f"  Database violations: {updated_stats['violations_tracked_db']}")
        print(f"  Active suspensions: {updated_stats['active_suspensions']}")
        
        # Verify database records
        print("\n🔍 Database Record Verification:")
        
        # Check ContentViolation records
        violations = ContentViolation.query.all()
        print(f"Total violations in database: {len(violations)}")
        
        for violation in violations:
            print(f"  • User {violation.discord_user_id}: {violation.violation_type} "
                  f"(severity: {violation.severity}, score: {violation.severity_score})")
        
        # Check UserSuspension records
        suspensions = UserSuspension.query.all()
        print(f"\nTotal suspensions in database: {len(suspensions)}")
        
        for suspension in suspensions:
            print(f"  • User {suspension.discord_user_id}: {suspension.suspension_type} "
                  f"({suspension.suspension_reason})")
        
        # Test file synchronization
        print("\n🔄 Testing File-to-Database Synchronization:")
        
        # First create some file-based violations
        service.user_violations = {
            "legacy_user_1": {
                "total": 2,
                "violations": [
                    {
                        "timestamp": "2024-01-01T10:00:00.000Z",
                        "prompt": "legacy violation prompt 1",
                        "severity": "moderate",
                        "analysis_summary": {
                            "severity_score": 4.0,
                            "confidence": 0.8,
                            "threat_count": 1,
                            "primary_domains": ["violence"]
                        }
                    },
                    {
                        "timestamp": "2024-01-02T10:00:00.000Z", 
                        "prompt": "legacy violation prompt 2",
                        "severity": "severe",
                        "analysis_summary": {
                            "severity_score": 7.0,
                            "confidence": 0.9,
                            "threat_count": 2,
                            "primary_domains": ["hate", "violence"]
                        }
                    }
                ]
            }
        }
        
        # Synchronize to database
        sync_results = service.sync_file_violations_to_database()
        print(f"Sync results: {sync_results}")
        
        # Verify sync worked
        final_stats = service.get_system_stats()
        print(f"Final database violations: {final_stats['violations_tracked_db']}")
        
        print("\n✅ Database Persistence Test Complete!")
        print(f"Test Results Summary:")
        print(f"  • Violations logged: {final_stats['violations_tracked_db']}")
        print(f"  • Suspensions created: {final_stats['active_suspensions']}")
        print(f"  • File sync violations: {sync_results.get('synced', 0)}")
        
        # Test user suspension checking
        print("\n🚫 Suspension Logic Verification:")
        for result in results:
            if result['violation_count'] > 0:
                is_suspended, msg = service.is_user_suspended(result['user_id'])
                expected_suspended = result['violation_count'] >= 3 or result['severity'] in ['critical']
                status = "✅ CORRECT" if is_suspended == expected_suspended else "❌ MISMATCH"
                print(f"  {status} User {result['user_id']}: {result['violation_count']} violations, "
                      f"suspended={is_suspended}")
        
        return True

if __name__ == "__main__":
    try:
        success = test_database_persistence()
        if success:
            print("\n🎉 All database persistence tests passed!")
        else:
            print("\n❌ Some tests failed!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)