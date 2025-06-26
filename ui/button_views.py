import discord
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class StyleButtonView(discord.ui.View):
    """View with style transformation buttons for generated images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, image_service, discord_service, rate_limiter):
        super().__init__(timeout=1800)  # 30 minutes timeout
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
    
    @discord.ui.button(label="🎨 Pop Art", style=discord.ButtonStyle.secondary, row=0)
    async def pop_art_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "pop_art", "Pop Art")
    
    @discord.ui.button(label="🏛️ Classical", style=discord.ButtonStyle.secondary, row=0)
    async def classical_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "classical", "Classical")
    
    @discord.ui.button(label="🚀 Sci-Fi", style=discord.ButtonStyle.secondary, row=0)
    async def scifi_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "sci_fi", "Sci-Fi")
    
    @discord.ui.button(label="🎮 Pixel", style=discord.ButtonStyle.secondary, row=1)
    async def pixel_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "pixel", "Pixel Art")
    
    @discord.ui.button(label="🌸 Anime", style=discord.ButtonStyle.secondary, row=1)
    async def anime_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "anime", "Anime")
    
    @discord.ui.button(label="😄 Cartoon", style=discord.ButtonStyle.secondary, row=1)
    async def cartoon_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_style_button(interaction, "cartoon", "Cartoon")
    
    @discord.ui.button(label="📱 Tall", style=discord.ButtonStyle.secondary, row=1)
    async def tall_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_aspect_ratio_button(interaction, "9:16", "Tall (9:16)")
    
    @discord.ui.button(label="✨ Remix", style=discord.ButtonStyle.primary, row=2)
    async def remix_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Allow any user to remix this image with their own prompt"""
        await self._handle_remix_button(interaction)
    
    async def _handle_style_button(self, interaction: discord.Interaction, style: str, style_name: str):
        """Handle style transformation button clicks"""
        # Check rate limiting for the user clicking the button
        if not self.rate_limiter.check_rate_limit(interaction.user.id):
            cooldown_time = self.rate_limiter.get_cooldown_time(interaction.user.id)
            embed = self.discord_service.create_error_embed(
                f"Please wait {cooldown_time:.0f} seconds before creating another image.",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        await interaction.response.defer()
        
        try:
            # Apply style transformation
            image_bytes, metadata, _ = await self.image_service.apply_style_transformation(
                interaction.user.id, self.original_prompt, style, None
            )
            
            if not image_bytes:
                embed = self.discord_service.create_error_embed(
                    f"Failed to apply {style_name} style. Please try again in a moment."
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Create new Discord file and embed
            from io import BytesIO
            file = discord.File(fp=BytesIO(image_bytes), filename=f"{style}_styled_image.png")
            
            embed = self.discord_service.create_style_applied_embed(
                self.original_prompt, style_name, interaction.user
            )
            
            # Create new view for additional transformations
            new_view = StyleButtonView(
                self.original_prompt, self.original_user_id, 
                self.image_service, self.discord_service, self.rate_limiter
            )
            
            await interaction.followup.send(embed=embed, file=file, view=new_view)
            
            # Update rate limiter
            self.rate_limiter.record_usage(interaction.user.id)
            
            logger.info(f"Applied {style_name} style transformation for user {interaction.user.name}")
            
        except Exception as e:
            logger.error(f"Error applying {style_name} style: {e}")
            embed = self.discord_service.create_error_embed(
                f"An error occurred while applying {style_name} style."
            )
            await interaction.followup.send(embed=embed)
    
    async def _handle_aspect_ratio_button(self, interaction: discord.Interaction, aspect_ratio: str, aspect_name: str):
        """Handle aspect ratio transformation button clicks"""
        # Check rate limiting for the user clicking the button
        if not self.rate_limiter.check_rate_limit(interaction.user.id):
            cooldown_time = self.rate_limiter.get_cooldown_time(interaction.user.id)
            embed = self.discord_service.create_error_embed(
                f"Please wait {cooldown_time:.0f} seconds before creating another image.",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        await interaction.response.defer()
        
        try:
            # Apply aspect ratio transformation by regenerating with specific aspect ratio
            image_bytes, metadata, _ = await self.image_service.create_new_image_with_aspect_ratio(
                interaction.user.id, interaction.channel_id, self.original_prompt, aspect_ratio, interaction.user.display_name
            )
            
            if not image_bytes:
                embed = self.discord_service.create_error_embed(
                    f"Failed to create {aspect_name} version. Please try again in a moment."
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Create new Discord file and embed
            from io import BytesIO
            file = discord.File(fp=BytesIO(image_bytes), filename=f"{aspect_ratio.replace(':', 'x')}_image.png")
            
            embed = self.discord_service.create_aspect_ratio_embed(
                self.original_prompt, aspect_name, interaction.user
            )
            
            # Create new view for additional transformations
            new_view = StyleButtonView(
                self.original_prompt, self.original_user_id, 
                self.image_service, self.discord_service, self.rate_limiter
            )
            
            await interaction.followup.send(embed=embed, file=file, view=new_view)
            
            # Update rate limiter
            self.rate_limiter.record_usage(interaction.user.id)
            
            logger.info(f"Applied {aspect_name} aspect ratio transformation for user {interaction.user.name}")
            
        except Exception as e:
            logger.error(f"Error applying {aspect_name} aspect ratio: {e}")
            embed = self.discord_service.create_error_embed(
                f"An error occurred while creating {aspect_name} version."
            )
            await interaction.followup.send(embed=embed)

    async def _handle_remix_button(self, interaction: discord.Interaction):
        """Handle remix button for custom prompts"""
        modal = RemixModal(
            self.original_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter
        )
        await interaction.response.send_modal(modal)


class RemixModal(discord.ui.Modal, title="Remix This Image"):
    """Modal for users to enter custom remix prompts"""
    
    def __init__(self, original_prompt: str, original_user_id: int, image_service, discord_service, rate_limiter):
        super().__init__()
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
    
    remix_prompt = discord.ui.TextInput(
        label="Describe your remix idea",
        placeholder=f"How would you like to modify this image?",
        style=discord.TextStyle.paragraph,
        max_length=800,
        required=True
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        """Handle remix prompt submission"""
        # Check rate limiting
        if not self.rate_limiter.check_rate_limit(interaction.user.id):
            cooldown_time = self.rate_limiter.get_cooldown_time(interaction.user.id)
            embed = self.discord_service.create_error_embed(
                f"Please wait {cooldown_time:.0f} seconds before creating another image.",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # Validate prompt
        prompt = self.remix_prompt.value.strip()
        if len(prompt) < 3:
            embed = self.discord_service.create_error_embed(
                "Please provide a more detailed description (at least 3 characters).",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        await interaction.response.defer()
        
        try:
            # Create remix prompt combining original and user input
            remix_full_prompt = f"Create a variation of this concept: {self.original_prompt}. {prompt}"
            
            # Generate remix image
            image_bytes, metadata, _ = await self.image_service.create_new_image(
                interaction.user.id, interaction.channel_id, remix_full_prompt
            )
            
            if not image_bytes:
                embed = self.discord_service.create_error_embed(
                    "Failed to create your remix. Please try again in a moment."
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Create Discord file and embed
            from io import BytesIO
            file = discord.File(fp=BytesIO(image_bytes), filename="remixed_image.png")
            
            embed = self.discord_service.create_remix_embed(
                self.original_prompt, prompt, interaction.user, self.original_user_id
            )
            
            # Create new view for the remixed image
            new_view = StyleButtonView(
                remix_full_prompt, interaction.user.id,
                self.image_service, self.discord_service, self.rate_limiter
            )
            
            await interaction.followup.send(embed=embed, file=file, view=new_view)
            
            # Update rate limiter
            self.rate_limiter.record_usage(interaction.user.id)
            
            logger.info(f"Created remix for user {interaction.user.name}")
            
        except Exception as e:
            logger.error(f"Error creating remix: {e}")
            embed = self.discord_service.create_error_embed(
                "An error occurred while creating your remix."
            )
            await interaction.followup.send(embed=embed)


class ImageEditButtonView(discord.ui.View):
    """View for images edited via /edit command"""
    
    def __init__(self, edit_prompt: str, original_user_id: int, image_service, discord_service, rate_limiter):
        super().__init__(timeout=1800)  # 30 minutes timeout
        self.edit_prompt = edit_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
    
    @discord.ui.button(label="✨ Remix", style=discord.ButtonStyle.primary, row=0)
    async def remix_edit_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Allow any user to remix this edited image"""
        modal = RemixModal(
            self.edit_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter
        )
        await interaction.response.send_modal(modal)