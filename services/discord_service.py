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
            title="🎨 New Image Created",
            description=f"**Your Request:** {prompt}",
            color=0x00ff00
        )
        
        embed.add_field(
            name="💡 What's Next?",
            value="Use `/image` again to edit this image, or `/new` to start fresh",
            inline=False
        )
        
        embed.set_image(url="attachment://generated_image.png")
        embed.set_footer(text=f"Created by {user.display_name} • Generation #1")
        
        return embed
    
    @staticmethod
    def create_edited_image_embed(edit_instruction: str, metadata: Dict, user: discord.User) -> discord.Embed:
        """Create embed for edited image"""
        embed = discord.Embed(
            title="✏️ Image Edited",
            description=f"**Edit Applied:** {edit_instruction}",
            color=0x9932cc
        )
        
        if metadata.get('has_mask'):
            embed.add_field(
                name="🎭 Technique",
                value="Inpainting with mask",
                inline=True
            )
        
        if metadata.get('reference_count', 0) > 0:
            embed.add_field(
                name="📎 References",
                value=f"{metadata['reference_count']} image(s) used",
                inline=True
            )
        
        embed.add_field(
            name="💡 Remix Available",
            value="Anyone can remix this with the button below",
            inline=False
        )
        
        embed.set_image(url="attachment://edited_image.png")
        embed.set_footer(text=f"Edited by {user.display_name} • Click remix to create your variation")
        
        return embed
    
    @staticmethod
    def create_style_applied_embed(original_prompt: str, style_name: str, user: discord.User) -> discord.Embed:
        """Create embed for style-transformed image"""
        embed = discord.Embed(
            title=f"✨ {style_name} Style Applied",
            description=f"**Original:** {original_prompt}\n**Style:** {style_name}",
            color=0xff6b35
        )
        
        embed.add_field(
            name="🎨 Style Info",
            value=f"Applied {style_name.lower()} artistic transformation",
            inline=True
        )
        
        embed.add_field(
            name="💡 Keep Exploring",
            value="Try other styles or remix with your own ideas",
            inline=True
        )
        
        embed.set_image(url=f"attachment://{style_name.lower().replace(' ', '_')}_styled_image.png")
        embed.set_footer(text=f"Styled by {user.display_name} • All buttons remain active")
        
        return embed
    
    @staticmethod
    def create_remix_embed(original_prompt: str, remix_instruction: str, user: discord.User, original_user_id: int) -> discord.Embed:
        """Create embed for remixed image"""
        embed = discord.Embed(
            title="🔄 Image Remixed",
            description=f"**Original Concept:** {original_prompt}\n**Remix:** {remix_instruction}",
            color=0x00ced1
        )
        
        embed.add_field(
            name="🎭 Collaboration",
            value=f"Remixed by {user.display_name}",
            inline=True
        )
        
        embed.add_field(
            name="💡 Chain Reactions",
            value="This remix can also be remixed by others",
            inline=True
        )
        
        embed.set_image(url="attachment://remixed_image.png")
        embed.set_footer(text=f"Community remix by {user.display_name} • Keep the creativity flowing")
        
        return embed
    
    @staticmethod
    def create_session_status_embed(session_info: Optional[Dict], remaining_uses: int, cooldown_time: float) -> discord.Embed:
        """Create embed showing user's current status"""
        embed = discord.Embed(
            title="📊 Your Image Studio Status",
            color=0x00ff00 if remaining_uses > 0 else 0xff9900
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
                "`/image <description>` - Create new image or edit current one\n"
                "`/new <description>` - Start fresh with a new image\n"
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
                "• Use `/new` to start completely fresh\n"
                "• Each operation counts towards your usage limit"
            ),
            inline=False
        )
        
        embed.add_field(
            name="✏️ Community Features",
            value=(
                "**Quick Styles:** Pop Art, Classical, Sci-Fi, Pixel, Anime, Cartoon\n"
                "**Remix Any Image:** Click ✨ Remix to create your variation\n"
                "**Upload Editing:** `/edit` with your own images and masks\n"
                "**Collaborative:** Build on each other's creative work"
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