"""
Button Operation Manager
Centralized management for all button operations with collision prevention
Uses existing ProductCategoryMappingService for proper separation of concerns
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from services.woocommerce.product_category_mapping_service import ProductCategoryMappingService

logger = logging.getLogger(__name__)

class ButtonOperationManager:
    """Manages button operations with collision prevention and state tracking"""
    
    def __init__(self, image_service=None):
        self.image_service = image_service
        self.product_mapping_service = ProductCategoryMappingService()
        self.active_operations: Dict[str, Dict[str, Any]] = {}
        self.operation_history: Dict[str, list] = {}
        self.cooldown_period = timedelta(seconds=5)  # 5-second cooldown between operations
        logger.info("Button operation manager initialized with product category mapping service")
        
    def _generate_operation_key(self, user_id: int, product_type: str) -> str:
        """Generate unique operation key"""
        return f"{user_id}_{product_type}"
        
    def is_operation_allowed(self, user_id: int, product_type: str) -> Dict[str, Any]:
        """Check if operation is allowed (no collision, within cooldown)"""
        operation_key = self._generate_operation_key(user_id, product_type)
        
        # Check if operation is currently active
        if operation_key in self.active_operations:
            operation = self.active_operations[operation_key]
            return {
                'allowed': False,
                'reason': 'operation_in_progress',
                'message': f"Already generating {product_type} mockup",
                'estimated_completion': operation.get('estimated_completion')
            }
        
        # Check cooldown period
        if operation_key in self.operation_history:
            history = self.operation_history[operation_key]
            if history:
                last_operation = history[-1]
                time_since_last = datetime.now() - last_operation['completed_at']
                if time_since_last < self.cooldown_period:
                    remaining_cooldown = self.cooldown_period - time_since_last
                    return {
                        'allowed': False,
                        'reason': 'cooldown_active',
                        'message': f"Please wait {remaining_cooldown.seconds} seconds before generating another {product_type}",
                        'remaining_seconds': remaining_cooldown.seconds
                    }
        
        return {'allowed': True}
    
    async def execute_button_operation(self, user_id: int, username: str, 
                                     product_type: str, product_name: str,
                                     original_prompt: str, image_bytes: bytes) -> Dict[str, Any]:
        """Execute button operation with full collision prevention"""
        operation_key = self._generate_operation_key(user_id, product_type)
        
        # Check if operation is allowed
        permission_check = self.is_operation_allowed(user_id, product_type)
        if not permission_check['allowed']:
            return {
                'success': False,
                'error': permission_check['reason'],
                'message': permission_check['message']
            }
        
        # Register operation as active
        operation_info = {
            'user_id': user_id,
            'username': username,
            'product_type': product_type,
            'product_name': product_name,
            'started_at': datetime.now(),
            'estimated_completion': datetime.now() + timedelta(seconds=30)
        }
        self.active_operations[operation_key] = operation_info
        
        try:
            logger.info(f"Starting button operation: {operation_key}")
            
            # Execute mockup generation
            if not self.image_service:
                raise Exception("Image service not available")
            
            result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=image_bytes,
                original_prompt=original_prompt,
                user_name=username,
                user_id=user_id,
                product_category=product_type
            )
            
            if result and result.get('success'):
                logger.info(f"Button operation completed successfully: {operation_key}")
                self._record_successful_operation(operation_key, operation_info)
                
                # Queue WooCommerce product sync for the generated mockup
                mockup_image_bytes = result.get('image_bytes')
                if mockup_image_bytes and self.image_service:
                    try:
                        await self.image_service.queue_category_product_sync(
                            image_bytes=mockup_image_bytes,
                            prompt=original_prompt,
                            user_name=username,
                            user_id=user_id,
                            product_category=product_type
                        )
                        logger.info(f"Queued WooCommerce product sync for {product_type} mockup")
                    except Exception as sync_error:
                        logger.error(f"Failed to queue WooCommerce sync for {product_type}: {sync_error}")
                        # Don't fail the operation, just log the sync error
                
                return {
                    'success': True,
                    'image_bytes': result.get('image_bytes'),
                    'metadata': result.get('metadata', {}),
                    'product_name': product_name,
                    'prompt': original_prompt
                }
            else:
                logger.error(f"Button operation failed: {operation_key}")
                self._record_failed_operation(operation_key, operation_info, "Generation failed")
                return {
                    'success': False,
                    'error': 'generation_failed',
                    'message': f"Failed to generate {product_name} mockup"
                }
                
        except Exception as e:
            logger.error(f"Button operation error {operation_key}: {e}")
            self._record_failed_operation(operation_key, operation_info, str(e))
            return {
                'success': False,
                'error': 'unexpected_error',
                'message': str(e)
            }
        finally:
            # Remove from active operations
            if operation_key in self.active_operations:
                del self.active_operations[operation_key]
    
    def _record_successful_operation(self, operation_key: str, operation_info: Dict[str, Any]):
        """Record successful operation in history"""
        if operation_key not in self.operation_history:
            self.operation_history[operation_key] = []
        
        self.operation_history[operation_key].append({
            'started_at': operation_info['started_at'],
            'completed_at': datetime.now(),
            'status': 'success',
            'product_type': operation_info['product_type']
        })
        
        # Keep only last 10 operations per key
        if len(self.operation_history[operation_key]) > 10:
            self.operation_history[operation_key] = self.operation_history[operation_key][-10:]
    
    def _record_failed_operation(self, operation_key: str, operation_info: Dict[str, Any], error: str):
        """Record failed operation in history"""
        if operation_key not in self.operation_history:
            self.operation_history[operation_key] = []
        
        self.operation_history[operation_key].append({
            'started_at': operation_info['started_at'],
            'completed_at': datetime.now(),
            'status': 'failed',
            'product_type': operation_info['product_type'],
            'error': error
        })
        
        # Keep only last 10 operations per key
        if len(self.operation_history[operation_key]) > 10:
            self.operation_history[operation_key] = self.operation_history[operation_key][-10:]
    
    def get_operation_stats(self) -> Dict[str, Any]:
        """Get operation statistics"""
        active_count = len(self.active_operations)
        total_operations = sum(len(history) for history in self.operation_history.values())
        
        successful_operations = 0
        failed_operations = 0
        
        for history in self.operation_history.values():
            for op in history:
                if op['status'] == 'success':
                    successful_operations += 1
                else:
                    failed_operations += 1
        
        return {
            'active_operations': active_count,
            'total_operations': total_operations,
            'successful_operations': successful_operations,
            'failed_operations': failed_operations,
            'success_rate': successful_operations / max(total_operations, 1) * 100
        }
    
    def get_active_operations(self) -> Dict[str, Dict[str, Any]]:
        """Get currently active operations"""
        return self.active_operations.copy()
    
    def cleanup_old_history(self, max_age_hours: int = 24):
        """Clean up old operation history"""
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        for operation_key in list(self.operation_history.keys()):
            history = self.operation_history[operation_key]
            filtered_history = [
                op for op in history 
                if op['completed_at'] > cutoff_time
            ]
            
            if filtered_history:
                self.operation_history[operation_key] = filtered_history
            else:
                del self.operation_history[operation_key]