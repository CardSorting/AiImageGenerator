#!/usr/bin/env python3
"""
Production entry point for Discord AI Image Bot deployment
"""
import os
import sys
import logging

# Set up logging for production
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    """Main entry point for production deployment"""
    try:
        # Import and run the bot
        from bot import bot
        
        # Verify required environment variables for deployment
        required_vars = ["DISCORD_BOT_TOKEN", "OPENAI_API_KEY"]
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
            logger.error("Please configure these secrets in your deployment settings")
            sys.exit(1)
        
        logger.info("Starting Discord AI Image Bot for production deployment...")
        logger.info(f"Python version: {sys.version}")
        logger.info(f"Working directory: {os.getcwd()}")
        
        # Get Discord token - we already verified it exists above
        discord_token = os.getenv("DISCORD_BOT_TOKEN", "")
        
        # Run the bot (token validation already done above)
        bot.run(discord_token)
        
    except KeyboardInterrupt:
        logger.info("Bot shutdown requested")
    except Exception as e:
        logger.error(f"Critical error starting bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()