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
from utils.image_generator import ImageGenerator
from utils.responses_client import ResponsesImageGenerator
from utils.conversation_manager import ConversationManager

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
        self.image_generator = ImageGenerator(REDACTED_SECRET)
        self.responses_generator = ResponsesImageGenerator(REDACTED_SECRET)
        self.conversation_manager = ConversationManager()
        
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

@bot.tree.command(name="generate", description="Generate an AI image using DALL-E")
@app_commands.describe(prompt="Describe the image you want to generate")
async def generate_image(interaction: discord.Interaction, prompt: str):
    """Generate an AI image using DALL-E based on user prompt"""
    
    # Check rate limiting
    user_id = interaction.user.id
    if not bot.rate_limiter.check_rate_limit(user_id):
        cooldown_time = bot.rate_limiter.get_cooldown_time(user_id)
        await interaction.response.send_message(
            f"⏰ You're being rate limited! Please wait {cooldown_time:.0f} seconds before generating another image.",
            ephemeral=True
        )
        return
    
    # Validate prompt length
    if len(prompt) > 1000:
        await interaction.response.send_message(
            "❌ Prompt is too long! Please keep it under 1000 characters.",
            ephemeral=True
        )
        return
    
    if len(prompt.strip()) < 3:
        await interaction.response.send_message(
            "❌ Prompt is too short! Please provide a more detailed description.",
            ephemeral=True
        )
        return
    
    # Defer response since image generation takes time
    await interaction.response.defer()
    
    try:
        logger.info(f"Generating image for user {interaction.user.name} with prompt: {prompt[:100]}...")
        
        # Check if user has an active session
        channel_id = interaction.channel_id
        existing_session = bot.conversation_manager.get_session(user_id, channel_id)
        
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

@bot.tree.command(name="help", description="Show help information about the AI image bot")
async def help_command(interaction: discord.Interaction):
    """Display help information"""
    
    embed = discord.Embed(
        title="🤖 AI Image Bot Help",
        description="Generate amazing AI images using GPT Image!",
        color=0x0099ff
    )
    
    embed.add_field(
        name="📝 Commands",
        value="`/generate <prompt>` - Generate or edit an AI image\n`/status` - Check rate limits and session info\n`/end_session` - End current editing session\n`/help` - Show this help message",
        inline=False
    )
    
    embed.add_field(
        name="🎨 Multi-turn Editing",
        value="• Generate an image with `/generate`\n• Use `/generate` again to edit the same image\n• Sessions last 30 minutes of inactivity\n• Use `/end_session` to start fresh",
        inline=False
    )
    
    embed.add_field(
        name="⚡ Usage Tips",
        value="• Be descriptive with your prompts\n• Specify art styles, colors, or mood\n• Keep prompts under 1000 characters\n• Try editing: 'make it more colorful', 'add a sunset background'",
        inline=False
    )
    
    embed.add_field(
        name="⏰ Rate Limits",
        value="• 3 images per 10 minutes per user\n• This helps prevent spam and manage costs",
        inline=False
    )
    
    embed.add_field(
        name="🎨 Example Prompts",
        value="• `a majestic dragon flying over a crystal lake at sunset`\n• `cyberpunk cityscape with neon lights, digital art`\n• `cute cat wearing a wizard hat, cartoon style`",
        inline=False
    )
    
    embed.set_footer(text="Powered by OpenAI GPT Image")
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="end_session", description="End your current image editing session")
async def end_session_command(interaction: discord.Interaction):
    """End the current image editing session"""
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    
    session = bot.conversation_manager.get_session(user_id, channel_id)
    
    if not session:
        await interaction.response.send_message(
            "❌ You don't have an active image editing session in this channel.",
            ephemeral=True
        )
        return
    
    bot.conversation_manager.end_user_session(user_id, channel_id)
    
    embed = discord.Embed(
        title="✅ Session Ended",
        description=f"Your image editing session has been ended.\nTotal generations in this session: **{session.generation_count}**",
        color=0x00ff00
    )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)
    logger.info(f"User {interaction.user.name} ended their editing session")

@bot.tree.command(name="status", description="Check your current rate limit status")
async def status_command(interaction: discord.Interaction):
    """Check user's rate limit status"""
    
    user_id = interaction.user.id
    channel_id = interaction.channel_id
    remaining_uses = bot.rate_limiter.get_remaining_uses(user_id)
    cooldown_time = bot.rate_limiter.get_cooldown_time(user_id)
    session = bot.conversation_manager.get_session(user_id, channel_id)
    
    embed = discord.Embed(
        title="📊 Your Status",
        color=0x00ff00 if remaining_uses > 0 else 0xff9900
    )
    
    if remaining_uses > 0:
        embed.add_field(
            name="✅ Available Generations",
            value=f"{remaining_uses}/3 remaining",
            inline=False
        )
    else:
        embed.add_field(
            name="⏰ Rate Limited",
            value=f"Reset in {cooldown_time:.0f} seconds",
            inline=False
        )
    
    # Add session info
    if session:
        embed.add_field(
            name="🎨 Active Editing Session",
            value=f"Generation #{session.generation_count}\nUse `/generate` to continue editing\nUse `/end_session` to end",
            inline=False
        )
    else:
        embed.add_field(
            name="💡 Multi-turn Editing",
            value="Use `/generate` to create an image, then use `/generate` again to edit it!",
            inline=False
        )
    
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
