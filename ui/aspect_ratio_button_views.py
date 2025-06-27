"""
Aspect Ratio-Specific Button Views
Segregates product buttons based on optimal aspect ratios for better UX
"""
import logging
import discord
from typing import List, Dict, Any, Optional
from io import BytesIO

from services.image_orchestration_service import ImageOrchestrationService
from services.woocommerce.extensible_product_factory import ExtensibleProductFactory

logger = logging.getLogger(__name__)

class AspectRatioButtonView(discord.ui.View):
    """Base class for aspect ratio-specific button views"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes,
                 aspect_ratio: str):
        super().__init__(timeout=1800)  # 30 minutes
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.image_bytes = image_bytes
        self.aspect_ratio = aspect_ratio
        
        # Get compatible products for this aspect ratio
        self.product_factory = ExtensibleProductFactory()
        self.compatible_products = self.product_factory.get_products_for_aspect_ratio(aspect_ratio)
        
        logger.info(f"Created {aspect_ratio} button view with {len(self.compatible_products)} compatible products")
        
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
            "atc": {"label": "Trading Card", "style": discord.ButtonStyle.success, "emoji": "🃏"},
            "magnet": {"label": "Magnet", "style": discord.ButtonStyle.secondary, "emoji": "🧲"},
            "poster": {"label": "Poster", "style": discord.ButtonStyle.secondary, "emoji": "🖼️"},
            "tote_bag": {"label": "Tote Bag", "style": discord.ButtonStyle.secondary, "emoji": "👜"},
            "coasters": {"label": "Coasters", "style": discord.ButtonStyle.secondary, "emoji": "🥤"}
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
        """Create callback function for product button"""
        async def product_callback(interaction: discord.Interaction):
            await self._handle_product_mockup(interaction, product_type, product_name)
        return product_callback

    async def _handle_product_mockup(self, interaction: discord.Interaction, 
                                   product_type: str, product_name: str):
        """Handle product mockup generation"""
        await interaction.response.defer()
        
        try:
            logger.info(f"Creating {product_name} mockup for aspect ratio {self.aspect_ratio}")
            
            # Generate product mockup using the image service
            result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=self.image_bytes,
                original_prompt=self.original_prompt,
                user_name=interaction.user.display_name,
                user_id=interaction.user.id,
                product_category=product_type
            )
            
            if result and result.get("success"):
                embed = discord.Embed(
                    title=f"✅ {product_name} Created!",
                    description=f"Your {product_name.lower()} has been created and is being processed.",
                    color=0x00ff00
                )
                embed.add_field(
                    name="Aspect Ratio Optimized",
                    value=f"Designed for {self.aspect_ratio} format",
                    inline=True
                )
                embed.add_field(
                    name="Processing Status",
                    value="Product mockup and WooCommerce sync in progress",
                    inline=True
                )
                await interaction.followup.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="❌ Creation Failed",
                    description=f"Failed to create {product_name.lower()}. Please try again.",
                    color=0xff0000
                )
                await interaction.followup.send(embed=embed)
                
        except Exception as e:
            logger.error(f"Error creating {product_name} mockup: {e}")
            embed = discord.Embed(
                title="❌ Error Occurred",
                description=f"An error occurred while creating {product_name.lower()}.",
                color=0xff0000
            )
            await interaction.followup.send(embed=embed)


class WidescreenButtonView(AspectRatioButtonView):
    """Button view optimized for 16:9 widescreen images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "16:9")


class SquareButtonView(AspectRatioButtonView):
    """Button view optimized for 1:1 square images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "1:1")


class PortraitButtonView(AspectRatioButtonView):
    """Button view optimized for 9:16 portrait images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "9:16")


class ClassicButtonView(AspectRatioButtonView):
    """Button view optimized for 4:3 classic images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "4:3")


def get_button_view_for_aspect_ratio(aspect_ratio: str, original_prompt: str, 
                                   original_user_id: int, image_service: ImageOrchestrationService, 
                                   image_bytes: bytes) -> AspectRatioButtonView:
    """
    Factory function to get appropriate button view for aspect ratio
    
    Args:
        aspect_ratio: Image aspect ratio
        original_prompt: Original image prompt
        original_user_id: User ID
        image_service: Image orchestration service
        image_bytes: Generated image bytes
        
    Returns:
        Appropriate button view for the aspect ratio
    """
    view_map = {
        "16:9": WidescreenButtonView,
        "1:1": SquareButtonView,
        "9:16": PortraitButtonView,
        "4:3": ClassicButtonView
    }
    
    view_class = view_map.get(aspect_ratio, SquareButtonView)  # Default to square
    return view_class(original_prompt, original_user_id, image_service, image_bytes)