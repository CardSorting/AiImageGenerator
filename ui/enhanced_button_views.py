"""
Enhanced Button Views with Timeout Resolution
Implements immediate response pattern to prevent Discord timeout issues
"""
import logging
import discord
import asyncio
import time
from typing import List
from io import BytesIO

from services.image_orchestration_service import ImageOrchestrationService
from services.woocommerce.extensible_product_factory import ExtensibleProductFactory

logger = logging.getLogger(__name__)


class AdaptivePollingStrategy:
    """Intelligent polling strategy that adapts to queue conditions and reduces spam"""
    
    def __init__(self, product_type: str, request_id: str):
        self.product_type = product_type
        self.request_id = request_id
        self.poll_count = 0
        self.start_time = time.time()
        self.last_progress_update = 0
        
        # Adaptive polling configuration
        self.base_interval = 2.0  # Start with 2 seconds
        self.max_interval = 30.0  # Cap at 30 seconds  
        self.max_polls = 25  # Reduced from 30 for more efficient polling
        
        # Progress update intervals
        self.progress_update_interval = 5  # Send progress every 5 polls for long jobs
        
        # Dynamic thresholds based on product type
        self.expected_duration = self._get_expected_duration(product_type)
        self.aggressive_phase_end = min(10, self.max_polls // 3)  # First 1/3 is aggressive
        
    def _get_expected_duration(self, product_type: str) -> float:
        """Get expected processing duration in seconds for different product types"""
        durations = {
            'mug': 15.0,
            'shirt': 18.0, 
            'hoodie': 20.0,
            'phone_case': 12.0,
            'notebook': 14.0,
            'pinback_button': 10.0,
            'sticker': 8.0,
            'business_card': 16.0,
            'instant_film': 12.0,
            'playmat': 25.0,  # Larger, more complex
            'atc': 14.0,
            'poster': 22.0,
            'magnet': 10.0,
            'tote_bag': 18.0,
            'coasters': 15.0
        }
        return durations.get(product_type.lower(), 15.0)  # Default 15 seconds
        
    def get_next_interval(self, queue_load: int, status_stability: int, consecutive_failures: int) -> float:
        """Calculate next polling interval based on multiple factors"""
        
        # Base interval calculation with intelligent phases
        if self.poll_count <= self.aggressive_phase_end:
            # Aggressive phase: Quick polls for early completion
            interval = self.base_interval
        else:
            # Conservative phase: Exponential backoff
            base_multiplier = min(1.5 ** (self.poll_count - self.aggressive_phase_end), 8.0)
            interval = self.base_interval * base_multiplier
        
        # Adjust for queue load (higher load = longer intervals)
        if queue_load > 10:
            load_multiplier = min(1 + (queue_load - 10) * 0.1, 2.0)
            interval *= load_multiplier
        elif queue_load < 3:
            # Light load, can poll more frequently
            interval *= 0.8
            
        # Adjust for status stability (stable status = longer intervals)
        if status_stability > 5:
            stability_multiplier = min(1 + (status_stability - 5) * 0.2, 1.8)
            interval *= stability_multiplier
            
        # Adjust for consecutive failures (more failures = longer intervals)
        if consecutive_failures > 0:
            failure_multiplier = 1 + (consecutive_failures * 0.5)
            interval *= failure_multiplier
            
        # Time-based adjustments
        elapsed_time = time.time() - self.start_time
        if elapsed_time > self.expected_duration * 2:
            # Job taking much longer than expected, reduce polling frequency
            interval *= 1.5
            
        # Apply bounds
        interval = max(self.base_interval, min(interval, self.max_interval))
        
        logger.debug(f"Adaptive interval for {self.request_id}: {interval:.1f}s "
                    f"(poll {self.poll_count}, load {queue_load}, stability {status_stability})")
        
        return interval
        
    def get_status_timeout(self) -> float:
        """Get adaptive timeout for status checks"""
        # Longer timeout for later polls to handle system stress
        base_timeout = 3.0
        if self.poll_count > 15:
            return min(base_timeout + (self.poll_count - 15) * 0.3, 8.0)
        return base_timeout
        
    def should_stop(self) -> bool:
        """Determine if polling should stop"""
        if self.poll_count >= self.max_polls:
            return True
            
        # Smart timeout based on expected duration
        elapsed_time = time.time() - self.start_time
        max_duration = self.expected_duration * 4  # Allow 4x expected duration
        
        return elapsed_time > max_duration
        
    def should_send_progress_update(self, status: str) -> bool:
        """Determine if a progress update should be sent to the user"""
        if status not in ['processing', 'pending']:
            return False
            
        # Send update every N polls for long-running jobs
        if self.poll_count - self.last_progress_update >= self.progress_update_interval:
            if self.poll_count > 8:  # Only for jobs that are taking a while
                return True
                
        return False
        
    def increment_poll(self):
        """Increment poll counter"""
        self.poll_count += 1
        
    def mark_progress_update_sent(self):
        """Mark that a progress update was sent"""
        self.last_progress_update = self.poll_count


class EnhancedAspectRatioButtonView(discord.ui.View):
    """Enhanced base class for aspect ratio-specific button views with bulk mockup generation"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes,
                 aspect_ratio: str):
        super().__init__(timeout=900)  # 15 minutes
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.image_bytes = image_bytes
        self.aspect_ratio = aspect_ratio
        
        # Get compatible products for this aspect ratio
        self.product_factory = ExtensibleProductFactory()
        self.compatible_products = self.product_factory.get_products_for_aspect_ratio(aspect_ratio)
        
        logger.info(f"Created enhanced {aspect_ratio} button view with {len(self.compatible_products)} compatible products")
        
        # Add buttons for compatible products
        self._add_product_buttons()
    
    def _add_product_buttons(self):
        """Add only the mockup generator button for bulk processing"""
        # Only add mockup generator button - handles all optimal products in bulk
        self._add_mockup_generator_button()
        
        logger.info(f"Added mockup generator button for aspect ratio {self.aspect_ratio}")

    def _add_mockup_generator_button(self):
        """Add mockup generator description button for this aspect ratio"""
        descriptions = {
            "16:9": "Gaming Playmats, Business Cards, Stickers, Coffee Mugs",
            "1:1": "T-Shirts, Hoodies, Button Pins, Magnets",  
            "9:16": "Trading Cards, Phone Cases, Instant Film",
            "4:3": "Notebooks, Posters, Canvas Prints"
        }
        
        description = descriptions.get(self.aspect_ratio, "Various Products")
        
        mockup_button = discord.ui.Button(
            label=f"Generate Mockups ({self.aspect_ratio})",
            style=discord.ButtonStyle.success,
            emoji="🎨",
            row=0,
            custom_id=f"mockup_generator_{self.aspect_ratio}"
        )
        mockup_button.callback = self._create_mockup_generator_callback(description)
        self.add_item(mockup_button)

    def _create_mockup_generator_callback(self, description: str):
        """Create callback function for mockup generator button"""
        async def mockup_generator_callback(interaction: discord.Interaction):
            await interaction.response.defer()
            
            # Get optimal product categories for this aspect ratio
            optimal_products = self._get_optimal_products_for_aspect_ratio(self.aspect_ratio)
            
            if not optimal_products:
                embed = discord.Embed(
                    title="❌ No Optimal Products",
                    description=f"No optimal products found for aspect ratio {self.aspect_ratio}",
                    color=0xff0000
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Create initial response
            embed = discord.Embed(
                title=f"🎨 Generating Mockups - {self.aspect_ratio}",
                description=f"Creating mockups for: **{description}**\n\nGenerating {len(optimal_products)} mockups...",
                color=0x00d4aa
            )
            embed.add_field(
                name="Status",
                value="⏳ Starting generation...",
                inline=False
            )
            await interaction.followup.send(embed=embed)
            
            # Generate mockups for all optimal products in background
            asyncio.create_task(self._generate_aspect_ratio_mockups(
                interaction, optimal_products, description
            ))
            
        return mockup_generator_callback
    
    def _get_optimal_products_for_aspect_ratio(self, aspect_ratio: str) -> List[str]:
        """Get optimal product types for the given aspect ratio"""
        optimal_mappings = {
            "16:9": ["playmat", "business_card", "sticker", "mug"],
            "1:1": ["shirt", "hoodie", "pinback_button", "magnet"],  
            "9:16": ["atc", "phone_case", "instant_film"],
            "4:3": ["notebook", "poster", "coasters"]
        }
        return optimal_mappings.get(aspect_ratio, [])
    
    async def _generate_aspect_ratio_mockups(self, interaction: discord.Interaction, 
                                           optimal_products: List[str], description: str):
        """Generate mockups for all optimal products for this aspect ratio with streamlined updates"""
        successful_mockups = []
        failed_mockups = []
        total_products = len(optimal_products)
        
        # Optimized queue parameters for seamless experience
        base_delay = 0.3  # Reduced delay for faster processing
        batch_size = 3    # Larger batches for efficiency
        
        logger.info(f"Starting streamlined bulk mockup generation for {total_products} products")
        
        # Send initial batch status
        await self._send_batch_start_update(interaction, total_products, description)
        
        # Process all products with minimal interruption
        all_tasks = []
        for i, product_type in enumerate(optimal_products):
            delay = i * base_delay
            task = asyncio.create_task(
                self._generate_single_mockup_with_delay(
                    interaction, product_type, delay
                )
            )
            all_tasks.append((product_type, task))
        
        # Process results as they complete
        completed_count = 0
        for product_type, task in all_tasks:
            try:
                result = await task
                completed_count += 1
                
                if result and result.get("success"):
                    successful_mockups.append(product_type)
                    logger.info(f"Successfully queued {product_type} mockup")
                else:
                    failed_mockups.append(product_type)
                    error_msg = result.get('error_message', 'Unknown error')
                    REDACTED_SECRETf"Failed to queue {product_type} mockup: {error_msg}")
                
                # Only send progress updates at key milestones to reduce spam
                if self._should_send_progress_update(completed_count, total_products):
                    await self._send_milestone_update(
                        interaction, len(successful_mockups), completed_count, 
                        total_products, description
                    )
                        
            except Exception as e:
                logger.error(f"Error generating {product_type} mockup: {e}")
                failed_mockups.append(product_type)
                completed_count += 1
        
        logger.info(f"Bulk mockup generation completed: {len(successful_mockups)} successful, {len(failed_mockups)} failed")
        
        # Send clean final completion status
        await self._send_final_completion_status(
            interaction, successful_mockups, failed_mockups, description
        )
    
    async def _generate_single_mockup_with_delay(self, interaction: discord.Interaction, 
                                               product_type: str, delay: float):
        """Generate a single mockup with optional delay for queue management"""
        if delay > 0:
            await asyncio.sleep(delay)
        
        try:
            logger.debug(f"Submitting {product_type} mockup to queue (delay: {delay}s)")
            
            # Generate product mockup using the image service with collision prevention
            result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=self.image_bytes,
                original_prompt=self.original_prompt,
                user_name=interaction.user.display_name,
                user_id=interaction.user.id,
                product_category=product_type,
                priority="normal"  # Use normal priority for bulk operations
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error in delayed mockup generation for {product_type}: {e}")
            return {"success": False, "error_message": str(e)}
    
    def _should_send_progress_update(self, completed_count: int, total_count: int) -> bool:
        """Determine if a progress update should be sent at this milestone"""
        if total_count <= 2:
            return False  # No progress updates for small batches
        
        # Send updates at 50% and 75% completion for larger batches
        progress_percentage = (completed_count / total_count) * 100
        return progress_percentage >= 50 and completed_count == int(total_count * 0.5) or \
               progress_percentage >= 75 and completed_count == int(total_count * 0.75)

    async def _send_batch_start_update(self, interaction: discord.Interaction,
                                     total_count: int, description: str):
        """Send clean initial update when batch processing starts"""
        try:
            embed = discord.Embed(
                title=f"🚀 Processing Mockups - {self.aspect_ratio}",
                description=f"Generating {total_count} mockups for: **{description}**",
                color=0x00d4aa
            )
            embed.add_field(
                name="Status",
                value="⚡ All mockups submitted to queue for processing",
                inline=False
            )
            embed.add_field(
                name="Expected Time",
                value="~30-60 seconds per mockup",
                inline=True
            )
            embed.add_field(
                name="Next Update",
                value="When processing is complete",
                inline=True
            )
            
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            REDACTED_SECRETf"Failed to send batch start update: {e}")

    async def _send_milestone_update(self, interaction: discord.Interaction,
                                   successful_count: int, completed_count: int,
                                   total_count: int, description: str):
        """Send milestone progress update to keep interaction alive"""
        try:
            progress_percentage = int((completed_count / total_count) * 100)
            
            embed = discord.Embed(
                title=f"⚡ Processing Update - {self.aspect_ratio}",
                description=f"Progress: {completed_count}/{total_count} mockups processed ({progress_percentage}%)",
                color=0x00d4aa
            )
            embed.add_field(
                name="Successfully Queued",
                value=f"{successful_count} mockups",
                inline=True
            )
            embed.add_field(
                name="Remaining", 
                value=f"{total_count - completed_count} mockups",
                inline=True
            )
            
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            REDACTED_SECRETf"Failed to send milestone update: {e}")

    async def _send_final_completion_status(self, interaction: discord.Interaction,
                                          successful_mockups: List[str], 
                                          failed_mockups: List[str], description: str):
        """Send clean final completion status"""
        total_mockups = len(successful_mockups) + len(failed_mockups)
        
        if successful_mockups and not failed_mockups:
            # All successful - clean success message
            embed = discord.Embed(
                title=f"✅ Mockups Queued Successfully",
                description=f"All {len(successful_mockups)} mockups for **{description}** are now processing",
                color=0x00ff00
            )
            embed.add_field(
                name="What's Next?",
                value="🎨 Your mockups will appear in this channel as they complete\n📦 Products will sync to your store automatically",
                inline=False
            )
        elif successful_mockups and failed_mockups:
            # Partial success - focus on what worked
            embed = discord.Embed(
                title=f"✅ {len(successful_mockups)} Mockups Queued",
                description=f"Successfully queued {len(successful_mockups)}/{total_mockups} mockups for: **{description}**",
                color=0x00ff00
            )
            embed.add_field(
                name="Processing",
                value=f"✅ {', '.join([p.replace('_', ' ').title() for p in successful_mockups])}",
                inline=False
            )
            if len(failed_mockups) <= 2:  # Only show failed if it's a small number
                embed.add_field(
                    name="Skipped",
                    value=f"❌ {', '.join([p.replace('_', ' ').title() for p in failed_mockups])}",
                    inline=False
                )
        else:
            # All failed - brief error message
            embed = discord.Embed(
                title=f"❌ Queue Unavailable",
                description=f"Unable to queue mockups at this time. Please try again in a moment.",
                color=0xff6600
            )
        
        # Send clean final status as ephemeral
        await interaction.followup.send(embed=embed, ephemeral=True)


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