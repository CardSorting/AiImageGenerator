import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration class for the Discord bot"""
    
    def __init__(self):
        # Discord configuration
        self.discord_bot_token = os.getenv("DISCORD_BOT_TOKEN")
        
        # Gemini configuration
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        
        # Rate limiting configuration
        self.rate_limit_max_uses = int(os.getenv("RATE_LIMIT_MAX_USES", "3"))
        self.rate_limit_window = int(os.getenv("RATE_LIMIT_WINDOW", "600"))  # 10 minutes
        
        # Image generation configuration
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-preview-image-generation")
        self.image_aspect_ratio = os.getenv("IMAGE_ASPECT_RATIO", "1:1")
        self.person_generation = os.getenv("PERSON_GENERATION", "allow_adult")  # dont_allow, allow_adult, allow_all
        
        # Logging configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
    def validate(self):
        """Validate that all required configuration is present"""
        errors = []
        
        if not self.discord_bot_token:
            errors.append("DISCORD_BOT_TOKEN is required")
            
        if not self.gemini_api_key:
            errors.append("GEMINI_API_KEY is required")
            
        if self.rate_limit_max_uses <= 0:
            errors.append("RATE_LIMIT_MAX_USES must be positive")
            
        if self.rate_limit_window <= 0:
            errors.append("RATE_LIMIT_WINDOW must be positive")
            
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True
