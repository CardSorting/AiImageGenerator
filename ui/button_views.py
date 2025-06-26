import discord
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class ProductMockupButtonView(discord.ui.View):
    """Enhanced view with hierarchical product mockup category buttons"""
    
    def __init__(self, original_prompt: str, original_user_id: int, image_service, discord_service, rate_limiter, image_bytes: bytes):
        super().__init__(timeout=1800)  # 30 minutes timeout
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.discord_service = discord_service
        self.rate_limiter = rate_limiter
        self.image_bytes = image_bytes
    
    # ============ POPULAR APPAREL ============
    # Row 0: Most Popular Wearables (Blue Primary Buttons)
    @discord.ui.button(label="👕 T-Shirt", style=discord.ButtonStyle.primary, row=0)
    async def shirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "shirt", "T-Shirt")
    
    @discord.ui.button(label="🧥 Hoodie", style=discord.ButtonStyle.primary, row=0)
    async def hoodie_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "hoodie", "Hoodie")
    
    @discord.ui.button(label="👔 Sweatshirt", style=discord.ButtonStyle.primary, row=0)
    async def sweatshirt_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "sweatshirt", "Sweatshirt")
    
    # ============ ACCESSORIES & TECH ============
    # Row 1: Popular Accessories (Gray Secondary Buttons)
    @discord.ui.button(label="📱 Phone Case", style=discord.ButtonStyle.secondary, row=1)
    async def phone_case_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "phone_case", "Phone Case")
    
    @discord.ui.button(label="📌 Pin Button", style=discord.ButtonStyle.secondary, row=1)
    async def pin_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "pinback_button", "Pin Button")
    
    @discord.ui.button(label="🏷️ Sticker Pack", style=discord.ButtonStyle.secondary, row=1)
    async def sticker_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "sticker", "Sticker Pack")
    
    # ============ HOME & PROFESSIONAL ============
    # Row 2: Home/Office & Professional Items (Gray Secondary Buttons)
    @discord.ui.button(label="📓 Notebook", style=discord.ButtonStyle.secondary, row=2)
    async def notebook_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "notebook", "Notebook")
    
    @discord.ui.button(label="☕ Coffee Mug", style=discord.ButtonStyle.secondary, row=2)
    async def mug_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "mug", "Coffee Mug")
    
    @discord.ui.button(label="💼 Business Card", style=discord.ButtonStyle.secondary, row=2)
    async def business_card_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "business_card", "Business Card")
    
    @discord.ui.button(label="📸 Instant Print", style=discord.ButtonStyle.secondary, row=2)
    async def instant_film_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_mockup_button(interaction, "instant_film", "Instant Print")
    
    # ============ SPECIAL ACTIONS ============
    # Row 3: Special Actions (Distinct Colors for Different Functions)
    @discord.ui.button(label="🎨 Trading Card", style=discord.ButtonStyle.success, row=3)
    async def tall_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_aspect_ratio_button(interaction, "9:16", "Trading Card")
    
    @discord.ui.button(label="✨ Remix Art", style=discord.ButtonStyle.danger, row=3)
    async def remix_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Allow any user to remix this image with their own prompt"""
        await self._handle_remix_button(interaction)
    
    async def _handle_mockup_button(self, interaction: discord.Interaction, product_category: str, mockup_name: str):
        """Handle product mockup button clicks with enhanced status updates"""
        # Check rate limiting for the user clicking the button
        if not self.rate_limiter.check_rate_limit(interaction.user.id):
            cooldown_time = self.rate_limiter.get_cooldown_time(interaction.user.id)
            embed = self.discord_service.create_error_embed(
                f"Please wait {cooldown_time:.0f} seconds before creating another image.",
                is_user_error=True
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # Send initial status update with category context
        embed = discord.Embed(
            title=f"🎨 Creating {mockup_name}",
            description=f"Generating professional product mockup...\n⏳ This may take 15-30 seconds",
            color=0x7289da
        )
        embed.add_field(
            name="📦 Product Category",
            value=self._get_category_description(product_category),
            inline=True
        )
        embed.set_footer(text="Powered by FLUX.1 Kontext AI • DreamBeesArt.com")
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
            
            # Update status to show WooCommerce sync starting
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
            
            # Create enhanced mockup embed with WooCommerce status
            embed = discord.Embed(
                title=f"✅ {mockup_name} Ready",
                description=f"Professional product mockup created successfully!\n🛒 WooCommerce product {'created' if product_result else 'sync queued'}",
                color=0x00ff00
            )
            embed.add_field(
                name="📦 Product Details",
                value=f"Category: {self._get_category_description(product_category)}\nStatus: Ready for sale",
                inline=True
            )
            embed.set_footer(text="Powered by FLUX.1 Kontext AI • DreamBeesArt.com")
            embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
            
            # Create new view for additional mockups
            new_view = ProductMockupButtonView(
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
        """Get user-friendly category description"""
        category_map = {
            "shirt": "Popular Apparel",
            "hoodie": "Popular Apparel", 
            "sweatshirt": "Popular Apparel",
            "phone_case": "Tech Accessories",
            "pinback_button": "Small Accessories",
            "sticker": "Collectibles",
            "notebook": "Office & Home",
            "mug": "Office & Home",
            "business_card": "Professional",
            "instant_film": "Photography"
        }
        return category_map.get(product_category, "Custom Product")
    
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
            new_view = ProductMockupButtonView(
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
            new_view = ProductMockupButtonView(
                remix_full_prompt, interaction.user.id,
                self.image_service, self.discord_service, self.rate_limiter, image_bytes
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