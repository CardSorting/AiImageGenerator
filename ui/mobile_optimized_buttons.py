import discord
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class MobileOptimizedButtonView(discord.ui.View):
    """Mobile-optimized button view with strategic grouping and visual hierarchy"""
    
    def __init__(self, original_prompt: str, original_user_id: int, image_service, discord_service, rate_limiter, image_bytes: bytes):
        super().__init__(timeout=1800)  # 30 minutes timeout
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
        self.image_bytes = image_bytes
    
    # Row 0: CORE PRODUCTS - Most Popular Items (2 buttons for mobile readability)
    @discord.ui.button(label="👕 T-Shirt • Popular", style=discord.ButtonStyle.primary, row=0)
    async def shirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "shirt", "T-Shirt")
    
    @discord.ui.button(label="🏷️ Sticker • Popular", style=discord.ButtonStyle.primary, row=0)
    async def sticker_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "sticker", "Sticker Pack")
    
    # Row 1: GAMING & SPECIALTY (2 buttons)
    @discord.ui.button(label="🎲 Playmat • Gaming", style=discord.ButtonStyle.secondary, row=1)
    async def playmat_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "playmat", "Gaming Playmat")
    
    @discord.ui.button(label="🎨 Trading Card • Collectible", style=discord.ButtonStyle.success, row=1)
    async def atc_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "atc", "Artist Trading Card")
    
    # Row 2: SPECIAL ACTIONS
    @discord.ui.button(label="✨ Remix Art • Creative", style=discord.ButtonStyle.danger, row=2)
    async def remix_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Allow any user to remix this image with their own prompt"""
        await self._handle_remix_button(interaction)

    async def _handle_mockup_button(self, interaction: discord.Interaction, product_category: str, mockup_name: str):
        """Handle product mockup button clicks with mobile-optimized status updates"""
        # Check rate limiting for the user clicking the button
        if not self.rate_limiter.check_rate_limit(interaction.user.id):
            cooldown_time = self.rate_limiter.get_cooldown_time(interaction.user.id)
            embed = self.discord_service.create_error_embed(
                f"Please wait {cooldown_time:.0f} seconds before creating another image.",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # Mobile-optimized status update - more compact
        embed = discord.Embed(
            title=f"🎨 Creating {mockup_name}",
            description=f"⏳ Generating product mockup (15-30s)\n📦 Category: {self._get_category_description(product_category)}",
            color=0x7289da
        )
        embed.set_footer(text="FLUX.1 Kontext AI • DreamBeesArt.com")
        await interaction.response.send_message(embed=embed)
        
        try:
            # Generate product mockup using the existing service
            mockups = await self.image_service.generate_product_mockups(
                self.image_bytes, self.original_prompt, 
                interaction.user.display_name, interaction.user.id, 
                product_category
            )
            
            if not mockups:
                embed = self.discord_service.create_error_embed(
                    f"Failed to create {mockup_name}. Please try again in a moment."
                )
                await interaction.edit_original_response(embed=embed)
                return
            
            # Use the first mockup generated for this category
            mockup = mockups[0]
            mockup_image_bytes = mockup.get('image_bytes')
            
            if not mockup_image_bytes:
                embed = self.discord_service.create_error_embed(
                    f"Failed to generate {mockup_name} image data."
                )
                await interaction.edit_original_response(embed=embed)
                return
            
            # Mobile-optimized status update - compact
            embed = discord.Embed(
                title=f"✅ {mockup_name} Created",
                description="🛒 Creating WooCommerce product...",
                color=0x57f287
            )
            await interaction.edit_original_response(embed=embed)
            
            # Trigger WooCommerce product creation for this category
            product_result = await self._create_woocommerce_product_for_category(
                product_category, mockup_image_bytes, interaction.user
            )
            
            # Create new Discord file and embed
            from io import BytesIO
            file = discord.File(fp=BytesIO(mockup_image_bytes), filename=f"{product_category}_mockup.png")
            
            # Mobile-optimized final embed - more compact layout
            embed = discord.Embed(
                title=f"✅ {mockup_name} Ready",
                description=f"Professional mockup created!\n🛒 Product {'created' if product_result else 'queued'} • {self._get_category_description(product_category)}",
                color=0x00ff00
            )
            embed.set_footer(text="FLUX.1 Kontext AI • DreamBeesArt.com")
            embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
            
            # Create new mobile-optimized view for additional mockups
            new_view = MobileOptimizedButtonView(
                self.original_prompt, self.original_user_id, 
                self.image_service, self.discord_service, self.rate_limiter, self.image_bytes
            )
            
            await interaction.followup.send(embed=embed, file=file, view=new_view)
            
            # Update rate limiter
            self.rate_limiter.record_usage(interaction.user.id)
            
            logger.info(f"Generated {mockup_name} mockup and triggered WooCommerce sync for user {interaction.user.name}")
            
        except Exception as e:
            logger.error(f"Error generating {mockup_name} mockup: {e}")
            embed = self.discord_service.create_error_embed(
                f"An error occurred while creating {mockup_name}."
            )
            await interaction.followup.send(embed=embed)
    
    def _get_category_description(self, product_category: str) -> str:
        """Get compact mobile-friendly category description for core products"""
        category_map = {
            "shirt": "Apparel",
            "sticker": "Collectible",
            "playmat": "Gaming",
            "atc": "Trading Card"
        }
        return category_map.get(product_category, "Custom")
    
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
            
            # Create new mobile-optimized view for additional transformations
            new_view = MobileOptimizedButtonView(
                self.original_prompt, self.original_user_id, 
                self.image_service, self.discord_service, self.rate_limiter, self.image_bytes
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
        from ui.button_views import RemixModal  # Import to avoid circular imports
        modal = RemixModal(
            self.original_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter
        )
        await interaction.response.send_modal(modal)
    
    async def _create_woocommerce_product_for_category(self, product_category: str, mockup_image_bytes: bytes, user):
        """
        Create WooCommerce product for specific category using SOLID-compliant architecture
        
        Args:
            product_category: Product category (shirt, hoodie, phone_case, etc.)
            mockup_image_bytes: Generated mockup image bytes
            user: Discord user object
        """
        try:
            # Queue product creation using category-specific factory
            if hasattr(self.image_service, 'woocommerce_service') and self.image_service.woocommerce_service:
                await self.image_service.queue_category_product_sync(
                    image_bytes=mockup_image_bytes,
                    prompt=self.original_prompt,
                    user_name=user.display_name,
                    user_id=user.id,
                    product_category=product_category
                )
                logger.info(f"Queued {product_category} product creation for user {user.display_name}")
            else:
                REDACTED_SECRET"WooCommerce service not available for product creation")
                
        except Exception as e:
            logger.error(f"Error creating {product_category} WooCommerce product: {e}")
            # Don't fail the mockup generation if WooCommerce sync fails


# Alternative: Compact Mobile View for Tight Spaces
class CompactMobileView(discord.ui.View):
    """Ultra-compact mobile view with only essential buttons"""
    
    def __init__(self, original_prompt: str, original_user_id: int, image_service, discord_service, rate_limiter, image_bytes: bytes):
        super().__init__(timeout=1800)
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
        self.image_bytes = image_bytes
    
    # Row 0: Essential Popular Items Only
    @discord.ui.button(label="👕 Shirt", style=discord.ButtonStyle.primary, row=0)
    async def shirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "shirt", "T-Shirt")
    
    @discord.ui.button(label="🧥 Hoodie", style=discord.ButtonStyle.primary, row=0)
    async def hoodie_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "hoodie", "Hoodie")
    
    @discord.ui.button(label="📱 Case", style=discord.ButtonStyle.secondary, row=0)
    async def phone_case_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "phone_case", "Phone Case")
    
    # Row 1: More Options Button + Special Actions
    @discord.ui.button(label="➕ More Products", style=discord.ButtonStyle.secondary, row=1)
    async def more_products_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Switch to full mobile view
        full_view = MobileOptimizedButtonView(
            self.original_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter, self.image_bytes
        )
        
        embed = discord.Embed(
            title="📦 All Product Options",
            description="Choose from all available product mockups below:",
            color=0x7289da
        )
        await interaction.response.edit_message(embed=embed, view=full_view)
    
    @discord.ui.button(label="🎨 Trading Card", style=discord.ButtonStyle.success, row=1)
    async def tall_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_aspect_ratio_button(interaction, "9:16", "Trading Card")
    
    @discord.ui.button(label="✨ Remix", style=discord.ButtonStyle.danger, row=1)
    async def remix_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        from ui.button_views import RemixModal
        modal = RemixModal(
            self.original_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter
        )
        await interaction.response.send_modal(modal)
    
    async def _handle_mockup_button(self, interaction: discord.Interaction, product_category: str, mockup_name: str):
        # Simplified version - delegate to full mobile view for actual processing
        full_view = MobileOptimizedButtonView(
            self.original_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter, self.image_bytes
        )
        await full_view._handle_mockup_button(interaction, product_category, mockup_name)
    
    async def _handle_aspect_ratio_button(self, interaction: discord.Interaction, aspect_ratio: str, aspect_name: str):
        # Simplified version - delegate to full mobile view for actual processing
        full_view = MobileOptimizedButtonView(
            self.original_prompt, self.original_user_id,
            self.image_service, self.discord_service, self.rate_limiter, self.image_bytes
        )
        await full_view._handle_aspect_ratio_button(interaction, aspect_ratio, aspect_name)