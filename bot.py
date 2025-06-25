import os
import logging
import asyncio
import aiohttp
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

from config import Config
from utils.rate_limiter import RateLimiter
from services.image_service import ImageService
from services.discord_service import DiscordService

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('discord_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AIImageBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
        
        self.config = Config()
        self.rate_limiter = RateLimiter()
        self.image_service = ImageService(REDACTED_SECRET)
        self.discord_service = DiscordService()
        
    async def setup_hook(self):
        """Called when the bot is starting up"""
        logger.info("Bot is starting up...")
        
    async def on_ready(self):
        """Called when the bot is ready"""
        logger.info(f'{self.user} has connected to Discord!')
        logger.info(f'Bot is in {len(self.guilds)} guilds')
        
        # Sync slash commands
        try:
            synced = await self.tree.sync()
            logger.info(f'Synced {len(synced)} command(s)')
        except Exception as e:
            logger.error(f'Failed to sync commands: {e}')

# Create bot instance
bot = AIImageBot()

@bot.tree.command(name="image", description="Create a new image or edit your current one")
@app_commands.describe(prompt="Describe the image you want or how to edit your current image")
async def image_command(interaction: discord.Interaction, prompt: str):
    """Create a new image or edit your current one"""
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    
    # Check rate limiting
    if not bot.rate_limiter.check_rate_limit(user_id):
        cooldown_time = bot.rate_limiter.get_cooldown_time(user_id)
        embed = bot.discord_service.create_error_embed(
            f"Please wait {cooldown_time:.0f} seconds before creating another image.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Validate prompt
    if len(prompt) > 1000:
        embed = bot.discord_service.create_error_embed(
            "Your description is too long! Please keep it under 1000 characters.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    if len(prompt.strip()) < 3:
        embed = bot.discord_service.create_error_embed(
            "Please provide a more detailed description (at least 3 characters).",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Defer response since image generation takes time
    await interaction.response.defer()
    
    try:
        # Use image service to handle creation/editing logic
        image_bytes, metadata, is_edit = await bot.image_service.create_or_edit_image(
            user_id, channel_id, prompt
        )
        
        if existing_session:
            # This is an edit request - use Responses API
            image_data = await bot.responses_generator.edit_image(
                existing_session.response_id, 
                prompt
            )
            
            if not image_data:
                await interaction.followup.send("❌ Failed to edit image. Please try again later.")
                return
            
            # Update the session
            bot.conversation_manager.update_session(
                user_id, 
                channel_id, 
                image_data['response_id'], 
                image_data['b64_json']
            )
            
            # Convert base64 to bytes
            import base64
            image_bytes = base64.b64decode(image_data['b64_json'])
            
            # Create Discord file
            file = discord.File(
                fp=image_bytes,
                filename="edited_image.png"
            )
            
            # Create embed for edited image
            embed = discord.Embed(
                title="✏️ Image Edited",
                description=f"**Edit:** {prompt}\n**Generation #{existing_session.generation_count + 1}**",
                color=0x00aaff
            )
            embed.set_image(url="attachment://edited_image.png")
            embed.set_footer(text=f"Edited by {interaction.user.display_name} • Multi-turn editing active")
            
            await interaction.followup.send(embed=embed, file=file)
            
        else:
            # This is a new image - use Responses API for multi-turn capability
            image_data = await bot.responses_generator.generate_initial_image(prompt)
            
            if not image_data:
                await interaction.followup.send("❌ Failed to generate image. Please try again later.")
                return
            
            # Create new session
            bot.conversation_manager.create_session(
                user_id, 
                channel_id, 
                image_data['response_id'], 
                image_data['b64_json']
            )
            
            # Convert base64 to bytes
            import base64
            image_bytes = base64.b64decode(image_data['b64_json'])
            
            # Create Discord file
            file = discord.File(
                fp=image_bytes,
                filename="generated_image.png"
            )
            
            # Create embed for new image
            embed = discord.Embed(
                title="🎨 AI Generated Image",
                description=f"**Prompt:** {prompt}",
                color=0x00ff00
            )
            embed.set_image(url="attachment://generated_image.png")
            embed.set_footer(text=f"Generated by {interaction.user.display_name} • Send another /generate to edit this image")
            
            await interaction.followup.send(embed=embed, file=file)
        
        # Update rate limiter
        bot.rate_limiter.record_usage(user_id)
        
        logger.info(f"Successfully {'edited' if existing_session else 'generated'} image for user {interaction.user.name}")
    
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        await interaction.followup.send(
            "❌ An error occurred while generating the image. Please try again later."
        )

@bot.tree.command(name="new", description="Start fresh with a new image (ends current editing session)")
@app_commands.describe(prompt="Describe the new image you want to create")
async def new_image_command(interaction: discord.Interaction, prompt: str):
    """Start a completely new image, ending any current editing session"""
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    
    # End existing session first
    bot.image_service.end_session(user_id, channel_id)
    
    # Check rate limiting
    if not bot.rate_limiter.check_rate_limit(user_id):
        cooldown_time = bot.rate_limiter.get_cooldown_time(user_id)
        embed = bot.discord_service.create_error_embed(
            f"Please wait {cooldown_time:.0f} seconds before creating another image.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Validate prompt
    if len(prompt) > 1000:
        embed = bot.discord_service.create_error_embed(
            "Your description is too long! Please keep it under 1000 characters.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    if len(prompt.strip()) < 3:
        embed = bot.discord_service.create_error_embed(
            "Please provide a more detailed description (at least 3 characters).",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Defer response since image generation takes time
    await interaction.response.defer()
    
    try:
        # Create new image (will always be new since we ended the session)
        image_bytes, metadata, _ = await bot.image_service.create_or_edit_image(
            user_id, channel_id, prompt
        )
        
        if not image_bytes:
            embed = bot.discord_service.create_error_embed(
                "Failed to create your new image. Please try again in a moment."
            )
            await interaction.followup.send(embed=embed)
            return
        
        # Create Discord file and embed
        file = discord.File(fp=image_bytes, filename="new_image.png")
        embed = bot.discord_service.create_new_image_embed(prompt, metadata, interaction.user)
        
        await interaction.followup.send(embed=embed, file=file)
        
        # Update rate limiter
        bot.rate_limiter.record_usage(user_id)
        
        logger.info(f"Successfully created new image for user {interaction.user.name}")
        
    except Exception as e:
        logger.error(f"Error in new image command: {e}")
        embed = bot.discord_service.create_error_embed(
            "An unexpected error occurred while creating your new image."
        )
        await interaction.followup.send(embed=embed)

@bot.tree.command(name="help", description="Learn how to use the AI Image Studio")
async def help_command(interaction: discord.Interaction):
    """Display comprehensive help information"""
    embed = bot.discord_service.create_help_embed()
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="finish", description="Complete your current image project")
async def finish_session_command(interaction: discord.Interaction):
    """Complete the current image editing project"""
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    
    success, session_info = bot.image_service.end_session(user_id, channel_id)
    
    if not success:
        embed = bot.discord_service.create_error_embed(
            "You don't have an active image project in this channel.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    embed = bot.discord_service.create_session_ended_embed(session_info)
    await interaction.response.send_message(embed=embed, ephemeral=True)
    
    logger.info(f"User {interaction.user.name} completed their editing session with {session_info['generation_count']} generations")

@bot.tree.command(name="status", description="Check your usage and active image projects")
async def status_command(interaction: discord.Interaction):
    """Check user's current status and active projects"""
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    
    # Get rate limiting info
    remaining_uses = bot.rate_limiter.get_remaining_uses(user_id)
    cooldown_time = bot.rate_limiter.get_cooldown_time(user_id)
    
    # Get session info
    session_info = bot.image_service.get_session_info(user_id, channel_id)
    
    embed = bot.discord_service.create_session_status_embed(session_info, remaining_uses, cooldown_time)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.event
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    """Handle application command errors"""
    
    logger.error(f"Command error: {error}")
    
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"⏰ Command is on cooldown. Try again in {error.retry_after:.0f} seconds.",
            ephemeral=True
        )
    else:
        await interaction.response.send_message(
            "❌ An unexpected error occurred. Please try again later.",
            ephemeral=True
        )

if __name__ == "__main__":
    # Verify required environment variables
    if not os.getenv("DISCORD_BOT_TOKEN"):
        logger.error("DISCORD_BOT_TOKEN environment variable is required!")
        exit(1)
    
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY environment variable is required!")
        exit(1)
    
    # Run the bot
    try:
        bot.run(os.getenv("DISCORD_BOT_TOKEN"))
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
