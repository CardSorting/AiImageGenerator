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
from services.content_safety_service import ContentSafetyService
from button_system import StreamlinedProductMockupButtonView
from ui.enhanced_button_views import get_enhanced_button_view_for_aspect_ratio
from ui.aspect_ratio_button_views import get_button_view_for_aspect_ratio
from services.persistent_session_service import PersistentSessionService
from services.queue_manager import get_queue_manager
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
        
        # Initialize content safety service
        self.content_safety = ContentSafetyService()
        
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
        
        # Initialize unified queue manager
        self.queue_manager = get_queue_manager()
        
    async def setup_hook(self):
        """Called when the bot is starting up"""
        logger.info("Bot is starting up...")
        
        # Initialize unified queue manager with services
        try:
            from services.image_editing_service import ImageEditingService
            from services.seo_optimization_service import SEOOptimizationService
            
            # Create editing service using FAL AI
            editing_service = ImageEditingService(self.config.fal_api_key)
            
            # Create SEO service
            seo_service = SEOOptimizationService()
            
            # Initialize queue manager with all services
            await self.queue_manager.initialize(
                image_service=self.image_service,
                woocommerce_service=self.image_service.woocommerce_service,
                editing_service=editing_service,
                seo_service=seo_service,
                wordpress_media_service=getattr(self.image_service, 'wordpress_media_service', None)
            )
            logger.info("Unified queue manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize unified queue manager: {e}")
            # Don't crash the bot if queue manager fails to start
        
        # Legacy: Start WooCommerce sync queue if available (will be replaced by unified queue)
        if hasattr(self.image_service, 'sync_queue') and self.image_service.sync_queue:
            await self.image_service.start_sync_queue()
            logger.info("Legacy WooCommerce sync queue started")
        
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
        
        # Stop unified queue manager
        try:
            await self.queue_manager.shutdown()
            logger.info("Unified queue manager stopped")
        except Exception as e:
            logger.error(f"Error stopping queue manager: {e}")
        
        # Stop legacy WooCommerce sync queue
        if hasattr(self.image_service, 'sync_queue') and self.image_service.sync_queue:
            await self.image_service.stop_sync_queue()
            logger.info("Legacy WooCommerce sync queue stopped")
        
        await super().close()

# Create bot instance
bot = AIImageBot()

# Channel restriction configuration
ALLOWED_CHANNEL_ID = 1287395212502499429  # Only allow bot commands in this channel

async def check_channel_restriction(interaction: discord.Interaction) -> bool:
    """Check if the interaction is in the allowed channel and provide helpful redirection"""
    
    # Check if this is the correct channel
    if interaction.channel_id == ALLOWED_CHANNEL_ID:
        return True
    
    # Get server invite URL from environment
    server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
    
    # Check if user is in the correct server by looking at guild ID
    correct_guild_id = None
    if bot.guilds:
        # Find the guild that contains the allowed channel
        for guild in bot.guilds:
            channel = guild.get_channel(ALLOWED_CHANNEL_ID)
            if channel:
                correct_guild_id = guild.id
                break
    
    # Determine if user is in wrong channel or wrong server
    if interaction.guild_id == correct_guild_id:
        # User is in correct server but wrong channel
        try:
            # Try to get the correct channel to mention it
            correct_channel = bot.get_channel(ALLOWED_CHANNEL_ID)
            channel_mention = correct_channel.mention if correct_channel else f"<#{ALLOWED_CHANNEL_ID}>"
            
            embed = discord.Embed(
                title="🔀 Wrong Channel",
                description=(
                    f"Hey there! I can only respond to commands in {channel_mention}.\n\n"
                    f"🎯 **Please use {channel_mention} for all bot commands!**\n\n"
                    f"This helps keep our server organized and ensures the best experience for everyone. "
                    f"Head over there and try your command again! ✨"
                ),
                color=0xffa500
            )
            embed.set_footer(text="Thanks for helping keep our server tidy! 🧹")
        except:
            # Fallback if we can't get channel info
            embed = discord.Embed(
                title="🔀 Wrong Channel",
                description=(
                    f"Hey there! I can only respond to commands in the designated bot channel.\n\n"
                    f"🎯 **Please find the bot channel and use it for all commands!**\n\n"
                    f"This helps keep our server organized and ensures the best experience for everyone. ✨"
                ),
                color=0xffa500
            )
    else:
        # User is in a different server entirely
        embed = discord.Embed(
            title="🌐 Wrong Server",
            description=(
                f"Hi! It looks like you're trying to use my commands from a different server.\n\n"
                f"🏠 **To use my features, please join our main server:**\n"
                f"[**Click here to join!**]({server_invite})\n\n"
                f"🎨 Once you're there, look for the bot commands channel and start creating amazing art!\n\n"
                f"✨ **What you'll get:**\n"
                f"• Free image generation credits\n"
                f"• Access to all AI art tools\n"
                f"• Amazing creative community\n"
                f"• Daily bonuses and rewards"
            ),
            color=0x00d4aa
        )
        embed.set_footer(text="Join us and start your creative journey! 🚀")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)
    return False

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
    
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    user_id = interaction.user.id
    
    # SECURITY FIX: Atomic credit check and deduction
    can_afford, credit_message, cost = bot.credit_service.atomic_check_and_deduct_credits(str(user_id), interaction.user)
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
    
    # Enhanced prompt safety validation
    is_safe, safety_error, violation_severity = bot.content_safety.validate_prompt(prompt, str(user_id))
    
    # Check if user is suspended
    is_suspended, suspension_msg = bot.content_safety.is_user_suspended(str(user_id))
    if is_suspended:
        embed = bot.discord_service.create_error_embed(
            f"🚫 {suspension_msg}",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    if not is_safe:
        # Send user error message
        error_msg = f"❌ {safety_error}\n\nPlease ensure your prompt follows our community guidelines."
        if suspension_msg:
            error_msg += f"\n\n⚠️ {suspension_msg}"
        
        embed = bot.discord_service.create_error_embed(error_msg, is_user_error=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
        # Send admin notification for severe violations
        if violation_severity == "severe":
            await bot._notify_admin_of_violation(interaction.user, prompt, violation_severity)
        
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
        
        # Use unified queue for image editing
        job_id = await bot.queue_manager.edit_image(
            user_id=user_id,
            user_name=interaction.user.display_name,
            prompt=prompt,
            processed_images=[primary_image],
            channel_id=interaction.channel_id,
            mask_file_id=mask_file_id
        )
        
        # SECURITY FIX: Credits already atomically deducted, proceed with generation
        
        # Wait for job completion
        result = await bot.queue_manager.wait_for_job_completion(job_id, timeout=120.0)
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to edit image') if result else 'Job timed out'
            
            # SECURITY FIX: Refund credits if image generation failed
            try:
                bot.credit_service.refund_credits(str(user_id), interaction.user)
                logger.info(f"Refunded credits for failed edit by user {user_id}")
            except Exception as refund_error:
                logger.error(f"Failed to refund credits for user {user_id}: {refund_error}")
            
            raise ValueError(error_msg)
        
        image_bytes = result['image_bytes']
        metadata = result.get('metadata', {})
        
        if not image_bytes:
            # SECURITY FIX: Refund credits if no image was generated
            try:
                bot.credit_service.refund_credits(str(user_id), interaction.user)
                logger.info(f"Refunded credits for failed edit (no image) by user {user_id}")
            except Exception as refund_error:
                logger.error(f"Failed to refund credits for user {user_id}: {refund_error}")
            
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
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    embed = bot.credit_service.create_subscription_embed(interaction.user)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="daily-bonus", description="Claim your daily login bonus and build your streak!")
async def claim_daily_bonus_command(interaction: discord.Interaction):
    """Claim daily login bonus"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    success, message = bot.credit_service.claim_daily_bonus(str(interaction.user.id), interaction.user)
    
    if success:
        embed = discord.Embed(
            title="🌟 Daily Bonus Claimed!",
            description=message,
            color=0x00ff00
        )
    else:
        embed = discord.Embed(
            title="☀️ Daily Bonus",
            description=message,
            color=0xff9900
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="claim-weekly-bonus", description="Claim your weekly bonus credits (free tier only)")
async def claim_weekly_bonus_command(interaction: discord.Interaction):
    """Claim weekly bonus credits for new free tier users"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    success, message = bot.credit_service.claim_weekly_bonus(str(interaction.user.id), interaction.user)
    
    if success:
        embed = discord.Embed(
            title="🎉 Weekly Bonus Claimed!",
            description=message,
            color=0x00ff00
        )
    else:
        embed = discord.Embed(
            title="🎁 Weekly Bonus",
            description=message,
            color=0xff9900
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="get-referral-code", description="Get your referral code to invite friends to the server!")
async def get_referral_code_command(interaction: discord.Interaction):
    """Get user's referral code for inviting friends"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    referral_code = bot.credit_service.get_referral_code(str(interaction.user.id), interaction.user)
    
    embed = discord.Embed(
        title="🤝 Your Referral Code",
        description=(
            f"**Your Code:** `{referral_code}`\n\n"
            f"🌟 **Share this code with friends** who want to join our creative server!\n\n"
            f"💰 **When they use it, you both get 5 bonus credits!**\n\n"
            f"📋 **How it works:**\n"
            f"1. Share your code: `{referral_code}`\n"
            f"2. They join the server and use `/use-referral-code {referral_code}`\n"
            f"3. You both earn 5 credits instantly!\n\n"
            f"🏆 **Referral Achievement:** Get your first referral for bonus rewards!"
        ),
        color=0x00D4AA
    )
    
    # Get referral stats
    try:
        credit_info = bot.credit_service.get_user_credits_info(str(interaction.user.id), interaction.user)
        db_user = bot.credit_service.db.get_or_create_user(str(interaction.user.id), interaction.user.display_name)
        referral_count = getattr(db_user, 'referral_count', 0) or 0
        
        embed.add_field(
            name="📈 Your Referral Stats",
            value=f"🎯 Friends referred: **{referral_count}**",
            inline=False
        )
    except:
        embed.add_field(
            name="📈 Your Referral Stats", 
            value="🎯 Friends referred: **0**",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="use-referral-code", description="Use a referral code after joining the server to earn bonus credits!")
@app_commands.describe(code="The referral code from your friend")
async def use_referral_code_command(interaction: discord.Interaction, code: str):
    """Use a referral code for bonus credits"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    success, message = bot.credit_service.use_referral_code(str(interaction.user.id), interaction.user.display_name, code.upper())
    
    if success:
        embed = discord.Embed(
            title="🎉 Referral Success!",
            description=message,
            color=0x00ff00
        )
    else:
        embed = discord.Embed(
            title="🤝 Referral Code",
            description=message,
            color=0xff9900
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="subscribe", description="Get information about subscribing for monthly credits")
async def subscribe_command(interaction: discord.Interaction):
    """Display subscription information and server invite"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
    
    embed = discord.Embed(
        title="🚀 Subscribe for Monthly Credits!",
        description="Join our Discord server to access subscription tiers and get monthly image generation credits!",
        color=0x00ff00
    )
    
    embed.add_field(
        name="✨ Free Creator Benefits (Always Available!)",
        value=(
            "🎨 **10 image generations** per month\n"
            "🏷️ **15 stickers** per month\n"
            "🌅 **Daily login bonuses** (up to 3 credits/day!)\n"
            "🏆 **Achievement rewards** for milestones\n"
            "🎁 **First creation bonus** (3 credits)\n"
            "🤝 **Referral system** (5 credits for you & friend)\n"
            "📅 **Weekly bonuses** for new users (first month)"
        ),
        inline=False
    )
    
    embed.add_field(
        name="💎 Subscription Tiers",
        value=(
            "**Supporter** - $4/month\n"
            "• 57 monthly credits\n"
            "• Unlimited stickers at reduced cost\n\n"
            "**Supporter+** - $5/month\n"
            "• 71 monthly credits\n"
            "• All Supporter benefits\n\n"
            "**Super Supporter** - $10/month\n"
            "• 143 monthly credits\n"
            "• Premium support access"
        ),
        inline=False
    )
    
    embed.add_field(
        name="🤝 Grow the Community & Earn Credits",
        value=(
            "**Share the creative love and get rewarded!**\n\n"
            "🎯 Use `/get-referral-code` to get your unique code\n"
            "📢 Share it with friends who want to create art\n"
            "🎉 When they join and use your code, you both get 5 credits!\n"
            "🏆 First referral unlocks the Community Builder achievement"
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
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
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
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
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
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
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
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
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
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    embed = bot.discord_service.create_help_embed()
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="image-wide", description="Create a widescreen (16:9) image optimized for playmats, business cards, coffee mugs, and banners")
@app_commands.describe(prompt="Describe the widescreen image you want to create")
async def image_wide_command(interaction: discord.Interaction, prompt: str):
    """Create a new widescreen image optimized for specific products"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    await _create_aspect_ratio_image(interaction, prompt, "16:9", "widescreen")


@bot.tree.command(name="image-square", description="Create a square (1:1) image optimized for shirts, hoodies, and social media")
@app_commands.describe(prompt="Describe the square image you want to create")
async def image_square_command(interaction: discord.Interaction, prompt: str):
    """Create a new square image optimized for specific products"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    await _create_aspect_ratio_image(interaction, prompt, "1:1", "square")


@bot.tree.command(name="image-tall", description="Create a portrait (9:16) image optimized for phone cases, trading cards, and posters")
@app_commands.describe(prompt="Describe the portrait image you want to create")
async def image_tall_command(interaction: discord.Interaction, prompt: str):
    """Create a new portrait image optimized for specific products"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    await _create_aspect_ratio_image(interaction, prompt, "9:16", "portrait")


@bot.tree.command(name="image-classic", description="Create a classic (4:3) image optimized for notebooks, posters, and canvas prints")
@app_commands.describe(prompt="Describe the classic format image you want to create")
async def image_classic_command(interaction: discord.Interaction, prompt: str):
    """Create a new classic format image optimized for specific products"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    await _create_aspect_ratio_image(interaction, prompt, "4:3", "classic")


@bot.tree.command(name="sticker", description="Create a sticker from a text prompt with transparent background")
@app_commands.describe(prompt="Describe the sticker you want to create (e.g., 'a cute cat')")
async def sticker_command(interaction: discord.Interaction, prompt: str):
    """Create a sticker from a text prompt using Replicate's sticker-maker model"""
    # Check channel restriction first
    if not await check_channel_restriction(interaction):
        return
    
    user_id = interaction.user.id
    
    # SECURITY FIX: Atomic credit check and deduction for stickers
    can_afford, credit_message, cost = bot.credit_service.atomic_check_and_deduct_credits(str(user_id), interaction.user, "sticker")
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
    
    # Enhanced prompt safety validation
    is_safe, safety_error, violation_severity = bot.content_safety.validate_prompt(prompt, str(user_id))
    
    # Check if user is suspended
    is_suspended, suspension_msg = bot.content_safety.is_user_suspended(str(user_id))
    if is_suspended:
        embed = bot.discord_service.create_error_embed(
            f"🚫 {suspension_msg}",
            is_user_error=True
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    if not is_safe:
        # Send user error message
        error_msg = f"❌ {safety_error}\n\nPlease ensure your prompt follows our community guidelines."
        if suspension_msg:
            error_msg += f"\n\n⚠️ {suspension_msg}"
        
        embed = bot.discord_service.create_error_embed(error_msg, is_user_error=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
        # Send admin notification for severe violations
        if violation_severity == "severe":
            await bot._notify_admin_of_violation(interaction.user, prompt, violation_severity)
        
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
    
    # Defer response since sticker processing takes time
    await interaction.response.defer()
    
    try:
        from io import BytesIO
        
        # SECURITY FIX: Credits already atomically deducted, proceed with generation
        
        # Use unified queue for sticker creation
        logger.info(f"Creating sticker for user {interaction.user.name} with prompt: {prompt}")
        
        job_id = await bot.queue_manager.create_sticker(
            user_id=user_id,
            user_name=interaction.user.display_name,
            prompt=prompt
        )
        
        # Wait for job completion
        result = await bot.queue_manager.wait_for_job_completion(job_id, timeout=120.0)
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to generate sticker') if result else 'Job timed out'
            
            # SECURITY FIX: Refund credits if sticker generation failed
            try:
                bot.credit_service.refund_credits(str(user_id), interaction.user, "sticker")
                logger.info(f"Refunded credits for failed sticker by user {user_id}")
            except Exception as refund_error:
                logger.error(f"Failed to refund credits for user {user_id}: {refund_error}")
            
            embed = bot.discord_service.create_error_embed(error_msg)
            await interaction.followup.send(embed=embed)
            bot.collision_prevention.complete_request(user_id)
            return
        
        sticker_data = result['image_bytes']
        
        if not sticker_data:
            # SECURITY FIX: Refund credits if no sticker was generated
            try:
                bot.credit_service.refund_credits(str(user_id), interaction.user, "sticker")
                logger.info(f"Refunded credits for failed sticker (no data) by user {user_id}")
            except Exception as refund_error:
                logger.error(f"Failed to refund credits for user {user_id}: {refund_error}")
            
            embed = bot.discord_service.create_error_embed("Failed to generate sticker")
            await interaction.followup.send(embed=embed)
            bot.collision_prevention.complete_request(user_id)
            return
        
        # Create Discord file
        sticker_file = discord.File(fp=BytesIO(sticker_data), filename="sticker.webp")
        
        # Create embed with pricing info
        tier = bot.credit_service.get_user_subscription_tier(interaction.user)
        embed = discord.Embed(
            title="🏷️ Sticker Created!",
            description=f"Your sticker has been generated from the prompt: **{prompt}**",
            color=0x00ff00
        )
        embed.add_field(
            name="Prompt",
            value=f"**{prompt}**",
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
                
                # Use the provided prompt as the base for WooCommerce sync
                base_prompt = f"Vinyl sticker design: {prompt}"
                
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
        
        # SECURITY FIX: Credits already deducted before generation, no need to deduct again
        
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
    
    # SECURITY FIX: Atomic credit check and deduction
    can_afford, credit_message, cost = bot.credit_service.atomic_check_and_deduct_credits(str(user_id), interaction.user)
    if not can_afford:
        embed = bot.discord_service.create_error_embed(credit_message, is_user_error=True)
        
        # Add subscription button for free users
        view = None
        if "Subscription Required" in credit_message:
            from ui.subscription_views import SubscriptionButtonView
            server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
            view = SubscriptionButtonView(server_invite)
        
        if view:
            await interaction.followup.send(embed=embed, view=view, ephemeral=True)
        else:
            await interaction.followup.send(embed=embed, ephemeral=True)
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
    
    # Enhanced prompt safety validation
    is_safe, safety_error, violation_severity = bot.content_safety.validate_prompt(prompt, str(user_id))
    
    # Check if user is suspended
    is_suspended, suspension_msg = bot.content_safety.is_user_suspended(str(user_id))
    if is_suspended:
        embed = bot.discord_service.create_error_embed(
            f"🚫 {suspension_msg}",
            is_user_error=True
        )
        await interaction.followup.send(embed=embed, ephemeral=True)
        bot.collision_prevention.complete_request(user_id)
        return
    
    if not is_safe:
        # Send user error message
        error_msg = f"❌ {safety_error}\n\nPlease ensure your prompt follows our community guidelines."
        if suspension_msg:
            error_msg += f"\n\n⚠️ {suspension_msg}"
        
        embed = bot.discord_service.create_error_embed(error_msg, is_user_error=True)
        await interaction.followup.send(embed=embed, ephemeral=True)
        
        # Send admin notification for severe violations
        if violation_severity == "severe":
            await bot._notify_admin_of_violation(interaction.user, prompt, violation_severity)
        
        bot.collision_prevention.complete_request(user_id)
        return
    
    # Basic prompt validation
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
        # SECURITY FIX: Credits already atomically deducted, proceed with generation
        
        # Use unified queue for image generation
        job_id = await bot.queue_manager.create_image(
            user_id=user_id,
            user_name=interaction.user.display_name,
            prompt=prompt,
            channel_id=channel_id,
            aspect_ratio=aspect_ratio
        )
        
        # Wait for job completion
        result = await bot.queue_manager.wait_for_job_completion(job_id, timeout=120.0)
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to generate image') if result else 'Job timed out'
            
            # SECURITY FIX: Refund credits if image generation failed
            try:
                bot.credit_service.refund_credits(str(user_id), interaction.user)
                logger.info(f"Refunded credits for failed {format_name} image by user {user_id}")
            except Exception as refund_error:
                logger.error(f"Failed to refund credits for user {user_id}: {refund_error}")
            
            raise ValueError(error_msg)
        
        image_bytes = result['image_bytes']
        metadata = result.get('metadata', {})
        is_edit = result.get('is_edit', False)
        
        if not image_bytes:
            # SECURITY FIX: Refund credits if no image was generated
            try:
                bot.credit_service.refund_credits(str(user_id), interaction.user)
                logger.info(f"Refunded credits for failed {format_name} image (no bytes) by user {user_id}")
            except Exception as refund_error:
                logger.error(f"Failed to refund credits for user {user_id}: {refund_error}")
            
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
            aspect_ratio, prompt, user_id, bot.image_service, image_bytes, bot.credit_service
        )
        
        await interaction.followup.send(embed=embed, file=file, view=view)
        
        # SECURITY FIX: Credits already deducted before generation, no need to deduct again
        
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


@bot.event
async def on_member_join(member):
    """Welcome new members and prompt for referral codes"""
    try:
        # Wait a moment for the member to settle in
        await asyncio.sleep(2)
        
        # Send welcome DM with referral code prompt
        welcome_embed = discord.Embed(
            title="🎨 Welcome to the Creative Community!",
            description=(
                f"Hey **{member.display_name}**! Welcome to our amazing creative server! 🎉\n\n"
                f"✨ **Get started with FREE credits:**\n"
                f"• 10 monthly credits as a Free Creator\n"
                f"• 15 monthly stickers\n"
                f"• Daily login bonuses (up to 3 credits/day!)\n"
                f"• Achievement rewards\n\n"
                f"🤝 **Were you referred by a friend?**\n"
                f"If someone shared a referral code with you, use:\n"
                f"`/use-referral-code YOUR_CODE`\n"
                f"*Both you and your friend will get 5 bonus credits!*\n\n"
                f"🚀 **Ready to create?**\n"
                f"• `/credits` - Check your available credits\n"
                f"• `/daily-bonus` - Claim daily bonuses\n"
                f"• `/image` - Start creating amazing art!\n"
                f"• `/subscribe` - See all the benefits\n\n"
                f"Need help? Just ask in the server - our community is here to help! 💫"
            ),
            color=0x00D4AA
        )
        
        welcome_embed.set_footer(text="🌟 Start your creative journey today!")
        
        # Try to send DM
        try:
            await member.send(embed=welcome_embed)
            logger.info(f"Sent welcome DM to new member: {member.display_name} ({member.id})")
        except discord.Forbidden:
            # If DM fails, try to find a general channel to post a welcome
            logger.info(f"Couldn't DM {member.display_name}, DMs may be disabled")
            
            # Find a suitable channel for welcome message
            general_channel = None
            for channel in member.guild.text_channels:
                if any(keyword in channel.name.lower() for keyword in ['general', 'welcome', 'chat']):
                    if channel.permissions_for(member.guild.me).send_messages:
                        general_channel = channel
                        break
            
            if general_channel:
                welcome_msg = (
                    f"🎉 Welcome **{member.display_name}** to our creative community!\n\n"
                    f"🎁 **Got a referral code?** Use `/use-referral-code YOUR_CODE` to get bonus credits!\n"
                    f"✨ **Get started:** Use `/credits` to see your free creator benefits!\n"
                    f"🚀 **Start creating:** Try `/image` to make your first masterpiece!"
                )
                
                await general_channel.send(welcome_msg, delete_after=300)  # Auto-delete after 5 minutes
                logger.info(f"Sent welcome message to {general_channel.name} for {member.display_name}")
        
    except Exception as e:
        logger.error(f"Error in on_member_join for {member.display_name}: {e}")

    async def _notify_admin_of_violation(self, user: discord.User, prompt: str, severity: str):
        """Notify administrators of severe safety violations"""
        try:
            # Get admin channel (you can configure this in your config)
            admin_channel_id = os.getenv("ADMIN_CHANNEL_ID")
            if not admin_channel_id:
                REDACTED_SECRET"ADMIN_CHANNEL_ID not configured, cannot send admin notifications")
                return
            
            admin_channel = self.get_channel(int(admin_channel_id))
            if not admin_channel:
                REDACTED_SECRETf"Admin channel {admin_channel_id} not found")
                return
            
            # Create admin notification embed
            embed = discord.Embed(
                title="🚨 Severe Safety Violation Detected",
                description=f"**User:** {user.mention} ({user.display_name})\n**User ID:** {user.id}",
                color=0xFF0000,
                timestamp=datetime.now()
            )
            
            embed.add_field(
                name="Violation Details",
                value=f"**Severity:** {severity.upper()}\n**Prompt:** {prompt[:200]}{'...' if len(prompt) > 200 else ''}",
                inline=False
            )
            
            embed.add_field(
                name="Actions Taken",
                value="• Prompt rejected\n• Violation logged\n• User warned",
                inline=True
            )
            
            violation_count = self.content_safety.get_user_violation_count(str(user.id))
            embed.add_field(
                name="User History",
                value=f"Total violations: {violation_count}",
                inline=True
            )
            
            embed.set_footer(text="Review user activity and consider additional moderation actions if needed")
            
            await admin_channel.send(embed=embed)
            logger.info(f"Sent admin notification for severe violation by user {user.id}")
            
        except Exception as e:
            logger.error(f"Failed to send admin notification: {e}")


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
