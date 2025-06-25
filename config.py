import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration class for the Discord bot"""
    
    def __init__(self):
        # Discord configuration
        self.discord_bot_token = os.getenv("DISCORD_BOT_TOKEN")
        
        # OpenAI configuration
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        
        # Rate limiting configuration
        self.rate_limit_max_uses = int(os.getenv("RATE_LIMIT_MAX_USES", "3"))
        self.rate_limit_window = int(os.getenv("RATE_LIMIT_WINDOW", "600"))  # 10 minutes
        
        # Image generation configuration
        self.dalle_model = os.getenv("DALLE_MODEL", "gpt-image-1")
        self.image_size = os.getenv("IMAGE_SIZE", "1024x1024")
        self.image_quality = os.getenv("IMAGE_QUALITY", "standard")  # standard, hd, or auto
        
        # Logging configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
    def validate(self):
        """Validate that all required configuration is present"""
        errors = []
        
        if not self.discord_bot_token:
            errors.append("DISCORD_BOT_TOKEN is required")
            
        if not self.openai_api_key:
            errors.append("OPENAI_API_KEY is required")
            
        if self.rate_limit_max_uses <= 0:
            errors.append("RATE_LIMIT_MAX_USES must be positive")
            
        if self.rate_limit_window <= 0:
            errors.append("RATE_LIMIT_WINDOW must be positive")
            
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True
