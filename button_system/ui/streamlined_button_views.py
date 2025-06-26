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

    # Row 0: Popular Products (2 buttons)
    @discord.ui.button(label="👕 T-Shirt", style=discord.ButtonStyle.primary, row=0)
    async def shirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "shirt", "T-Shirt Product")

    @discord.ui.button(label="🧥 Hoodie", style=discord.ButtonStyle.primary, row=0)
    async def hoodie_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "hoodie", "Hoodie Product")

    # Row 1: Secondary Apparel & Tech (2 buttons)
    @discord.ui.button(label="👤 Sweatshirt", style=discord.ButtonStyle.secondary, row=1)
    async def sweatshirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "sweatshirt", "Sweatshirt Product")

    @discord.ui.button(label="📱 Phone Case", style=discord.ButtonStyle.secondary, row=1)
    async def phone_case_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "phone_case", "Phone Case")

    # Row 2: Accessories (2 buttons)
    @discord.ui.button(label="📓 Notebook", style=discord.ButtonStyle.secondary, row=2)
    async def notebook_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "notebook", "Notebook Product")

    @discord.ui.button(label="☕ Mug", style=discord.ButtonStyle.secondary, row=2)
    async def mug_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "mug", "Coffee Mug")

    # Row 3: Home & Professional (3 buttons)
    @discord.ui.button(label="📌 Pin", style=discord.ButtonStyle.secondary, row=3)
    async def pin_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "pinback_button", "Button Pin")

    @discord.ui.button(label="🏷️ Sticker", style=discord.ButtonStyle.secondary, row=3)
    async def sticker_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "sticker", "Sticker Product")

    @discord.ui.button(label="💼 Business Card", style=discord.ButtonStyle.secondary, row=3)
    async def business_card_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "business_card", "Business Card")

    # Row 4: Special Actions (3 buttons)
    @discord.ui.button(label="📸 Instant Film", style=discord.ButtonStyle.secondary, row=4)
    async def instant_film_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_button_click(interaction, "instant_film", "Instant Film")
        
    @discord.ui.button(label="🎴 Trading Card", style=discord.ButtonStyle.success, row=4)
    async def trading_card_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Generate a 9:16 aspect ratio image for Artist Trading Cards"""
        try:
            if interaction.user.id != self.original_user_id:
                await interaction.response.send_message(
                    "⚠️ Only the user who generated this image can create trading cards.",
                    ephemeral=True
                )
                return
                
            await interaction.response.send_message(
                "🎴 Creating Artist Trading Card (9:16 aspect ratio)...",
                ephemeral=True
            )
            
            # Use tall aspect ratio for trading cards
            result = await self.operation_manager.execute_button_operation(
                user_id=interaction.user.id,
                username=interaction.user.name,
                product_type="atc",
                product_name="Artist Trading Card",
                original_prompt=self.original_prompt,
                image_bytes=self.image_bytes
            )
            
            if result.get('success'):
                embed = discord.Embed(
                    title="🎴 Artist Trading Card Created",
                    description="Perfect 9:16 aspect ratio for trading card collections!",
                    color=0x00ff00
                )
                
                mockup_image_bytes = result.get('image_bytes')
                if mockup_image_bytes:
                    image_file = discord.File(
                        fp=io.BytesIO(mockup_image_bytes),
                        filename="trading_card.png"
                    )
                    embed.set_image(url="attachment://trading_card.png")
                    await interaction.followup.send(embed=embed, file=image_file)
                else:
                    await interaction.followup.send(
                        "✅ Artist Trading Card created successfully!",
                        ephemeral=True
                    )
            else:
                await interaction.followup.send(
                    f"❌ Failed to create trading card: {result.get('message', 'Unknown error')}",
                    ephemeral=True
                )
                
        except Exception as e:
            logger.error(f"Error in trading card button: {e}")
            try:
                await interaction.followup.send(
                    "❌ Error creating trading card. Please try again.",
                    ephemeral=True
                )
            except:
                pass

    @discord.ui.button(label="❌ Cancel", style=discord.ButtonStyle.danger, row=4)
    async def cancel_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Cancel the mockup generation"""
        try:
            await interaction.response.send_message(
                "Operation cancelled. You can generate mockups anytime!",
                ephemeral=True
            )
            
            # Disable all buttons
            for child in self.children:
                if hasattr(child, 'disabled'):
                    child.disabled = True
            
            await interaction.edit_original_response(view=self)
            
        except Exception as e:
            logger.error(f"Error in cancel button: {e}")