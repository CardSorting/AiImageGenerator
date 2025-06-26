"""
WooCommerce Service - SOLID Compliant Implementation
This is the new main WooCommerce service that replaces the legacy monolithic implementation.
Uses the SOLID architecture with specialized services for enhanced maintainability.
"""

# Import the new SOLID-compliant service as the main implementation
from .woocommerce_service_v2 import WooCommerceService

# This ensures backward compatibility while using the new architecture
__all__ = ['WooCommerceService']