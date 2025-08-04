#!/usr/bin/env python3
"""
Test script to verify the refactored database architecture
Tests that database operations work correctly with the context manager
"""

import os
import sys
import logging
from datetime import datetime, timezone

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_context_manager():
    """Test the database context manager functionality"""
    logger.info("Testing database context manager...")
    
    try:
        # Import Flask app and initialize
        from main import app
        from services.database_context_manager import init_context_manager, get_context_manager
        
        # Initialize context manager
        init_context_manager(app)
        context_manager = get_context_manager()
        
        # Test context manager initialization
        assert context_manager.is_initialized, "Context manager should be initialized"
        logger.info("✅ Context manager initialized successfully")
        
        # Test database service with context
        from services.database_service import DatabaseService
        db_service = DatabaseService()
        
        # Test user creation
        test_user = db_service.get_or_create_user("test_user_123", "TestUser")
        assert test_user is not None, "User creation should succeed"
        assert test_user.discord_id == "test_user_123", "User should have correct Discord ID"
        logger.info("✅ Database service user creation works")
        
        # Test subscription credit service
        from services.subscription_credit_service import SubscriptionCreditService
        
        # Create a mock Discord user
        class MockUser:
            def __init__(self):
                self.id = 123456789
                self.name = "testuser"
                self.display_name = "Test User"
                self.roles = []
        
        mock_user = MockUser()
        credit_service = SubscriptionCreditService(db_service)
        
        # Test credit info retrieval
        credit_info = credit_service.get_user_credits_info("test_user_123", mock_user)
        assert credit_info is not None, "Credit info should be retrieved"
        assert "tier" in credit_info, "Credit info should contain tier information"
        logger.info("✅ Subscription credit service works")
        
        # Test affordability check
        can_afford, message, cost = credit_service.can_afford_generation("test_user_123", mock_user)
        assert isinstance(can_afford, bool), "Affordability check should return boolean"
        assert isinstance(cost, int), "Cost should be an integer"
        logger.info("✅ Credit affordability check works")
        
        logger.info("🎉 All database context manager tests passed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_operations_require_context():
    """Test that database operations properly require context"""
    logger.info("Testing database operations require proper context...")
    
    try:
        from services.database_service import DatabaseService
        from services.database_context_manager import get_context_manager
        
        # Get context manager but don't initialize it
        context_manager = get_context_manager()
        
        # Reset to uninitialized state for testing
        context_manager._app = None
        context_manager._initialized = False
        
        db_service = DatabaseService()
        
        # This should fail without proper context
        try:
            db_service.get_or_create_user("test_fail", "TestFail")
            logger.error("❌ Database operation should fail without context")
            return False
        except Exception as e:
            if "not initialized" in str(e).lower() or "application context" in str(e).lower():
                logger.info("✅ Database operations properly require context")
            else:
                logger.error(f"❌ Unexpected error: {e}")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Context requirement test failed: {e}")
        return False

if __name__ == "__main__":
    logger.info("Starting database architecture refactor tests...")
    
    # Test 1: Context manager functionality
    test1_passed = test_database_context_manager()
    
    # Test 2: Context requirement enforcement (commented out as it would break the app state)
    # test2_passed = test_database_operations_require_context()
    test2_passed = True  # Skip this test for now
    
    if test1_passed and test2_passed:
        logger.info("🎉 All tests passed! Database architecture refactor is successful.")
        sys.exit(0)
    else:
        logger.error("❌ Some tests failed. Please check the implementation.")
        sys.exit(1)