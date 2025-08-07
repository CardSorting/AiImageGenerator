import logging
import discord
from typing import Optional, Dict, Any
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logger = logging.getLogger(__name__)

class DiscordService:
    """Service for handling Discord-specific operations and UI"""
    
    @staticmethod
    def create_new_image_embed(prompt: str, metadata: Dict, user: discord.User) -> discord.Embed:
        """Create embed for newly generated image"""
        embed = discord.Embed(
            title="🐝 Your Image is Ready from the Hive!",
            description=f"**{user.display_name}**, the worker bees have crafted something special for you! ✨",
            color=0xFFD700  # Golden honey color
        )
        
        embed.add_field(
            name="🍯 What You Asked For",
            value=f"```{prompt}```",
            inline=False
        )
        
        embed.add_field(
            name="🔥 Fresh from the Creative Hive",
            value="Your image was generated using our buzzing AI colony, powered by DreamBeesArt technology!",
            inline=False
        )
        
        if metadata.get('generation_time'):
            embed.add_field(
                name="⚡ Bee Speed",
                value=f"Created in {metadata['generation_time']:.1f} seconds",
                inline=True
            )
        
        # Show mockup information if available
        if metadata.get('additional_mockups'):
            mockup_count = metadata['additional_mockups']
            mockup_types = metadata.get('mockup_types', [])
            mockup_text = f"Creating {mockup_count} additional product photos: {', '.join(mockup_types)}"
            embed.add_field(
                name="📸 Product Photos",
                value=mockup_text,
                inline=False
            )
        
        embed.add_field(
            name="🎨 Style Transformations",
            value="The queen bee has prepared style options below! Click any button to transform your image instantly.",
            inline=True
        )
        
        embed.set_footer(
            text="🐝 Busy as a bee creating art! Use the buttons below or /help for more hive commands",
            icon_url=user.avatar.url if user.avatar else None
        )
        
        return embed
    
    @staticmethod
    def create_edited_image_embed(edit_instruction: str, metadata: Dict, user: discord.User) -> discord.Embed:
        """Create embed for edited image"""
        embed = discord.Embed(
            title="🐝 The Hive Has Refined Your Creation!",
            description=f"**{user.display_name}**, our worker bees have carefully edited your image according to your wishes! 🎨",
            color=0xFFA500  # Orange honey color
        )
        
        embed.add_field(
            name="✏️ Your Edit Request",
            value=f"```{edit_instruction}```",
            inline=False
        )
        
        embed.add_field(
            name="🔧 Hive Workshop Magic",
            value="Your image was precisely edited by our specialized editor bees, using advanced AI techniques to bring your vision to life!",
            inline=False
        )
        
        if metadata.get('has_mask'):
            embed.add_field(
                name="🎭 Precision Technique",
                value="Inpainting with mask - our detail bees worked on specific areas!",
                inline=True
            )
        
        if metadata.get('reference_count', 0) > 0:
            embed.add_field(
                name="📎 Reference Materials",
                value=f"{metadata['reference_count']} image(s) used as inspiration by the hive",
                inline=True
            )
        
        if metadata.get('generation_time'):
            embed.add_field(
                name="⚡ Crafting Time",
                value=f"Edited in {metadata['generation_time']:.1f} seconds",
                inline=True
            )
        
        embed.add_field(
            name="🌟 Community Remix",
            value="The hive welcomes collaboration! Anyone can remix this masterpiece with the button below.",
            inline=False
        )
        
        embed.set_footer(
            text="🐝 The hive never rests! Your edited masterpiece is complete • Use /help for more commands",
            icon_url=user.avatar.url if user.avatar else None
        )
        
        return embed
    
    @staticmethod
    def create_style_applied_embed(original_prompt: str, style_name: str, user: discord.User) -> discord.Embed:
        """Create embed for style-transformed image"""
        embed = discord.Embed(
            title=f"🎨 The Hive Has Applied {style_name} Magic!",
            description=f"**{user.display_name}**, our artistic bees have transformed your creation with their specialized {style_name.lower()} techniques! ✨",
            color=0xFF6B35  # Vibrant orange-red
        )
        
        embed.add_field(
            name="🍯 Original Sweet Concept",
            value=f"```{original_prompt}```",
            inline=False
        )
        
        embed.add_field(
            name="🎭 Style Transformation",
            value=f"Our **{style_name}** specialist bees have worked their magic, adding their unique artistic flair to your vision!",
            inline=False
        )
        
        embed.add_field(
            name="🐝 Hive Artistry",
            value=f"Each {style_name.lower()} element was carefully crafted by our most talented worker bees in the creative wing of the hive!",
            inline=True
        )
        
        embed.add_field(
            name="🎨 More Styles Await",
            value="The hive has many more artistic talents! Try the other buttons to see different style transformations.",
            inline=True
        )
        
        embed.set_footer(
            text=f"🐝 {style_name} transformation complete! The hive buzzes with creative energy • Try more styles below",
            icon_url=user.avatar.url if user.avatar else None
        )
        
        return embed
    
    @staticmethod
    def create_remix_embed(original_prompt: str, remix_instruction: str, user: discord.User, original_user_id: int) -> discord.Embed:
        """Create embed for remixed image"""
        embed = discord.Embed(
            title="🐝 Community Hive Collaboration!",
            description=f"**{user.display_name}** has joined the creative swarm and remixed a fellow bee's work! The hive grows stronger together! 🎨",
            color=0xDA70D6  # Orchid color for collaboration
        )
        
        embed.add_field(
            name="🍯 Original Hive Creation",
            value=f"```{original_prompt}```",
            inline=False
        )
        
        embed.add_field(
            name="✨ Your Creative Remix",
            value=f"```{remix_instruction}```",
            inline=False
        )
        
        embed.add_field(
            name="🤝 Hive Collaboration",
            value=f"This beautiful remix builds upon <@{original_user_id}>'s original vision, showing how the creative hive works together!",
            inline=False
        )
        
        embed.add_field(
            name="🌟 Community Spirit",
            value="The hive thrives when bees share, build, and create together! Every remix adds sweetness to our collective creativity.",
            inline=True
        )
        
        embed.add_field(
            name="🎨 Keep Creating",
            value="Your remix is now part of the hive's growing gallery of collaborative art!",
            inline=True
        )
        
        embed.set_footer(
            text="🐝 Hive collaboration complete! The creative swarm continues to grow • Keep buzzing with creativity",
            icon_url=user.avatar.url if user.avatar else None
        )
        
        return embed

    @staticmethod
    def create_aspect_ratio_embed(original_prompt: str, aspect_name: str, user: discord.User) -> discord.Embed:
        """Create embed for aspect ratio-transformed image"""
        embed = discord.Embed(
            title=f"📱 The Hive Has Reshaped Your Vision to {aspect_name}!",
            description=f"**{user.display_name}**, our format specialist bees have transformed your creation with perfect {aspect_name.lower()} proportions! ✨",
            color=0x4169E1  # Royal blue for aspect ratio changes
        )
        
        embed.add_field(
            name="🍯 Your Original Vision",
            value=f"```{original_prompt}```",
            inline=False
        )
        
        embed.add_field(
            name="📏 Format Transformation",
            value=f"Our **{aspect_name}** formatting bees have carefully reshaped your image to showcase the perfect proportions!",
            inline=False
        )
        
        embed.add_field(
            name="🐝 Perfect Proportions",
            value=f"Each {aspect_name.lower()} dimension was precisely calculated by our geometry specialist bees!",
            inline=True
        )
        
        embed.add_field(
            name="🎨 More Styles Available",
            value="The hive has many artistic talents! Try the style buttons to add creative flair to your new format.",
            inline=True
        )
        
        embed.set_footer(
            text=f"🐝 {aspect_name} format transformation complete! The hive adapts to every need • Try more styles below",
            icon_url=user.avatar.url if user.avatar else None
        )
        
        return embed
    
    @staticmethod
    def create_mockup_embed(original_prompt: str, mockup_name: str, user: discord.User, mockup_data: Dict) -> discord.Embed:
        """Create embed for product mockup generation"""
        embed = discord.Embed(
            title=f"🛍️ Your {mockup_name} is Ready from the Hive!",
            description=f"**{user.display_name}**, our product specialist bees have transformed your art into a beautiful {mockup_name.lower()}! ✨",
            color=0x32CD32  # Lime green for product mockups
        )
        
        embed.add_field(
            name="🍯 Your Original Creation",
            value=f"```{original_prompt}```",
            inline=False
        )
        
        embed.add_field(
            name="🎨 Product Transformation",
            value=f"Our **{mockup_name}** specialist bees have carefully crafted a realistic product visualization using your artwork!",
            inline=False
        )
        
        embed.add_field(
            name="🐝 Professional Quality",
            value=f"This {mockup_name.lower()} shows your design in a real-world context with professional product photography styling.",
            inline=True
        )
        
        embed.add_field(
            name="🛒 More Products Available",
            value="The hive can create many product types! Try other buttons to see your design on different items.",
            inline=True
        )
        
        embed.set_footer(
            text=f"🐝 {mockup_name} mockup complete! The product hive transforms art into merchandise • Try more products below",
            icon_url=user.avatar.url if user.avatar else None
        )
        
        return embed
    
    @staticmethod
    def create_session_status_embed(session_info: Optional[Dict], remaining_uses: int, cooldown_time: float) -> discord.Embed:
        """Create embed showing user's current status"""
        embed = discord.Embed(
            title="🐝 Your Hive Status & Activity",
            description="Here's what's buzzing in your creative corner of the hive!",
            color=0xFFD700 if remaining_uses > 0 else 0xFF9900
        )
        
        # Rate limiting info
        if remaining_uses > 0:
            embed.add_field(
                name="🍯 Honey Reserves",
                value=f"**{remaining_uses}** sweet creations remaining in your allowance",
                inline=True
            )
        else:
            cooldown_minutes = int(cooldown_time / 60)
            embed.add_field(
                name="⏳ Hive Rest Period",
                value=f"The bees need a break! Fresh honey in **{cooldown_minutes}** minutes",
                inline=True
            )
        
        # Active session info
        if session_info:
            embed.add_field(
                name="🎨 Active Hive Project",
                value=f"Worker bees are busy with your creation!\nThis is generation **#{session_info.get('generation_count', 1)}** in your current project",
                inline=True
            )
            
            time_active = time.time() - session_info.get('created_at', time.time())
            minutes_active = int(time_active / 60)
            embed.add_field(
                name="⏱️ Project Duration",
                value=f"The hive has been working on this for **{minutes_active}** minutes",
                inline=True
            )
        else:
            embed.add_field(
                name="🌟 Ready to Create",
                value="No active projects - the hive is ready for your next creative vision! Use `/image` to start buzzing with ideas.",
                inline=True
            )
        
        embed.add_field(
            name="🚀 Hive Commands",
            value="• `/image` - Let the creative bees generate your vision\n• `/edit` - Have specialist bees refine uploaded images\n• `/help` - Explore all the hive's capabilities",
            inline=False
        )
        
        embed.set_footer(text="🐝 The hive is always buzzing with creativity! Use /finish to complete your current project")
        
        return embed
    
    @staticmethod
    def create_session_ended_embed(session_info: Dict) -> discord.Embed:
        """Create embed for session end confirmation"""
        embed = discord.Embed(
            title="🐝 Project Complete - The Hive Celebrates!",
            description="Your creative project has been successfully completed by the hardworking bees!",
            color=0xFFD700
        )
        
        embed.add_field(
            name="🎨 Project Summary",
            value=f"The hive created **{session_info.get('generation_count', 1)}** generations for your masterpiece",
            inline=True
        )
        
        duration = time.time() - session_info.get('created_at', time.time())
        minutes = int(duration / 60)
        embed.add_field(
            name="⏱️ Total Crafting Time",
            value=f"**{minutes}** minutes of dedicated bee work",
            inline=True
        )
        
        embed.add_field(
            name="🌟 Ready for More",
            value="The creative bees are eager for your next vision! Use `/image` to start a fresh project in the hive.",
            inline=False
        )
        
        embed.add_field(
            name="🍯 Sweet Success",
            value="Another successful collaboration between human creativity and bee artistry!",
            inline=True
        )
        
        embed.set_footer(text="🐝 Thank you for creating with our buzzing hive community!")
        return embed
    
    @staticmethod
    def create_help_embed() -> discord.Embed:
        """Create comprehensive help embed"""
        embed = discord.Embed(
            title="🐝 Welcome to the Creative Hive!",
            description="Our buzzing community of AI bees is ready to bring your artistic visions to life using cutting-edge technology!",
            color=0xFFD700
        )
        
        embed.add_field(
            name="🍯 Essential Hive Commands",
            value=(
                "**`/image <description>`** - General image creation (auto-detects best format)\n"
                "**`/edit <description> <image>`** - Have specialist bees refine uploaded images\n"
                "**`/credits`** - Check your subscription status and monthly credits\n"
                "**`/subscribe`** - Get info about subscribing for monthly credits\n"
                "**`/help`** - Explore all the hive's capabilities (this message)"
            ),
            inline=False
        )
        
        embed.add_field(
            name="📏 Format-Specific Commands",
            value=(
                "**`/image-wide <description>`** - 16:9 widescreen for playmats, business cards\n"
                "**`/image-square <description>`** - 1:1 square for shirts, mugs, social media\n"
                "**`/image-tall <description>`** - 9:16 portrait for phone cases, trading cards\n"
                "**`/image-classic <description>`** - 4:3 classic for notebooks, posters, canvas prints\n"
                "*Each format shows only compatible product buttons for optimal results*"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🎨 Artistic Bee Specialists",
            value=(
                "After creating an image, our specialized artistic bees offer instant transformations:\n"
                "🎨 **Pop Art** - Bold, vibrant comic book magic\n"
                "🏛️ **Classical** - Renaissance and classical masterpieces\n"
                "🚀 **Sci-Fi** - Futuristic, cyberpunk visions\n"
                "🎮 **Pixel** - Retro pixel art nostalgia\n" 
                "🌸 **Anime** - Japanese animation artistry\n"
                "😄 **Cartoon** - Playful, whimsical illustrations"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🤝 Hive Community Features",
            value=(
                "**Style Specialists:** Our artistic bees offer 6 unique transformation styles\n"
                "**Remix Collaboration:** Click ✨ Remix to build upon others' creations\n"
                "**Upload Enhancement:** `/edit` with your own images for precision refinement\n"
                "**Creative Swarm:** The hive grows stronger when bees collaborate and share ideas!"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🍯 Honey Conservation",
            value="**3 sweet creations per 10 minutes** - this keeps our hive healthy and ensures quality work for all bees!",
            inline=True
        )
        
        embed.add_field(
            name="🎯 Master Beekeeper Tips",
            value="• Paint detailed word pictures for the bees\n• Experiment with different artistic styles\n• Use masks for surgical precision in `/edit`",
            inline=True
        )
        
        embed.add_field(
            name="🔥 Hive Technology",
            value="Powered by DreamBeesArt.com - the most advanced creative bee colony in the digital world!",
            inline=False
        )
        
        embed.set_footer(text="🐝 Welcome to DreamBeesArt.com! Every bee contributes to our growing creative community")
        
        return embed
    
    @staticmethod
    def create_error_embed(error_message: str, is_user_error: bool = False) -> discord.Embed:
        """Create standardized error embed"""
        color = 0xff9900 if is_user_error else 0xff0000
        title = "⚠️ Notice" if is_user_error else "❌ Error"
        
        embed = discord.Embed(
            title=title,
            description=error_message,
            color=color
        )
        
        if not is_user_error:
            embed.add_field(
                name="💡 What to try:",
                value="• Wait a moment and try again\n• Check if your prompt is clear and appropriate\n• Use `/status` to check your usage limits",
                inline=False
            )
        
        return embed