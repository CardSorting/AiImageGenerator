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
from services.woocommerce_service import WooCommerceService
from ui.button_views import StyleButtonView, ImageEditButtonView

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
        
        # Initialize WooCommerce service if enabled
        woocommerce_service = None
        if self.config.woocommerce_enabled:
            try:
                woocommerce_service = WooCommerceService(
                    self.config.woocommerce_store_url,
                    self.config.woocommerce_consumer_key,
                    self.config.woocommerce_consumer_secret,
                    self.config.wp_username,
                    self.config.wp_password
                )
                logger.info(f"WooCommerce integration enabled for {self.config.woocommerce_store_url}")
            except Exception as e:
                logger.error(f"Failed to initialize WooCommerce service: {e}")
        else:
            logger.info("WooCommerce integration disabled - missing credentials")
        
        self.image_service = ImageService(REDACTED_SECRET, woocommerce_service)
        self.discord_service = DiscordService()
        
    async def setup_hook(self):
        """Called when the bot is starting up"""
        logger.info("Bot is starting up...")
        
        # Start WooCommerce sync queue if available
        if self.image_service.sync_queue:
            await self.image_service.start_sync_queue()
            logger.info("WooCommerce sync queue started")
        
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
    
    async def close(self):
        """Called when bot is shutting down"""
        logger.info("Bot is shutting down...")
        
        # Stop WooCommerce sync queue
        if self.image_service.sync_queue:
            await self.image_service.stop_sync_queue()
            logger.info("WooCommerce sync queue stopped")
        
        await super().close()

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
        # Always create a fresh new image - no session continuation
        image_bytes, metadata, is_edit = await bot.image_service.create_new_image(
            user_id, channel_id, prompt, interaction.user.display_name
        )
        
        if not image_bytes:
            embed = bot.discord_service.create_error_embed(
                "Failed to process your image request. Please try again in a moment."
            )
            await interaction.followup.send(embed=embed)
            return
        
        # Create Discord file and embed with style buttons
        from io import BytesIO
        file = discord.File(fp=BytesIO(image_bytes), filename="generated_image.png")
        embed = bot.discord_service.create_new_image_embed(prompt, metadata, interaction.user)
        
        # Create style transformation buttons with remix capability
        view = StyleButtonView(prompt, interaction.user.id, bot.image_service, bot.discord_service, bot.rate_limiter)
        
        await interaction.followup.send(embed=embed, file=file, view=view)
        
        # Update rate limiter
        bot.rate_limiter.record_usage(user_id)
        
        logger.info(f"Successfully created image for user {interaction.user.name}")
        
    except Exception as e:
        logger.error(f"Error in image command: {e}")
        embed = bot.discord_service.create_error_embed(
            "An unexpected error occurred while processing your image."
        )
        await interaction.followup.send(embed=embed)

# UI components are now in ui/button_views.py for better separation of concerns

@bot.tree.command(name="edit", description="Edit an image using uploaded images as reference")
@app_commands.describe(
    prompt="Describe how you want to edit the image",
    image="Primary image to edit (required)",
    mask="Optional: Mask image for inpainting (white areas will be edited)"
)
async def edit_image_command(interaction: discord.Interaction, prompt: str, 
                           image: discord.Attachment, mask: discord.Attachment = None):
    """Edit an uploaded image using AI"""
    
    user_id = interaction.user.id
    
    # Check rate limiting
    if not bot.rate_limiter.check_rate_limit(user_id):
        cooldown_time = bot.rate_limiter.get_cooldown_time(user_id)
        embed = bot.discord_service.create_error_embed(
            f"Please wait {cooldown_time:.0f} seconds before editing another image.",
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
    
    # Defer response since image processing takes time
    await interaction.response.defer()
    
    try:
        # Process primary image
        attachments_to_process = [image]
        if mask:
            attachments_to_process.append(mask)
        
        processed_images, error = await bot.image_service.process_attachments(attachments_to_process)
        
        if error:
            embed = bot.discord_service.create_error_embed(error)
            await interaction.followup.send(embed=embed)
            return
        
        # Separate primary image and mask
        primary_image = processed_images[0]
        mask_file_id = processed_images[1]['file_id'] if len(processed_images) > 1 else None
        
        # Edit the image
        image_bytes, metadata, _ = await bot.image_service.edit_image_with_reference(
            user_id, interaction.channel_id, prompt, [primary_image], mask_file_id
        )
        
        if not image_bytes:
            embed = bot.discord_service.create_error_embed(
                "Failed to edit your image. Please try again in a moment."
            )
            await interaction.followup.send(embed=embed)
            return
        
        # Create Discord file and embed with remix button
        from io import BytesIO
        file = discord.File(fp=BytesIO(image_bytes), filename="edited_image.png")
        embed = bot.discord_service.create_edited_image_embed(prompt, metadata, interaction.user)
        
        # Add remix button for community interaction
        view = ImageEditButtonView(prompt, interaction.user.id, bot.image_service, bot.discord_service, bot.rate_limiter)
        
        await interaction.followup.send(embed=embed, file=file, view=view)
        
        # Update rate limiter
        bot.rate_limiter.record_usage(user_id)
        
        logger.info(f"Successfully edited reference image for user {interaction.user.name}")
        
    except Exception as e:
        logger.error(f"Error in edit image command: {e}")
        embed = bot.discord_service.create_error_embed(
            "An unexpected error occurred while editing your image."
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
