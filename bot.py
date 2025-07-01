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
from services.image_orchestration_service import ImageOrchestrationService
from services.discord_service import DiscordService
from services.woocommerce_service_v2 import WooCommerceService
from button_system import StreamlinedProductMockupButtonView
from ui.enhanced_button_views import get_enhanced_button_view_for_aspect_ratio
from ui.aspect_ratio_button_views import get_button_view_for_aspect_ratio
from services.persistent_session_service import PersistentSessionService
from main import app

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
        
        # Initialize persistent session service
        self.persistent_session = PersistentSessionService()
        
        # Initialize WooCommerce service if enabled
        woocommerce_service = None
        logger.info(f"WooCommerce enabled check: {self.config.woocommerce_enabled}")
        logger.info(f"Store URL: {'Set' if self.config.woocommerce_store_url else 'Missing'}")
        logger.info(f"Consumer Key: {'Set' if self.config.woocommerce_consumer_key else 'Missing'}")
        logger.info(f"Consumer Secret: {'Set' if self.config.woocommerce_consumer_secret else 'Missing'}")
        logger.info(f"WP Username: {'Set' if self.config.wp_username else 'Missing'}")
        logger.info(f"WP Password: {'Set' if self.config.wp_password else 'Missing'}")
        
        if self.config.woocommerce_enabled:
            try:
                logger.info("Initializing WooCommerce service with WordPress credentials...")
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
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
        else:
            logger.info("WooCommerce integration disabled - missing credentials")
        
        self.image_service = ImageOrchestrationService(
            gemini_api_key=REDACTED_SECRET,
            fal_api_key=self.config.fal_api_key,
            woocommerce_service=woocommerce_service
        )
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
        
        # Use Flask app context for database operations
        with app.app_context():
            # Create persistent session for this user
            session_key = await bot.persistent_session.create_session(
                user_id, 
                interaction.user.display_name, 
                channel_id, 
                prompt
            )
            
            # Store the generated image in the database
            if session_key:
                image_id = await bot.persistent_session.store_generated_image(
                    user_id,
                    interaction.user.display_name,
                    session_key,
                    prompt,
                    image_bytes,
                    "16:9",  # Default aspect ratio
                    metadata
                )
                logger.info(f"Stored image {image_id} in session {session_key}")
        
        # Create Discord file and embed with style buttons
        from io import BytesIO
        file = discord.File(fp=BytesIO(image_bytes), filename="generated_image.png")
        embed = bot.discord_service.create_new_image_embed(prompt, metadata, interaction.user)
        
        # Create streamlined product mockup buttons with collision prevention
        view = StreamlinedProductMockupButtonView(
            original_prompt=prompt,
            original_user_id=interaction.user.id,
            image_service=bot.image_service,
            image_bytes=image_bytes
        )
        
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

@bot.tree.command(name="edit", description="Edit an image using FLUX.1 Kontext AI - understands natural language instructions")
@app_commands.describe(
    prompt="Describe what you want to change (e.g., 'add a sunset background', 'change outfit to medieval armor')",
    image="Image to edit (required)",
    mask="Optional: Not used with FLUX.1 Kontext (context-aware editing)"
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


@bot.tree.command(name="image-wide", description="Create a widescreen (16:9) image optimized for playmats, business cards, and banners")
@app_commands.describe(prompt="Describe the widescreen image you want to create")
async def image_wide_command(interaction: discord.Interaction, prompt: str):
    """Create a new widescreen image optimized for specific products"""
    await _create_aspect_ratio_image(interaction, prompt, "16:9", "widescreen")


@bot.tree.command(name="image-square", description="Create a square (1:1) image optimized for shirts, mugs, and social media")
@app_commands.describe(prompt="Describe the square image you want to create")
async def image_square_command(interaction: discord.Interaction, prompt: str):
    """Create a new square image optimized for specific products"""
    await _create_aspect_ratio_image(interaction, prompt, "1:1", "square")


@bot.tree.command(name="image-tall", description="Create a portrait (9:16) image optimized for phone cases, trading cards, and posters")
@app_commands.describe(prompt="Describe the portrait image you want to create")
async def image_tall_command(interaction: discord.Interaction, prompt: str):
    """Create a new portrait image optimized for specific products"""
    await _create_aspect_ratio_image(interaction, prompt, "9:16", "portrait")


async def _create_aspect_ratio_image(interaction: discord.Interaction, prompt: str, aspect_ratio: str, format_name: str):
    """Helper function to create aspect ratio-specific images"""
    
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
        # Create image with specific aspect ratio
        image_bytes, metadata, is_edit = await bot.image_service.create_new_image(
            user_id, channel_id, prompt, interaction.user.display_name, aspect_ratio
        )
        
        if not image_bytes:
            embed = bot.discord_service.create_error_embed(
                f"Failed to create your {format_name} image. Please try again in a moment."
            )
            await interaction.followup.send(embed=embed)
            return
        
        # Use Flask app context for database operations
        with app.app_context():
            # Create persistent session for this user
            session_key = await bot.persistent_session.create_session(
                user_id, 
                interaction.user.display_name, 
                channel_id, 
                prompt
            )
            
            # Store the generated image in the database
            if session_key:
                image_id = await bot.persistent_session.store_generated_image(
                    user_id,
                    interaction.user.display_name,
                    session_key,
                    prompt,
                    image_bytes,
                    aspect_ratio,
                    metadata
                )
                logger.info(f"Stored {format_name} image {image_id} in session {session_key}")
        
        # Create Discord file and embed
        from io import BytesIO
        file = discord.File(fp=BytesIO(image_bytes), filename=f"{format_name}_image.png")
        
        # Create aspect ratio-specific embed
        embed = discord.Embed(
            title=f"🎨 {format_name.title()} Image Created!",
            description=f"**{prompt}**",
            color=0x00ff00
        )
        embed.add_field(
            name="Format",
            value=f"{aspect_ratio} ({format_name})",
            inline=True
        )
        embed.add_field(
            name="Optimized For",
            value=_get_optimal_products_description(aspect_ratio),
            inline=True
        )
        embed.set_footer(text="Click buttons below to create products optimized for this format")
        
        # Create enhanced aspect ratio-specific button view
        view = get_enhanced_button_view_for_aspect_ratio(
            aspect_ratio, prompt, user_id, bot.image_service, image_bytes
        )
        
        await interaction.followup.send(embed=embed, file=file, view=view)
        
        # Update rate limiter
        bot.rate_limiter.record_usage(user_id)
        
        logger.info(f"Successfully created {format_name} image for user {interaction.user.name}")
        
    except Exception as e:
        logger.error(f"Error in {format_name} image command: {e}")
        embed = bot.discord_service.create_error_embed(
            f"An unexpected error occurred while creating your {format_name} image."
        )
        await interaction.followup.send(embed=embed)


def _get_optimal_products_description(aspect_ratio: str) -> str:
    """Get description of optimal products for aspect ratio"""
    descriptions = {
        "16:9": "Gaming Playmats, Business Cards, Stickers",
        "1:1": "T-Shirts, Hoodies, Coffee Mugs, Button Pins",  
        "9:16": "Trading Cards, Phone Cases, Instant Film",
        "4:3": "Notebooks, Posters, Canvas Prints"
    }
    return descriptions.get(aspect_ratio, "Various Products")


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
