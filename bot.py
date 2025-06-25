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
        # Create new image (no longer does continuous editing)
        image_bytes, metadata, is_edit = await bot.image_service.create_new_image(
            user_id, channel_id, prompt
        )
        
        if not image_bytes:
            embed = bot.discord_service.create_error_embed(
                "Failed to process your image request. Please try again in a moment."
            )
            await interaction.followup.send(embed=embed)
            return
        
        # Create Discord file and embed with style buttons
        file = discord.File(fp=image_bytes, filename="generated_image.png")
        embed = bot.discord_service.create_new_image_embed(prompt, metadata, interaction.user)
        
        # Create style transformation buttons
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

class StyleButtonView(discord.ui.View):
    """View with style transformation buttons"""
    
    def __init__(self, original_prompt: str, user_id: int, image_service, discord_service, rate_limiter):
        super().__init__(timeout=600)  # 10 minutes timeout
        self.original_prompt = original_prompt
        self.user_id = user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
    
    @discord.ui.button(label="🎨 Pop Art", style=discord.ButtonStyle.secondary)
    async def pop_art_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "pop_art", "Pop Art")
    
    @discord.ui.button(label="🏛️ Classical", style=discord.ButtonStyle.secondary)
    async def classical_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "classical", "Classical")
    
    @discord.ui.button(label="🚀 Sci-Fi", style=discord.ButtonStyle.secondary)
    async def scifi_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "sci_fi", "Sci-Fi")
    
    @discord.ui.button(label="🎮 Pixel Art", style=discord.ButtonStyle.secondary)
    async def pixel_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "pixel", "Pixel Art")
    
    @discord.ui.button(label="🌸 Anime", style=discord.ButtonStyle.secondary)
    async def anime_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "anime", "Anime")
    
    @discord.ui.button(label="😄 Cartoon", style=discord.ButtonStyle.secondary)
    async def cartoon_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "cartoon", "Cartoon")
    
    async def _handle_style_button(self, interaction: discord.Interaction, style: str, style_name: str):
        """Handle style transformation button clicks"""
        # Check if the user who clicked is the same as who generated the image
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                "Only the person who generated this image can apply style transformations.",
                ephemeral=True
            )
            return
        
        # Check rate limiting
        if not self.rate_limiter.check_rate_limit(self.user_id):
            cooldown_time = self.rate_limiter.get_cooldown_time(self.user_id)
            embed = self.discord_service.create_error_embed(
                f"Please wait {cooldown_time:.0f} seconds before applying another style.",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        await interaction.response.defer()
        
        try:
            # Apply style transformation
            image_bytes, metadata, _ = await self.image_service.apply_style_transformation(
                self.user_id, self.original_prompt, style, None
            )
            
            if not image_bytes:
                embed = self.discord_service.create_error_embed(
                    f"Failed to apply {style_name} style. Please try again in a moment."
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Create new Discord file and embed
            file = discord.File(fp=image_bytes, filename=f"{style}_styled_image.png")
            
            embed = discord.Embed(
                title=f"✨ {style_name} Style Applied",
                description=f"**Original:** {self.original_prompt}\n**Style:** {style_name}",
                color=0xff6b35
            )
            embed.set_image(url=f"attachment://{style}_styled_image.png")
            embed.set_footer(text=f"Styled for {interaction.user.display_name} • Click other buttons for more styles")
            
            # Create new view for additional transformations
            new_view = StyleButtonView(self.original_prompt, self.user_id, self.image_service, self.discord_service, self.rate_limiter)
            
            await interaction.followup.send(embed=embed, file=file, view=new_view)
            
            # Update rate limiter
            self.rate_limiter.record_usage(self.user_id)
            
            logger.info(f"Applied {style_name} style transformation for user {interaction.user.name}")
            
        except Exception as e:
            logger.error(f"Error applying {style_name} style: {e}")
            embed = self.discord_service.create_error_embed(
                f"An error occurred while applying {style_name} style."
            )
            await interaction.followup.send(embed=embed)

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
        
        # Create Discord file and embed
        file = discord.File(fp=image_bytes, filename="edited_image.png")
        
        embed = discord.Embed(
            title="✏️ Image Edited",
            description=f"**Edit:** {prompt}",
            color=0x9932cc
        )
        
        if mask:
            embed.add_field(
                name="🎭 Inpainting",
                value="Used mask for selective editing",
                inline=True
            )
        
        embed.add_field(
            name="📎 Original",
            value=f"Based on: {image.filename}",
            inline=True
        )
        
        embed.set_image(url="attachment://edited_image.png")
        embed.set_footer(text=f"Edited by {interaction.user.display_name} • Reference-based editing")
        
        await interaction.followup.send(embed=embed, file=file)
        
        # Update rate limiter
        bot.rate_limiter.record_usage(user_id)
        
        logger.info(f"Successfully edited reference image for user {interaction.user.name}")
        
    except Exception as e:
        logger.error(f"Error in edit image command: {e}")
        embed = bot.discord_service.create_error_embed(
            "An unexpected error occurred while editing your image."
        )
        await interaction.followup.send(embed=embed)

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
