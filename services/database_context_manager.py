"""
Database Context Manager
Centralized Flask application context management for all database operations
"""

import logging
import functools
from typing import Any, Callable, Optional, TypeVar, Union
from contextlib import contextmanager
from threading import current_thread
from flask import Flask

logger = logging.getLogger(__name__)

# Type variable for function return types
F = TypeVar('F', bound=Callable[..., Any])

class DatabaseContextManager:
    """
    Centralized database context manager that ensures all database operations
    have proper Flask application context
    """
    
    def __init__(self, flask_app: Optional[Flask] = None):
        """
        Initialize the database context manager
        
        Args:
            flask_app: Flask application instance
        """
        self._app = flask_app
        self._initialized = False
        logger.info("Database context manager initialized")
    
    def set_app(self, app: Flask) -> None:
        """
        Set the Flask application instance
        
        Args:
            app: Flask application instance
        """
        self._app = app
        self._initialized = True
        logger.info("Flask app set in database context manager")
    
    @property
    def is_initialized(self) -> bool:
        """Check if the context manager is properly initialized"""
        return self._initialized and self._app is not None
    
    @contextmanager
    def get_context(self):
        """
        Context manager that ensures database operations have Flask app context
        
        Yields:
            None: Context is ready for database operations
            
        Raises:
            RuntimeError: If Flask app is not set
        """
        if not self.is_initialized:
            raise RuntimeError(
                "Database context manager not initialized. "
                "Call set_app() with Flask instance first."
            )
        
        # Check if we're already in an app context
        try:
            from flask import current_app
            if current_app._get_current_object() is self._app:
                # Already in the correct app context
                yield
                return
        except RuntimeError:
            # Not in an app context, need to create one
            pass
        
        # Create new app context
        with self._app.app_context():
            yield
    
    def with_context(self, func: F) -> F:
        """
        Decorator that ensures function runs with Flask app context
        
        Args:
            func: Function to wrap
            
        Returns:
            Wrapped function that runs in app context
        """
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with self.get_context():
                return func(*args, **kwargs)
        
        return wrapper
    
    async def async_with_context(self, func: Callable, *args, **kwargs) -> Any:
        """
        Run an async function with Flask app context
        
        Args:
            func: Async function to run
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
        """
        with self.get_context():
            return await func(*args, **kwargs)
    
    def sync_with_context(self, func: Callable, *args, **kwargs) -> Any:
        """
        Run a sync function with Flask app context
        
        Args:
            func: Sync function to run
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
        """
        with self.get_context():
            return func(*args, **kwargs)
    
    def ensure_context(self, operation_name: str = "database operation") -> None:
        """
        Ensure we have proper Flask app context, raise if not
        
        Args:
            operation_name: Name of operation for error message
            
        Raises:
            RuntimeError: If no proper context available
        """
        if not self.is_initialized:
            raise RuntimeError(
                f"Cannot perform {operation_name}: "
                "Database context manager not initialized"
            )
        
        try:
            from flask import current_app
            if current_app._get_current_object() is not self._app:
                raise RuntimeError(
                    f"Cannot perform {operation_name}: "
                    "Wrong Flask app context"
                )
        except RuntimeError as e:
            if "not in application context" in str(e).lower():
                raise RuntimeError(
                    f"Cannot perform {operation_name}: "
                    "No Flask application context available"
                )
            raise
    
    def with_atomic_transaction(self, func: F) -> F:
        """
        Decorator that ensures function runs with Flask app context AND atomic transaction
        SECURITY FIX: Prevents race conditions in credit operations
        
        Args:
            func: Function to wrap
            
        Returns:
            Wrapped function that runs in app context with atomic transaction
        """
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with self.get_context():
                from models import db
                try:
                    # Start transaction
                    result = func(*args, **kwargs)
                    # Only commit if function completed successfully
                    db.session.commit()
                    return result
                except Exception as e:
                    # Rollback on any error
                    db.session.rollback()
                    logger.error(f"Database transaction rolled back due to error: {e}")
                    raise
        
        return wrapper

# Global instance
_context_manager = DatabaseContextManager()

def get_context_manager() -> DatabaseContextManager:
    """Get the global database context manager instance"""
    return _context_manager

def init_context_manager(app: Flask) -> None:
    """Initialize the global context manager with Flask app"""
    _context_manager.set_app(app)

def with_db_context(func: F) -> F:
    """Decorator for functions that need database context"""
    return _context_manager.with_context(func)

def with_atomic_transaction(func: F) -> F:
    """Decorator for functions that need atomic database transactions (SECURITY FIX)"""
    return _context_manager.with_atomic_transaction(func)

@contextmanager
def db_context():
    """Context manager for database operations"""
    with _context_manager.get_context():
        yield

def ensure_db_context(operation_name: str = "database operation") -> None:
    """Ensure proper database context exists"""
    _context_manager.ensure_context(operation_name)