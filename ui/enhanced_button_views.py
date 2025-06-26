"""
Enhanced Button Views with Timeout Resolution
Implements immediate response pattern to prevent Discord timeout issues
"""
import logging
import discord
import asyncio
from typing import List, Dict, Any, Optional
from io import BytesIO

from services.image_orchestration_service import ImageOrchestrationService
from services.woocommerce.extensible_product_factory import ExtensibleProductFactory

logger = logging.getLogger(__name__)

class EnhancedAspectRatioButtonView(discord.ui.View):
    """Enhanced aspect ratio button view with timeout resolution"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes,
                 aspect_ratio: str):
        super().__init__(timeout=900)  # 15 minutes (Discord maximum)
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.image_bytes = image_bytes
        self.aspect_ratio = aspect_ratio
        self.processing_buttons = set()  # Track which buttons are processing
        
        # Get compatible products for this aspect ratio
        self.product_factory = ExtensibleProductFactory()
        self.compatible_products = self.product_factory.get_products_for_aspect_ratio(aspect_ratio)
        
        logger.info(f"Created enhanced {aspect_ratio} button view with {len(self.compatible_products)} compatible products")
        
        # Add buttons for compatible products
        self._add_product_buttons()
    
    def _add_product_buttons(self):
        """Add product buttons based on compatible products for this aspect ratio"""
        # Product button configurations with display names and styles
        product_configs = {
            "playmat": {"label": "Gaming Playmat", "style": discord.ButtonStyle.primary, "emoji": "🎮"},
            "shirt": {"label": "T-Shirt", "style": discord.ButtonStyle.primary, "emoji": "👕"},
            "hoodie": {"label": "Hoodie", "style": discord.ButtonStyle.primary, "emoji": "🧥"},
            "sweatshirt": {"label": "Sweatshirt", "style": discord.ButtonStyle.secondary, "emoji": "👔"},
            "mug": {"label": "Coffee Mug", "style": discord.ButtonStyle.secondary, "emoji": "☕"},
            "phone_case": {"label": "Phone Case", "style": discord.ButtonStyle.secondary, "emoji": "📱"},
            "pinback_button": {"label": "Button Pin", "style": discord.ButtonStyle.secondary, "emoji": "📌"},
            "notebook": {"label": "Notebook", "style": discord.ButtonStyle.secondary, "emoji": "📓"},
            "sticker": {"label": "Sticker", "style": discord.ButtonStyle.secondary, "emoji": "🏷️"},
            "business_card": {"label": "Business Card", "style": discord.ButtonStyle.secondary, "emoji": "💼"},
            "instant_film": {"label": "Instant Film", "style": discord.ButtonStyle.secondary, "emoji": "📸"},
            "atc": {"label": "Trading Card", "style": discord.ButtonStyle.success, "emoji": "🃏"}
        }
        
        # Add buttons only for compatible products
        button_count = 0
        row = 0
        
        for product_type in self.compatible_products:
            if product_type in product_configs and button_count < 20:  # Discord limit
                config = product_configs[product_type]
                
                button = discord.ui.Button(
                    label=config["label"],
                    style=config["style"],
                    emoji=config["emoji"],
                    row=row,
                    custom_id=f"mockup_{product_type}"
                )
                button.callback = self._create_product_callback(product_type, config["label"])
                self.add_item(button)
                
                button_count += 1
                # Move to next row after 4 buttons (Discord limit per row)
                if button_count % 4 == 0:
                    row += 1
        
        logger.info(f"Added {button_count} product buttons for aspect ratio {self.aspect_ratio}")

    def _create_product_callback(self, product_type: str, product_name: str):
        """Create callback function for product button with immediate response"""
        async def product_callback(interaction: discord.Interaction):
            await self._handle_product_mockup_immediate(interaction, product_type, product_name)
        return product_callback

    async def _handle_product_mockup_immediate(self, interaction: discord.Interaction, 
                                             product_type: str, product_name: str):
        """Handle product mockup with immediate response to prevent timeout"""
        # Check if this button is already processing
        if product_type in self.processing_buttons:
            embed = discord.Embed(
                title="⏳ Already Processing",
                description=f"{product_name} is already being created. Please wait for completion.",
                color=0xffaa00
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # Mark button as processing
        self.processing_buttons.add(product_type)
        
        # IMMEDIATE RESPONSE - Acknowledge within 3 seconds
        embed = discord.Embed(
            title=f"🚀 Creating {product_name}",
            description=f"Your {product_name.lower()} is being created! This may take a moment...",
            color=0x00aaff
        )
        embed.add_field(
            name="Status",
            value="✅ Request received\n⏳ Generating mockup\n⏳ Processing for WooCommerce",
            inline=False
        )
        embed.add_field(
            name="Aspect Ratio",
            value=f"Optimized for {self.aspect_ratio} format",
            inline=True
        )
        embed.set_footer(text="You can continue using other buttons while this processes!")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
        # Start background processing without blocking
        asyncio.create_task(self._process_mockup_background(interaction, product_type, product_name))

    async def _process_mockup_background(self, interaction: discord.Interaction,
                                       product_type: str, product_name: str):
        """Process mockup generation in background"""
        try:
            logger.info(f"Background processing {product_name} mockup for aspect ratio {self.aspect_ratio}")
            
            # Generate product mockup using the image service
            result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=self.image_bytes,
                original_prompt=self.original_prompt,
                user_name=interaction.user.display_name,
                user_id=interaction.user.id,
                product_category=product_type
            )
            
            # Send completion notification
            if result and result.get("success"):
                embed = discord.Embed(
                    title=f"✅ {product_name} Complete!",
                    description=f"Your {product_name.lower()} has been successfully created and uploaded to WooCommerce.",
                    color=0x00ff00
                )
                embed.add_field(
                    name="Aspect Ratio",
                    value=f"Optimized for {self.aspect_ratio} format",
                    inline=True
                )
                embed.add_field(
                    name="Next Steps",
                    value="Product is now available in your store and ready for sale!",
                    inline=True
                )
                await interaction.followup.send(embed=embed)
            else:
                embed = discord.Embed(
                    title=f"❌ {product_name} Failed",
                    description=f"Failed to create {product_name.lower()}. You can try again with another button.",
                    color=0xff0000
                )
                await interaction.followup.send(embed=embed)
                
        except Exception as e:
            logger.error(f"Background error creating {product_name} mockup: {e}")
            embed = discord.Embed(
                title=f"❌ {product_name} Error",
                description=f"An error occurred while creating {product_name.lower()}. Please try again later.",
                color=0xff0000
            )
            embed.add_field(
                name="Error Details",
                value="The system encountered an issue during processing.",
                inline=False
            )
            await interaction.followup.send(embed=embed)
        finally:
            # Remove from processing set
            self.processing_buttons.discard(product_type)

    async def on_timeout(self):
        """Handle view timeout"""
        logger.info(f"Button view for aspect ratio {self.aspect_ratio} timed out")
        # Disable all buttons
        for item in self.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = True


class EnhancedWidescreenButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 16:9 widescreen images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "16:9")


class EnhancedSquareButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 1:1 square images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "1:1")


class EnhancedPortraitButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 9:16 portrait images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "9:16")


class EnhancedClassicButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 4:3 classic images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "4:3")


def get_enhanced_button_view_for_aspect_ratio(aspect_ratio: str, original_prompt: str, 
                                            original_user_id: int, image_service: ImageOrchestrationService, 
                                            image_bytes: bytes) -> EnhancedAspectRatioButtonView:
    """
    Factory function to get appropriate enhanced button view for aspect ratio
    
    Args:
        aspect_ratio: Image aspect ratio
        original_prompt: Original image prompt
        original_user_id: User ID
        image_service: Image orchestration service
        image_bytes: Generated image bytes
        
    Returns:
        Appropriate enhanced button view for the aspect ratio
    """
    view_map = {
        "16:9": EnhancedWidescreenButtonView,
        "1:1": EnhancedSquareButtonView,
        "9:16": EnhancedPortraitButtonView,
        "4:3": EnhancedClassicButtonView
    }
    
    view_class = view_map.get(aspect_ratio, EnhancedSquareButtonView)  # Default to square
    return view_class(original_prompt, original_user_id, image_service, image_bytes)