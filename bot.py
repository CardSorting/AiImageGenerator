import os
import sys
import logging
import asyncio
import aiohttp
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

from config import Config
from utils.rate_limiter import CollisionPrevention
from services.image_orchestration_service import ImageOrchestrationService
from services.discord_service import DiscordService
from services.woocommerce_service_v2 import WooCommerceService
from button_system import StreamlinedProductMockupButtonView
from ui.enhanced_button_views import get_enhanced_button_view_for_aspect_ratio
from ui.aspect_ratio_button_views import get_button_view_for_aspect_ratio
from services.persistent_session_service import PersistentSessionService
from main import app
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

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

# Health check handler for deployment
class HealthHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress request logging to avoid clutter
        pass
        
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            health_data = {
                'status': 'healthy',
                'service': 'Discord AI Image Bot',
                'timestamp': 'healthy',
                'bot_connected': hasattr(bot, 'is_ready') and bot.is_ready()
            }
            self.wfile.write(json.dumps(health_data).encode())
        else:
            self.send_response(404)
            self.end_headers()

def start_health_server():
    """Start health check server for deployment monitoring"""
    retries = 5
    for attempt in range(retries):
        try:
            server = HTTPServer(('0.0.0.0', 8080), HealthHandler)
            logger.info("Health check server successfully bound to port 8080")
            server.serve_forever()
            break
        except OSError as e:
            if attempt < retries - 1:
                REDACTED_SECRETf"Health server bind attempt {attempt + 1} failed: {e}, retrying...")
                import time
                time.sleep(2)
            else:
                logger.error(f"Health server failed to start after {retries} attempts: {e}")
                raise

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
        self.collision_prevention = CollisionPrevention()
        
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
            openai_api_key=REDACTED_SECRET,
            fal_api_key=self.config.fal_api_key,
            woocommerce_service=woocommerce_service
        )
        self.discord_service = DiscordService()
        
        # Initialize database context manager
        from services.database_context_manager import init_context_manager
        init_context_manager(app)
        
        # Initialize subscription credit service
        from services.database_service import DatabaseService
        from services.subscription_credit_service import SubscriptionCreditService
        self.database_service = DatabaseService()
        
        # Configure your Discord server invite URL here
        server_invite_url = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
        self.credit_service = SubscriptionCreditService(self.database_service, server_invite_url)
        
    async def setup_hook(self):
        """Called when the bot is starting up"""
        logger.info("Bot is starting up...")
        
        # Start WooCommerce sync queue if available
        if self.image_service.sync_queue:
            await self.image_service.start_sync_queue()
            logger.info("WooCommerce sync queue started")
        
        # Initialize enhanced mockup queue to ensure background workers are running
        try:
            from services.enhanced_mockup_queue import get_enhanced_queue
            from services.image_editing_service import ImageEditingService
            from services.image_editing_adapter import ImageEditingAdapter
            from services.simple_mockup_service import SimpleMockupService
            
            # Create editing service for the queue using FAL AI
            editing_service = ImageEditingService(self.config.fal_api_key)
            editing_adapter = ImageEditingAdapter(editing_service)
            mockup_service = SimpleMockupService(editing_adapter)
            
            # Initialize and start the enhanced mockup queue with the mockup service
            enhanced_queue = await get_enhanced_queue(mockup_service)
            logger.info("Enhanced mockup queue initialized and started")
            
        except Exception as e:
            logger.error(f"Failed to initialize enhanced mockup queue: {e}")
            # Don't crash the bot if mockup queue fails to start
        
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
    
    # Check subscription credits first
    can_afford, credit_message, cost = bot.credit_service.can_afford_generation(str(user_id), interaction.user)
    if not can_afford:
        embed = bot.discord_service.create_error_embed(credit_message, is_user_error=True)
        
        # Add subscription button for free users
        view = None
        if "Subscription Required" in credit_message:
            from ui.subscription_views import SubscriptionButtonView
            server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
            view = SubscriptionButtonView(server_invite)
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        return
    
    # Check for concurrent requests
    if not bot.collision_prevention.can_make_request(user_id):
        embed = bot.discord_service.create_error_embed(
            "You already have an image request in progress. Please wait for it to complete.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Start request tracking
    bot.collision_prevention.start_request(user_id)
    
    # Validate prompt
    if len(prompt) > 1000:
        embed = bot.discord_service.create_error_embed(
            "Your description is too long! Please keep it under 1000 characters.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    if len(prompt.strip()) < 3:
        embed = bot.discord_service.create_error_embed(
            "Please provide a more detailed description (at least 3 characters).",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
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
            bot.collision_prevention.complete_request(user_id)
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
            bot.collision_prevention.complete_request(user_id)
            return
        
        # Create Discord file and embed with remix button
        from io import BytesIO
        file = discord.File(fp=BytesIO(image_bytes), filename="edited_image.png")
        embed = bot.discord_service.create_edited_image_embed(prompt, metadata, interaction.user)
        
        # Add remix button for community interaction (if available)
        # view = ImageEditButtonView(prompt, interaction.user.id, bot.image_service, bot.discord_service, bot.collision_prevention)
        
        await interaction.followup.send(embed=embed, file=file)
        
        # Deduct credits for successful edit
        bot.credit_service.deduct_credits(str(user_id), interaction.user)
        
        # Complete request tracking
        bot.collision_prevention.complete_request(user_id)
        
        logger.info(f"Successfully edited reference image for user {interaction.user.name}")
        
    except Exception as e:
        # Complete request tracking even on error
        bot.collision_prevention.complete_request(user_id)
        
        logger.error(f"Error in edit image command: {e}")
        embed = bot.discord_service.create_error_embed(
            "An unexpected error occurred while editing your image."
        )
        await interaction.followup.send(embed=embed)



@bot.tree.command(name="credits", description="Check your subscription and credit status")
async def credits_command(interaction: discord.Interaction):
    """Display subscription and credit information"""
    embed = bot.credit_service.create_subscription_embed(interaction.user)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="subscribe", description="Get information about subscribing for monthly credits")
async def subscribe_command(interaction: discord.Interaction):
    """Display subscription information and server invite"""
    server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
    
    embed = discord.Embed(
        title="🚀 Subscribe for Monthly Credits!",
        description="Join our Discord server to access subscription tiers and get monthly image generation credits!",
        color=0x00ff00
    )
    
    embed.add_field(
        name="💎 Subscription Tiers",
        value=(
            "**Supporter** - $4/month\n"
            "• 40 monthly credits\n"
            "• Access to all image generation features\n\n"
            "**Supporter+** - $5/month\n"
            "• 50 monthly credits\n"
            "• All Supporter benefits\n\n"
            "**Super Supporter** - $10/month\n"
            "• 100 monthly credits\n"
            "• Premium support access"
        ),
        inline=False
    )
    
    embed.add_field(
        name="🔗 How to Subscribe",
        value=(
            f"1. **[Join Our Discord Server]({server_invite})**\n"
            "2. Look for the **Server Shop** or subscription options\n"
            "3. Choose your subscription tier\n"
            "4. Start creating with your monthly credits!"
        ),
        inline=False
    )
    
    embed.add_field(
        name="ℹ️ About Credits",
        value=(
            "• Each image generation costs **1 credit**\n"
            "• Credits reset on the **1st of each month**\n"
            "• Based on $0.10 per generation cost\n"
            "• No rollover - use them or lose them!"
        ),
        inline=False
    )
    
    embed.set_footer(text="🐝 Join the hive and start creating amazing art!")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="add-credits", description="[ADMIN] Add credits to a user")
@app_commands.describe(
    user="The user to add credits to",
    amount="Number of credits to add"
)
async def add_credits_command(interaction: discord.Interaction, user: discord.User, amount: int):
    """Add credits to a user (admin only)"""
    success, message = bot.credit_service.add_credits(str(user.id), amount, interaction.user)
    
    if success:
        embed = discord.Embed(
            title="✅ Credits Added",
            description=message,
            color=0x00ff00
        )
    else:
        embed = discord.Embed(
            title="❌ Error",
            description=message,
            color=0xff0000
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="set-credits", description="[ADMIN] Set a user's available credits")
@app_commands.describe(
    user="The user to set credits for",
    amount="Number of credits to set"
)
async def set_credits_command(interaction: discord.Interaction, user: discord.User, amount: int):
    """Set a user's available credits (admin only)"""
    success, message = bot.credit_service.set_credits(str(user.id), amount, interaction.user)
    
    if success:
        embed = discord.Embed(
            title="✅ Credits Set",
            description=message,
            color=0x00ff00
        )
    else:
        embed = discord.Embed(
            title="❌ Error",
            description=message,
            color=0xff0000
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="check-user", description="[ADMIN] Check a user's detailed credit information")
@app_commands.describe(user="The user to check")
async def check_user_command(interaction: discord.Interaction, user: discord.User):
    """Check detailed user credit information (admin only)"""
    success, info = bot.credit_service.get_user_admin_info(str(user.id), interaction.user)
    
    if success:
        embed = discord.Embed(
            title="👤 User Credit Information",
            description=info,
            color=0x0099ff
        )
        embed.set_thumbnail(url=user.avatar.url if user.avatar else user.default_avatar.url)
    else:
        embed = discord.Embed(
            title="❌ Error",
            description=info,
            color=0xff0000
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="admin-help", description="[ADMIN] Show admin commands")
async def admin_help_command(interaction: discord.Interaction):
    """Display admin help information"""
    if not bot.credit_service.is_admin(interaction.user):
        embed = discord.Embed(
            title="❌ Access Denied",
            description="Only admins can view admin commands.",
            color=0xff0000
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    embed = discord.Embed(
        title="🔧 Admin Commands",
        description="Credit management commands for administrators",
        color=0xff6600
    )
    
    embed.add_field(
        name="💳 Credit Management",
        value=(
            "**`/add-credits @user amount`** - Add credits to a user\n"
            "**`/set-credits @user amount`** - Set user's available credits\n"
            "**`/check-user @user`** - View detailed user credit info"
        ),
        inline=False
    )
    
    embed.add_field(
        name="ℹ️ Usage Examples",
        value=(
            "`/add-credits @john 25` - Add 25 credits to john\n"
            "`/set-credits @jane 100` - Set jane's credits to 100\n"
            "`/check-user @mike` - View mike's credit details"
        ),
        inline=False
    )
    
    embed.add_field(
        name="🔐 Security",
        value="These commands are restricted to admin user: **oleegg**",
        inline=False
    )
    
    embed.set_footer(text="🐝 Admin access - use responsibly!")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="help", description="Learn how to use the AI Image Studio")
async def help_command(interaction: discord.Interaction):
    """Display comprehensive help information"""
    embed = bot.discord_service.create_help_embed()
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="image-wide", description="Create a widescreen (16:9) image optimized for playmats, business cards, coffee mugs, and banners")
@app_commands.describe(prompt="Describe the widescreen image you want to create")
async def image_wide_command(interaction: discord.Interaction, prompt: str):
    """Create a new widescreen image optimized for specific products"""
    await _create_aspect_ratio_image(interaction, prompt, "16:9", "widescreen")


@bot.tree.command(name="image-square", description="Create a square (1:1) image optimized for shirts, hoodies, and social media")
@app_commands.describe(prompt="Describe the square image you want to create")
async def image_square_command(interaction: discord.Interaction, prompt: str):
    """Create a new square image optimized for specific products"""
    await _create_aspect_ratio_image(interaction, prompt, "1:1", "square")


@bot.tree.command(name="image-tall", description="Create a portrait (9:16) image optimized for phone cases, trading cards, and posters")
@app_commands.describe(prompt="Describe the portrait image you want to create")
async def image_tall_command(interaction: discord.Interaction, prompt: str):
    """Create a new portrait image optimized for specific products"""
    await _create_aspect_ratio_image(interaction, prompt, "9:16", "portrait")


@bot.tree.command(name="sticker", description="Convert an uploaded image into a sticker with transparent background")
@app_commands.describe(image="Image to convert into a sticker")
async def sticker_command(interaction: discord.Interaction, image: discord.Attachment):
    """Convert an uploaded image into a sticker using Replicate's sticker-maker model"""
    
    user_id = interaction.user.id
    
    # Check subscription credits first (using sticker-specific pricing)
    can_afford, credit_message, cost = bot.credit_service.can_afford_generation(str(user_id), interaction.user, "sticker")
    if not can_afford:
        embed = bot.discord_service.create_error_embed(credit_message, is_user_error=True)
        
        # Add subscription button for free users
        view = None
        if "Subscription Required" in credit_message:
            from ui.subscription_views import SubscriptionButtonView
            server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
            view = SubscriptionButtonView(server_invite)
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        return
    
    # Check for concurrent requests
    if not bot.collision_prevention.can_make_request(user_id):
        embed = bot.discord_service.create_error_embed(
            "You already have an image request in progress. Please wait for it to complete.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Start request tracking
    bot.collision_prevention.start_request(user_id)
    
    # Validate image attachment
    if not image.content_type or not image.content_type.startswith('image/'):
        embed = bot.discord_service.create_error_embed(
            "Please upload a valid image file (JPEG, PNG, etc.).",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    # Check file size (Discord limit is 8MB, but let's be conservative)
    if image.size > 8 * 1024 * 1024:  # 8MB
        embed = bot.discord_service.create_error_embed(
            "Image file is too large. Please upload an image smaller than 8MB.",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    # Defer response since sticker processing takes time
    await interaction.response.defer()
    
    try:
        import replicate
        import aiohttp
        from io import BytesIO
        
        # Download the uploaded image
        async with aiohttp.ClientSession() as session:
            async with session.get(image.url) as response:
                if response.status != 200:
                    embed = bot.discord_service.create_error_embed(
                        "Failed to download the uploaded image. Please try again."
                    )
                    await interaction.followup.send(embed=embed)
                    bot.collision_prevention.complete_request(user_id)
                    return
                
                image_data = await response.read()
        
        # Convert image to file-like object for Replicate
        image_file = BytesIO(image_data)
        
        # Run the sticker maker model
        logger.info(f"Creating sticker for user {interaction.user.name} with image size {len(image_data)} bytes")
        
        output = replicate.run(
            "fofr/sticker-maker:4acb778eb059772225ec213948f0660867b2e03f277448f18cf1800b96a65a1a",
            input={
                "image": image_file,
                "output_quality": 100
            }
        )
        
        if not output or len(output) == 0:
            embed = bot.discord_service.create_error_embed(
                "Failed to generate sticker. Please try again with a different image."
            )
            await interaction.followup.send(embed=embed)
            bot.collision_prevention.complete_request(user_id)
            return
        
        # Download the generated sticker
        sticker_url = output[0].url()
        async with aiohttp.ClientSession() as session:
            async with session.get(sticker_url) as response:
                if response.status != 200:
                    embed = bot.discord_service.create_error_embed(
                        "Failed to download the generated sticker. Please try again."
                    )
                    await interaction.followup.send(embed=embed)
                    bot.collision_prevention.complete_request(user_id)
                    return
                
                sticker_data = await response.read()
        
        # Create Discord file
        sticker_file = discord.File(fp=BytesIO(sticker_data), filename="sticker.webp")
        
        # Create embed with pricing info
        tier = bot.credit_service.get_user_subscription_tier(interaction.user)
        embed = discord.Embed(
            title="🏷️ Sticker Created!",
            description="Your image has been converted into a sticker with transparent background",
            color=0x00ff00
        )
        embed.add_field(
            name="Original Image",
            value=f"**{image.filename}**",
            inline=True
        )
        embed.add_field(
            name="Output Format",
            value="WebP with transparency",
            inline=True
        )
        embed.add_field(
            name="Quality",
            value="100% (Maximum)",
            inline=True
        )
        
        # Add pricing information
        if tier["tier_name"] == "Free User":
            # Show remaining free stickers
            try:
                db_user = bot.credit_service.db.get_or_create_user(str(user_id), interaction.user.display_name)
                used_free = getattr(db_user, 'free_stickers_used_this_month', 0) or 0
                remaining_free = max(0, 3 - used_free)
                embed.add_field(
                    name="💡 Free Tier",
                    value=f"**{remaining_free}** free stickers remaining this month",
                    inline=False
                )
            except:
                pass
        else:
            embed.add_field(
                name="💎 Subscriber Benefit",
                value="**Reduced cost:** 1¢ instead of 7¢ for stickers!",
                inline=False
            )
        
        embed.set_footer(text=f"Created by {interaction.user.display_name}")
        
        await interaction.followup.send(embed=embed, file=sticker_file)
        
        # Queue WooCommerce sync for sticker product if WooCommerce is enabled
        if bot.image_service.sync_queue:
            try:
                # Use intelligent title service to generate sophisticated product description
                from services.woocommerce.intelligent_title_service import IntelligentTitleService
                title_service = IntelligentTitleService()
                
                # Create a descriptive prompt based on the original image filename
                base_prompt = f"Vinyl sticker design based on {image.filename.split('.')[0]}"
                
                # Generate sophisticated title for the sticker product
                sophisticated_prompt = title_service.generate_sophisticated_title(
                    product_type="sticker",
                    base_name="Premium Custom Vinyl Sticker",
                    enhanced_metadata=None,  # We don't have enhanced metadata for uploaded images
                    user_context={"user_name": interaction.user.display_name},
                    original_prompt=base_prompt
                )
                
                await bot.image_service.queue_category_product_sync(
                    image_bytes=sticker_data,
                    prompt=sophisticated_prompt,
                    user_name=interaction.user.display_name,
                    user_id=user_id,
                    product_category="sticker"
                )
                logger.info(f"Queued WooCommerce sync for sticker from user {interaction.user.name} with title: {sophisticated_prompt}")
            except Exception as sync_error:
                REDACTED_SECRETf"Failed to queue WooCommerce sync for sticker: {sync_error}")
                # Don't fail the whole command if sync fails
        
        # Deduct credits for successful sticker creation (using sticker-specific pricing)
        bot.credit_service.deduct_credits(str(user_id), interaction.user, "sticker")
        
        # Complete request tracking
        bot.collision_prevention.complete_request(user_id)
        
        logger.info(f"Successfully created sticker for user {interaction.user.name}")
        
    except Exception as e:
        # Complete request tracking even on error
        bot.collision_prevention.complete_request(user_id)
        
        logger.error(f"Error in sticker command: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        embed = bot.discord_service.create_error_embed(
            "An unexpected error occurred while creating your sticker. Please try again."
        )
        await interaction.followup.send(embed=embed)


async def _create_aspect_ratio_image(interaction: discord.Interaction, prompt: str, aspect_ratio: str, format_name: str):
    """Helper function to create aspect ratio-specific images"""
    
    # Defer response immediately to prevent Discord timeout
    try:
        await interaction.response.defer()
    except discord.errors.NotFound:
        # Interaction already acknowledged or expired
        return
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    
    # Check subscription credits first
    can_afford, credit_message, cost = bot.credit_service.can_afford_generation(str(user_id), interaction.user)
    if not can_afford:
        embed = bot.discord_service.create_error_embed(credit_message, is_user_error=True)
        
        # Add subscription button for free users
        view = None
        if "Subscription Required" in credit_message:
            from ui.subscription_views import SubscriptionButtonView
            server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
            view = SubscriptionButtonView(server_invite)
        
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
        return
    
    # Check for concurrent requests
    if not bot.collision_prevention.can_make_request(user_id):
        embed = bot.discord_service.create_error_embed(
            "You already have an image request in progress. Please wait for it to complete.",
            is_user_error=True
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        return
    
    # Start request tracking
    bot.collision_prevention.start_request(user_id)
    
    # Validate prompt
    if len(prompt) > 1000:
        embed = bot.discord_service.create_error_embed(
            "Your description is too long! Please keep it under 1000 characters.",
            is_user_error=True
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    if len(prompt.strip()) < 3:
        embed = bot.discord_service.create_error_embed(
            "Please provide a more detailed description (at least 3 characters).",
            is_user_error=True
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    try:
        # Create image with specific aspect ratio
        image_bytes, metadata, is_edit = await bot.image_service.create_new_image(
            user_id, channel_id, prompt, interaction.user.display_name, aspect_ratio
        )
        
        if not image_bytes:
            # Check if metadata contains error information
            if metadata and 'error' in metadata:
                error_type = metadata.get('error')
                error_message = metadata.get('message', f"Failed to create your {format_name} image.")
                retry_suggested = metadata.get('retry_suggested', True)
                
                if error_type == 'service_unavailable':
                    embed = bot.discord_service.create_error_embed(
                        "🔧 The image generation service is temporarily busy.\n\n"
                        "This usually resolves quickly - please try again in a few moments.",
                        is_user_error=True
                    )
                elif error_type == 'rate_limited':
                    embed = bot.discord_service.create_error_embed(
                        "⏱️ Image generation is temporarily rate limited.\n\n"
                        "Please wait a moment before trying again.",
                        is_user_error=True
                    )
                elif error_type == 'auth_failed':
                    embed = bot.discord_service.create_error_embed(
                        "❌ Image generation service authentication failed.\n\n"
                        "Please contact support if this persists.",
                        is_user_error=False
                    )
                else:
                    embed = bot.discord_service.create_error_embed(
                        f"❌ {error_message}\n\n"
                        f"{'Please try again in a moment.' if retry_suggested else 'Please contact support if this persists.'}",
                        is_user_error=retry_suggested
                    )
            else:
                # Generic fallback error
                embed = bot.discord_service.create_error_embed(
                    f"Failed to create your {format_name} image. Please try again in a moment."
                )
            await interaction.followup.send(embed=embed)
            bot.collision_prevention.complete_request(user_id)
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
        
        # Deduct credits for successful generation
        bot.credit_service.deduct_credits(str(user_id), interaction.user)
        
        # Complete request tracking
        bot.collision_prevention.complete_request(user_id)
        
        logger.info(f"Successfully created {format_name} image for user {interaction.user.name}")
        
    except Exception as e:
        # Complete request tracking even on error
        bot.collision_prevention.complete_request(user_id)
        
        logger.error(f"Error in {format_name} image command: {e}")
        embed = bot.discord_service.create_error_embed(
            f"An unexpected error occurred while creating your {format_name} image."
        )
        await interaction.followup.send(embed=embed)


def _get_optimal_products_description(aspect_ratio: str) -> str:
    """Get description of optimal products for aspect ratio"""
    descriptions = {
        "16:9": "Gaming Playmats, Business Cards, Stickers, Coffee Mugs",
        "1:1": "T-Shirts, Hoodies, Button Pins, Magnets",  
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

def main():
    """Main entry point with proper startup sequence"""
    # Verify required environment variables
    if not os.getenv("DISCORD_BOT_TOKEN"):
        logger.error("DISCORD_BOT_TOKEN environment variable is required!")
        logger.error("Please configure DISCORD_BOT_TOKEN in your environment variables or secrets")
        exit(1)
    
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY environment variable is required!")
        logger.error("Please configure OPENAI_API_KEY in your environment variables or secrets")
        exit(1)
    
    # Log deployment information
    logger.info("Starting Discord AI Image Bot...")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Working directory: {os.getcwd()}")
    
    # Start health check server in background for deployment monitoring
    health_thread = threading.Thread(target=start_health_server, daemon=True)
    health_thread.start()
    
    # Give health server time to start
    import time
    time.sleep(2)
    logger.info("Health check server started on port 8080")
    
    # Run the bot
    try:
        discord_token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
        if not discord_token:
            logger.error("DISCORD_BOT_TOKEN is empty or not set")
            exit(1)
        bot.run(discord_token)
    except KeyboardInterrupt:
        logger.info("Bot shutdown requested")
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        exit(1)

if __name__ == "__main__":
    main()
