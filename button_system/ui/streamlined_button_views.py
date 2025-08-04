"""
Streamlined Button Views
Clean Discord UI components with proper separation of concerns
"""

import logging
import discord
import io
from typing import Optional
from ..services.button_operation_manager import ButtonOperationManager
from ..services.collision_prevention_service import CollisionPreventionService

logger = logging.getLogger(__name__)

class StreamlinedProductMockupButtonView(discord.ui.View):
    """Streamlined button view with collision prevention and clean architecture"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service, image_bytes: bytes):
        super().__init__(timeout=1800)  # 30 minutes timeout
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_bytes = image_bytes
        
        # Initialize button system services
        self.operation_manager = ButtonOperationManager(image_service)
        self.collision_prevention = CollisionPreventionService()
    
    async def _handle_button_click(self, interaction: discord.Interaction, 
                                 product_type: str, product_name: str):
        """Centralized button click handler with collision prevention"""
        try:
            # Verify user permissions
            if interaction.user.id != self.original_user_id:
                await interaction.response.send_message(
                    "⚠️ Only the user who generated this image can create product mockups.",
                    ephemeral=True
                )
                return
            
            # Check if operation is allowed (collision prevention)
            permission_check = self.operation_manager.is_operation_allowed(
                interaction.user.id, product_type
            )
            
            if not permission_check['allowed']:
                await interaction.response.send_message(
                    f"⏳ {permission_check['message']}",
                    ephemeral=True
                )
                return
            
            # Send initial response
            await interaction.response.send_message(
                f"🎨 Creating {product_name} mockup from your image...",
                ephemeral=True
            )
            
            # Execute button operation
            result = await self.operation_manager.execute_button_operation(
                user_id=interaction.user.id,
                username=interaction.user.name,
                product_type=product_type,
                product_name=product_name,
                original_prompt=self.original_prompt,
                image_bytes=self.image_bytes
            )
            
            if result.get('success'):
                # Create successful response
                embed = discord.Embed(
                    title=f"🎨 {product_name} Mockup Created",
                    description=f"Here's your custom {product_name.lower()} design!",
                    color=0x00ff00
                )
                
                # Add image if available
                mockup_image_bytes = result.get('image_bytes')
                if mockup_image_bytes:
                    image_file = discord.File(
                        fp=io.BytesIO(mockup_image_bytes),
                        filename=f"{product_type}_mockup.png"
                    )
                    embed.set_image(url=f"attachment://{product_type}_mockup.png")
                    
                    # Add details
                    embed.add_field(
                        name="📋 Details",
                        value=f"Product: {product_name}\nBased on: {self.original_prompt[:100]}...",
                        inline=False
                    )
                    
                    await interaction.followup.send(embed=embed, file=image_file)
                else:
                    await interaction.followup.send(
                        f"✅ {product_name} mockup created successfully!",
                        ephemeral=True
                    )
            else:
                # Handle failure
                error_message = result.get('message', 'Unknown error occurred')
                await interaction.followup.send(
                    f"❌ Failed to generate {product_name} mockup: {error_message}",
                    ephemeral=True
                )
                
        except Exception as e:
            logger.error(f"Error in streamlined button handler: {e}")
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message(
                        f"❌ Error creating {product_name} mockup. Please try again.",
                        ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f"❌ Error creating {product_name} mockup. Please try again.",
                        ephemeral=True
                    )
            except:
                pass

    # Row 0: Core Products (2 buttons)
    @discord.ui.button(label="👕 T-Shirt", style=discord.ButtonStyle.primary, row=0)
    async def shirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "shirt", "T-Shirt Product")

    @discord.ui.button(label="🏷️ Sticker", style=discord.ButtonStyle.primary, row=0)
    async def sticker_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "sticker", "Sticker Product")

    # Row 1: Gaming & Specialty (2 buttons)
    @discord.ui.button(label="🎲 Playmat", style=discord.ButtonStyle.secondary, row=1)
    async def playmat_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "playmat", "Gaming Playmat")

    @discord.ui.button(label="🎨 Trading Card", style=discord.ButtonStyle.success, row=1)
    async def trading_card_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Generate Artist Trading Card product"""
        await self._handle_button_click(interaction, "atc", "Artist Trading Card")

