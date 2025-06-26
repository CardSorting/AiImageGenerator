"""
Description Generator - Creates rich product descriptions
Follows Single Responsibility Principle for description generation
"""
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class DescriptionGenerator:
    """
    Generates enhanced product descriptions for WooCommerce products
    Follows Single Responsibility Principle - only handles description generation
    """
    
    def __init__(self):
        """Initialize description generator"""
        pass
    
    def generate_playmat_description(self, 
                                   prompt: str, 
                                   user_name: str, 
                                   enhanced_metadata: Dict[str, Any],
                                   image_base64: REDACTED_SECRET = None) -> str:
        """
        Generate enhanced product description for playmat
        
        Args:
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description
        """
        # Extract metadata insights
        style = enhanced_metadata.get('detected_style', 'unique artistic')
        colors = enhanced_metadata.get('dominant_colors', [])
        mood = enhanced_metadata.get('detected_mood', 'captivating')
        
        # Build color description
        color_desc = ""
        if colors:
            if len(colors) == 1:
                color_desc = f"featuring rich {colors[0]} tones"
            elif len(colors) == 2:
                color_desc = f"with beautiful {colors[0]} and {colors[1]} colors"
            else:
                color_desc = f"showcasing vibrant {', '.join(colors[:-1])}, and {colors[-1]} hues"
        
        # Create description
        description = f"""
<div class="product-description">
    <h3>🎨 Premium Custom Art Playmat</h3>
    
    <div class="artwork-details">
        <h4>Artwork Details</h4>
        <p><strong>Inspiration:</strong> "{prompt}"</p>
        <p><strong>Style:</strong> {style.title() if style else 'Unique artistic'} design {color_desc}</p>
        <p><strong>Mood:</strong> {mood.title() if mood else 'Captivating'} atmosphere</p>
        <p><strong>Created by:</strong> {user_name}</p>
    </div>
    
    <div class="product-features">
        <h4>✨ Premium Features</h4>
        <ul>
            <li><strong>High-Quality Print:</strong> Vibrant colors that won't fade</li>
            <li><strong>Durable Material:</strong> Professional gaming-grade surface</li>
            <li><strong>Perfect Size:</strong> Standard playmat dimensions</li>
            <li><strong>Smooth Texture:</strong> Optimal for card play</li>
            <li><strong>Unique Design:</strong> One-of-a-kind custom artwork</li>
        </ul>
    </div>
    
    <div class="specifications">
        <h4>📏 Specifications</h4>
        <ul>
            <li><strong>Size:</strong> 24" x 14" (61cm x 36cm)</li>
            <li><strong>Material:</strong> Premium fabric surface with rubber backing</li>
            <li><strong>Thickness:</strong> 3mm for optimal comfort</li>
            <li><strong>Care:</strong> Easy to clean with damp cloth</li>
        </ul>
    </div>
    
    <div class="perfect-for">
        <h4>🎯 Perfect For</h4>
        <ul>
            <li>Trading Card Games (TCG)</li>
            <li>Board Game Sessions</li>
            <li>Desk Protection</li>
            <li>Gaming Setup Enhancement</li>
            <li>Collector Display</li>
        </ul>
    </div>
</div>
"""
        
        # Add embedded image if base64 provided
        if image_base64:
            description += f"""
<div class="embedded-preview" style="text-align: center; margin: 20px 0;">
    <h4>🖼️ Artwork Preview</h4>
    <img src="data:image/png;base64,{image_base64}" 
         alt="Custom playmat artwork preview" 
         style="max-width: 100%; height: auto; border: 2px solid #ddd; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
</div>
"""
        
        return description
    
    def generate_atc_description(self, 
                               prompt: str, 
                               user_name: str, 
                               enhanced_metadata: Dict[str, Any],
                               image_base64: REDACTED_SECRET = None) -> str:
        """
        Generate enhanced product description for Artist Trading Card
        
        Args:
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description
        """
        # Extract metadata insights
        style = enhanced_metadata.get('detected_style', 'unique artistic')
        colors = enhanced_metadata.get('dominant_colors', [])
        mood = enhanced_metadata.get('detected_mood', 'captivating')
        
        # Build color description
        color_desc = ""
        if colors:
            if len(colors) == 1:
                color_desc = f"featuring rich {colors[0]} tones"
            elif len(colors) == 2:
                color_desc = f"with beautiful {colors[0]} and {colors[1]} colors"
            else:
                color_desc = f"showcasing vibrant {', '.join(colors[:-1])}, and {colors[-1]} hues"
        
        # Create description
        description = f"""
<div class="product-description atc-description">
    <h3>🎨 Premium Artist Trading Card</h3>
    
    <div class="artwork-details">
        <h4>Artwork Details</h4>
        <p><strong>Inspiration:</strong> "{prompt}"</p>
        <p><strong>Style:</strong> {style.title() if style else 'Unique artistic'} design {color_desc}</p>
        <p><strong>Mood:</strong> {mood.title() if mood else 'Captivating'} atmosphere</p>
        <p><strong>Artist:</strong> {user_name}</p>
    </div>
    
    <div class="product-features">
        <h4>✨ Premium Features</h4>
        <ul>
            <li><strong>High-Quality Print:</strong> Professional-grade color reproduction</li>
            <li><strong>Premium Cardstock:</strong> Thick, durable trading card material</li>
            <li><strong>Standard ATC Size:</strong> Official 2.5" x 3.5" dimensions</li>
            <li><strong>Collectible Quality:</strong> Museum-grade archival printing</li>
            <li><strong>Unique Design:</strong> One-of-a-kind custom artwork</li>
        </ul>
    </div>
    
    <div class="specifications">
        <h4>📏 Specifications</h4>
        <ul>
            <li><strong>Size:</strong> 2.5" x 3.5" (6.4cm x 8.9cm)</li>
            <li><strong>Material:</strong> 350gsm premium cardstock</li>
            <li><strong>Finish:</strong> Satin finish for optimal viewing</li>
            <li><strong>Durability:</strong> Fade-resistant inks</li>
        </ul>
    </div>
    
    <div class="perfect-for">
        <h4>🎯 Perfect For</h4>
        <ul>
            <li>Art Trading Card Collections</li>
            <li>Custom Card Games</li>
            <li>Artist Portfolio Pieces</li>
            <li>Gift Cards & Keepsakes</li>
            <li>Miniature Art Display</li>
        </ul>
    </div>
    
    <div class="atc-info">
        <h4>📚 About Artist Trading Cards</h4>
        <p>Artist Trading Cards (ATCs) are miniature works of art that are traded around the world. 
        Each card is unique and represents a small canvas for creative expression. This custom ATC 
        features your personalized artwork, making it a perfect addition to any collection or a 
        thoughtful gift for art enthusiasts.</p>
    </div>
</div>
"""
        
        # Add embedded image if base64 provided
        if image_base64:
            description += f"""
<div class="embedded-preview" style="text-align: center; margin: 20px 0;">
    <h4>🖼️ Artwork Preview</h4>
    <img src="data:image/png;base64,{image_base64}" 
         alt="Custom Artist Trading Card artwork preview" 
         style="max-width: 100%; height: auto; border: 2px solid #ddd; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
</div>
"""
        
        return description
    
    def generate_description(self, 
                           product_type: str,
                           prompt: str, 
                           user_name: str, 
                           enhanced_metadata: Dict[str, Any],
                           image_base64: REDACTED_SECRET = None) -> str:
        """
        Generate product description based on type
        
        Args:
            product_type: Type of product (playmat, atc)
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description
        """
        if product_type == "atc":
            return self.generate_atc_description(prompt, user_name, enhanced_metadata, image_base64)
        else:
            return self.generate_playmat_description(prompt, user_name, enhanced_metadata, image_base64)