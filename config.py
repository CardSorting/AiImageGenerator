import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration class for the Discord bot"""
    
    def __init__(self):
        # Discord configuration
        self.discord_bot_token = os.getenv("DISCORD_BOT_TOKEN")
        
        # Replicate configuration (switched from OpenAI to Seedream 3)
        self.replicate_api_token = os.getenv("REPLICATE_API_TOKEN")
        
        # Runware configuration for flux kontext image editing
        self.runware_api_key = os.getenv("RUNWARE_API_KEY")
        
        # FAL AI configuration for FLUX.1 Kontext image editing (deprecated, keeping for backward compatibility)
        self.fal_api_key = os.getenv("FAL_KEY")
        
        # WooCommerce configuration - use Replit secrets
        self.woocommerce_store_url = os.getenv("WOOCOMMERCE_STORE_URL")
        self.woocommerce_consumer_key = os.getenv("WOOCOMMERCE_CONSUMER_KEY")
        self.woocommerce_consumer_secret = os.getenv("WOOCOMMERCE_CONSUMER_SECRET")
        
        # WordPress media upload credentials (optional for enhanced image handling)
        self.wp_username = os.getenv("WP_USERNAME")
        self.wp_password = os.getenv("WP_APP_PASSWORD")  # WordPress application password
        
        # Enable WooCommerce if all credentials are available
        self.woocommerce_enabled = bool(self.woocommerce_store_url and 
                                      self.woocommerce_consumer_key and 
                                      self.woocommerce_consumer_secret)
        
        # Rate limiting configuration
        self.rate_limit_max_uses = int(os.getenv("RATE_LIMIT_MAX_USES", "3"))
        self.rate_limit_window = int(os.getenv("RATE_LIMIT_WINDOW", "600"))  # 10 minutes
        
        # Image generation configuration (switched to Seedream 3)
        self.seedream_model = os.getenv("SEEDREAM_MODEL", "bytedance/seedream-3")
        self.image_aspect_ratio = os.getenv("IMAGE_ASPECT_RATIO", "16:9")
        self.image_quality = os.getenv("IMAGE_QUALITY", "high")  # high, medium, low, auto
        self.image_output_format = os.getenv("IMAGE_OUTPUT_FORMAT", "png")  # png, jpeg, webp
        
        # Logging configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
    def validate(self):
        """Validate that all required configuration is present"""
        errors = []
        
        if not self.discord_bot_token:
            errors.append("DISCORD_BOT_TOKEN is required")
            
        if not self.replicate_api_token:
            errors.append("REPLICATE_API_TOKEN is required")
            
        # WooCommerce validation - only if enabled
        if self.woocommerce_enabled:
            if not self.woocommerce_store_url:
                errors.append("WOOCOMMERCE_STORE_URL is required when WooCommerce is enabled")
            if not self.woocommerce_consumer_key:
                errors.append("WOOCOMMERCE_CONSUMER_KEY is required when WooCommerce is enabled")
            if not self.woocommerce_consumer_secret:
                errors.append("WOOCOMMERCE_CONSUMER_SECRET is required when WooCommerce is enabled")
            
        if self.rate_limit_max_uses <= 0:
            errors.append("RATE_LIMIT_MAX_USES must be positive")
            
        if self.rate_limit_window <= 0:
            errors.append("RATE_LIMIT_WINDOW must be positive")
            
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True
