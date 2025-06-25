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
            value="Your image was generated using our buzzing AI colony, powered by Google's Gemini technology!",
            inline=False
        )
        
        if metadata.get('generation_time'):
            embed.add_field(
                name="⚡ Bee Speed",
                value=f"Created in {metadata['generation_time']:.1f} seconds",
                inline=True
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
                name="✅ Available Creations",
                value=f"{remaining_uses}/3 remaining",
                inline=True
            )
        else:
            embed.add_field(
                name="⏰ Please Wait",
                value=f"Reset in {cooldown_time:.0f} seconds",
                inline=True
            )
        
        # Session info
        if session_info:
            embed.add_field(
                name="🎨 Active Project",
                value=f"Generation #{session_info['generation_count']}\nUse `/image` to continue editing",
                inline=True
            )
            
            # Calculate session duration
            duration = time.time() - session_info['created_at']
            duration_minutes = int(duration / 60)
            
            embed.add_field(
                name="⏱️ Session Time",
                value=f"{duration_minutes} minutes active\nAuto-expires after 30 min of inactivity",
                inline=False
            )
        else:
            embed.add_field(
                name="💡 Ready to Create",
                value="Use `/image` to generate your first image",
                inline=True
            )
        
        return embed
    
    @staticmethod
    def create_session_ended_embed(session_info: Dict) -> discord.Embed:
        """Create embed for session end confirmation"""
        embed = discord.Embed(
            title="✅ Project Completed",
            description="Your image editing session has been ended successfully.",
            color=0x00ff00
        )
        
        embed.add_field(
            name="📈 Session Summary",
            value=f"Total generations: **{session_info['generation_count']}**\nDuration: **{session_info['duration_minutes']:.1f} minutes**",
            inline=False
        )
        
        embed.add_field(
            name="🆕 Start Fresh",
            value="Use `/image` to begin a new image creation session",
            inline=False
        )
        
        return embed
    
    @staticmethod
    def create_help_embed() -> discord.Embed:
        """Create comprehensive help embed"""
        embed = discord.Embed(
            title="🤖 AI Image Studio Help",
            description="Create and edit amazing AI images with conversational commands!",
            color=0x0099ff
        )
        
        embed.add_field(
            name="🎨 Primary Commands",
            value=(
                "`/image <description>` - Create a fresh new image\n"
                "`/edit <description> <image>` - Edit an uploaded image\n"
                "`/status` - Check your usage and active projects\n"
                "`/finish` - Complete your current editing session"
            ),
            inline=False
        )
        
        embed.add_field(
            name="💡 How It Works",
            value=(
                "• Use `/image` to create images with style & remix buttons\n"
                "• Anyone can remix any image with the ✨ Remix button\n"
                "• Use `/edit` to modify uploaded images\n"
                "• Each operation counts towards your usage limit"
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
            name="⚡ Pro Tips",
            value=(
                "• Be specific with your descriptions\n"
                "• Remix others' work to spark new ideas\n"
                "• Upload high-quality reference images\n"
                "• Use masks for precise editing areas\n"
                "• Experiment with style combinations"
            ),
            inline=False
        )
        
        embed.add_field(
            name="⏰ Usage Limits",
            value="3 images per 10 minutes per user (helps manage costs and server load)",
            inline=False
        )
        
        embed.set_footer(text="Powered by OpenAI GPT Image • Multi-turn editing enabled")
        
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