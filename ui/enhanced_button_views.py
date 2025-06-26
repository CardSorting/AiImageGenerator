"""
Enhanced Button Views with Persistent Session Integration
Database-backed button interactions that match user sessions and images
"""

import logging
import discord
import io
from typing import Optional, Tuple
from services.persistent_session_service import PersistentSessionService
from services.simplified_button_service import SimplifiedButtonService
from main import app

logger = logging.getLogger(__name__)

class EnhancedProductMockupButtonView(discord.ui.View):
    """Enhanced button view with persistent session integration"""
    
    def __init__(self, original_prompt: str, original_user_id: int, image_service, 
                 discord_service, rate_limiter, image_bytes: bytes, 
                 persistent_session_service: Optional[PersistentSessionService] = None):
        super().__init__(timeout=1800)  # 30 minutes timeout
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
        self.image_bytes = image_bytes
        self.persistent_session = persistent_session_service or PersistentSessionService()
        self.button_service = SimplifiedButtonService(image_service)
    
    async def _get_current_session_data(self, user_id: int, channel_id: int) -> Optional[Tuple[int, bytes, str]]:
        """
        Get current session data for button interactions
        
        Returns:
            Tuple of (image_id, image_bytes, prompt) or None
        """
        try:
            # First try to get from persistent session
            session_data = await self.persistent_session.get_current_image_for_mockup(user_id, channel_id)
            
            if session_data:
                logger.info(f"Retrieved session data from database for user {user_id}")
                return session_data
            
            # Fallback to original data if no session found - return None to indicate fallback needed
            logger.info(f"Using fallback session data for user {user_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting session data: {e}")
            return None
    
    async def _handle_mockup_button(self, interaction: discord.Interaction, product_type: str, product_name: str):
        """Enhanced mockup button handler with session integration"""
        start_time = discord.utils.utcnow()
        channel_id = interaction.channel_id or 0  # Fallback for None channel IDs
        
        try:
            # Check if user is the original requester
            if interaction.user.id != self.original_user_id:
                await interaction.response.send_message(
                    "⚠️ Only the user who generated this image can create product mockups.",
                    ephemeral=True
                )
                return
            
            # Log the interaction with Flask context
            with app.app_context():
                await self.persistent_session.log_user_interaction(
                    interaction.user.id,
                    channel_id,
                    'button_click',
                    f"Product mockup: {product_type}",
                    'processing'
                )
            
            # Check rate limits
            allowed, remaining = await self.rate_limiter.check_rate_limit(interaction.user.id)
            if not allowed:
                await interaction.response.send_message(
                    f"⏰ Rate limit exceeded. Please wait before generating more mockups.",
                    ephemeral=True
                )
                
                with app.app_context():
                    await self.persistent_session.log_user_interaction(
                        interaction.user.id,
                        channel_id,
                        'button_click',
                        f"Rate limited: {product_type}",
                        'rate_limited'
                    )
                return
            
            # Get current session data
            session_data = await self._get_current_session_data(interaction.user.id, channel_id)
            
            if session_data:
                # We have session data from database
                image_id, current_image_bytes, current_prompt = session_data
            else:
                # Fallback to original button data
                image_id = None
                current_image_bytes = self.image_bytes
                current_prompt = self.original_prompt
            
            if not current_image_bytes:
                await interaction.response.send_message(
                    "❌ Unable to retrieve image data for mockup generation.",
                    ephemeral=True
                )
                return
            
            # Send initial response
            await interaction.response.send_message(
                f"🎨 Creating {product_name} mockup from your image...",
                ephemeral=True
            )
            
            # Generate product mockup using the SOLID-compliant system
            mockup_result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=current_image_bytes,
                original_prompt=current_prompt,
                user_name=interaction.user.name,
                user_id=interaction.user.id,
                product_category=product_type
            )
            
            if mockup_result and mockup_result.get('success'):
                mockup_image_bytes = mockup_result.get('image_bytes')
                mockup_metadata = mockup_result.get('metadata', {})
                
                # Store mockup in database if we have the original image ID
                if image_id:
                    mockup_prompt = f"Product mockup: {product_type} using prompt: {current_prompt}"
                    mockup_id = await self.persistent_session.store_product_mockup(
                        image_id,
                        interaction.user.id,
                        product_type,
                        mockup_prompt,
                        mockup_image_bytes
                    )
                    
                    if mockup_id:
                        logger.info(f"Stored mockup {mockup_id} for user {interaction.user.id}")
                
                # Create Discord embed for the mockup
                embed = discord.Embed(
                    title=f"🎨 {product_name} Mockup Created",
                    description=f"Here's your custom {product_name.lower()} design!",
                    color=0x00ff00
                )
                
                # Add image from bytes
                image_file = discord.File(
                    fp=io.BytesIO(mockup_image_bytes),
                    filename=f"{product_type}_mockup.png"
                )
                embed.set_image(url=f"attachment://{product_type}_mockup.png")
                
                # Add metadata to embed
                if mockup_metadata:
                    embed.add_field(
                        name="📋 Details",
                        value=f"Product: {product_name}\nGenerated from: {current_prompt[:100]}...",
                        inline=False
                    )
                
                # Send the mockup
                await interaction.followup.send(
                    embed=embed,
                    file=image_file
                )
                
                # Increment rate limit
                await self.rate_limiter.increment_rate_limit(interaction.user.id)
                
                # Log successful interaction
                response_time = int((discord.utils.utcnow() - start_time).total_seconds() * 1000)
                await self.persistent_session.log_user_interaction(
                    interaction.user.id,
                    channel_id,
                    'button_click',
                    f"Successful mockup: {product_type}",
                    'success',
                    response_time
                )
                
            else:
                await interaction.followup.send(
                    f"❌ Failed to generate {product_name} mockup. Please try again.",
                    ephemeral=True
                )
                
                # Log failed interaction
                await self.persistent_session.log_user_interaction(
                    interaction.user.id,
                    channel_id,
                    'button_click',
                    f"Failed mockup: {product_type}",
                    'error',
                    error_message="Mockup generation failed"
                )
                
        except Exception as e:
            logger.error(f"Error in mockup button handler: {e}")
            
            try:
                await interaction.followup.send(
                    f"❌ An error occurred while generating the {product_name} mockup.",
                    ephemeral=True
                )
            except:
                pass
            
            # Log error
            await self.persistent_session.log_user_interaction(
                interaction.user.id,
                channel_id,
                'button_click',
                f"Error in mockup: {product_type}",
                'error',
                error_message=str(e)
            )
    
    # ═══ MOBILE-OPTIMIZED LAYOUT ═══
    # Row 0: Most Popular Products (2 primary buttons for prominence)
    @discord.ui.button(label="👕 T-Shirt", style=discord.ButtonStyle.primary, row=0)
    async def shirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "shirt", "T-Shirt")
    
    @discord.ui.button(label="🧥 Hoodie", style=discord.ButtonStyle.primary, row=0)
    async def hoodie_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "hoodie", "Hoodie")
    
    # Row 1: Secondary Apparel + Tech (2 buttons for balance)
    @discord.ui.button(label="👔 Sweatshirt", style=discord.ButtonStyle.secondary, row=1)
    async def sweatshirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "sweatshirt", "Sweatshirt")
    
    @discord.ui.button(label="📱 Phone Case", style=discord.ButtonStyle.secondary, row=1)
    async def phone_case_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "phone_case", "Phone Case")
    
    # Row 2: Accessories (2 buttons for consistency)
    @discord.ui.button(label="📔 Notebook", style=discord.ButtonStyle.secondary, row=2)
    async def notebook_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "notebook", "Notebook")
    
    @discord.ui.button(label="☕ Mug", style=discord.ButtonStyle.secondary, row=2)
    async def mug_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "mug", "Coffee Mug")
    
    # Row 3: Home & Professional (2 buttons)
    @discord.ui.button(label="📌 Pin", style=discord.ButtonStyle.secondary, row=3)
    async def pin_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "pinback_button", "Button Pin")
    
    @discord.ui.button(label="🏷️ Sticker", style=discord.ButtonStyle.secondary, row=3)
    async def sticker_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "sticker", "Sticker")
    
    # Row 4: Professional Products (2 buttons)
    @discord.ui.button(label="💼 Business Card", style=discord.ButtonStyle.secondary, row=4)
    async def business_card_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "business_card", "Business Card")
    
    @discord.ui.button(label="📸 Instant Film", style=discord.ButtonStyle.secondary, row=4)
    async def instant_film_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "instant_film", "Instant Film")
    
    # Row 4: Special Actions (2 buttons) - Combined with Professional Products  
    @discord.ui.button(label="🎴 Trading Card", style=discord.ButtonStyle.success, row=4)
    async def trading_card_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Generate a 9:16 aspect ratio image for Artist Trading Cards"""
        start_time = discord.utils.utcnow()
        channel_id = interaction.channel_id or 0  # Fallback for None channel IDs
        
        try:
            # Check if user is the original requester
            if interaction.user.id != self.original_user_id:
                await interaction.response.send_message(
                    "⚠️ Only the user who generated this image can create trading cards.",
                    ephemeral=True
                )
                return
            
            # Log the interaction
            await self.persistent_session.log_user_interaction(
                interaction.user.id,
                channel_id,
                'button_click',
                'Trading card generation',
                'processing'
            )
            
            # Check rate limits
            allowed, remaining = await self.rate_limiter.check_rate_limit(interaction.user.id)
            if not allowed:
                await interaction.response.send_message(
                    f"⏰ Rate limit exceeded. Please wait before generating more images.",
                    ephemeral=True
                )
                return
            
            await interaction.response.send_message(
                "🎴 Creating your Artist Trading Card...",
                ephemeral=True
            )
            
            # Generate 9:16 aspect ratio image
            image_bytes, metadata, is_edit = await self.image_service.generate_new_image(
                self.original_user_id,
                self.original_prompt,
                "9:16",
                interaction.user.name
            )
            
            if image_bytes:
                # Store the new image in the session
                session = await self.persistent_session.get_active_session(
                    interaction.user.id, 
                    channel_id
                )
                
                if session:
                    await self.persistent_session.store_generated_image(
                        interaction.user.id,
                        interaction.user.name,
                        session['session_key'],
                        self.original_prompt,
                        image_bytes,
                        "9:16",
                        metadata
                    )
                
                # Create embed for the trading card
                embed = discord.Embed(
                    title="🎴 Artist Trading Card Created",
                    description="Your custom Artist Trading Card design is ready!",
                    color=0x00ff00
                )
                
                image_file = discord.File(
                    fp=io.BytesIO(image_bytes),
                    filename="trading_card.png"
                )
                embed.set_image(url="attachment://trading_card.png")
                
                await interaction.followup.send(
                    embed=embed,
                    file=image_file
                )
                
                # Increment rate limit
                await self.rate_limiter.increment_rate_limit(interaction.user.id)
                
                # Log successful interaction
                response_time = int((discord.utils.utcnow() - start_time).total_seconds() * 1000)
                await self.persistent_session.log_user_interaction(
                    interaction.user.id,
                    channel_id,
                    'button_click',
                    'Successful trading card generation',
                    'success',
                    response_time
                )
                
            else:
                await interaction.followup.send(
                    "❌ Failed to generate Artist Trading Card. Please try again.",
                    ephemeral=True
                )
                
        except Exception as e:
            logger.error(f"Error in trading card button: {e}")
            
            try:
                await interaction.followup.send(
                    "❌ An error occurred while generating the trading card.",
                    ephemeral=True
                )
            except:
                pass
    
    @discord.ui.button(label="❌ Cancel", style=discord.ButtonStyle.danger, row=3)
    async def cancel_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Cancel the mockup generation"""
        channel_id = interaction.channel_id or 0  # Fallback for None channel IDs
        try:
            # Check if user is the original requester
            if interaction.user.id != self.original_user_id:
                await interaction.response.send_message(
                    "⚠️ Only the user who generated this image can cancel.",
                    ephemeral=True
                )
                return
            
            await interaction.response.send_message(
                "✅ Mockup generation cancelled.",
                ephemeral=True
            )
            
            # Log the cancellation
            await self.persistent_session.log_user_interaction(
                interaction.user.id,
                channel_id,
                'button_click',
                'Mockup generation cancelled',
                'cancelled'
            )
            
            # Disable the view
            for item in self.children:
                item.disabled = True
            
            # Try to edit the original message to disable buttons
            try:
                await interaction.edit_original_response(view=self)
            except:
                pass
                
        except Exception as e:
            logger.error(f"Error in cancel button: {e}")


class ImageEditButtonView(discord.ui.View):
    """Enhanced view for image editing actions with session integration"""
    
    def __init__(self, persistent_session_service: Optional[PersistentSessionService] = None, timeout=180):
        super().__init__(timeout=timeout)
        self.persistent_session = persistent_session_service or PersistentSessionService()
    
    @discord.ui.button(label="✏️ Edit Image", style=discord.ButtonStyle.primary)
    async def edit_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Enhanced edit button with session tracking"""
        channel_id = interaction.channel_id or 0  # Fallback for None channel IDs
        try:
            # Log the interaction
            await self.persistent_session.log_user_interaction(
                interaction.user.id,
                channel_id,
                'button_click',
                'Edit image button clicked',
                'processing'
            )
            
            await interaction.response.send_message(
                "✏️ To edit an image, use the `/edit` command with your image attachment and editing instructions.",
                ephemeral=True
            )
            
        except Exception as e:
            logger.error(f"Error in edit button: {e}")
            await interaction.response.send_message(
                "❌ An error occurred.",
                ephemeral=True
            )