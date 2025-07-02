"""
Enhanced Button Views with Timeout Resolution
Implements immediate response pattern to prevent Discord timeout issues
"""
import logging
import discord
import asyncio
import time
from typing import List, Dict, Any, Optional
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
            value="✅ Request received\n⏳ Generating mockup\n⏳ Creating product",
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
        """Process mockup generation in background using enhanced queue system"""
        try:
            logger.info(f"Background processing {product_name} mockup for aspect ratio {self.aspect_ratio}")
            
            # Submit to enhanced queue system
            result = await self.image_service.generate_single_product_mockup(
                base_image_bytes=self.image_bytes,
                original_prompt=self.original_prompt,
                user_name=interaction.user.display_name,
                user_id=interaction.user.id,
                product_category=product_type
            )
            
            # Handle queue-based response
            if result and result.get("success"):
                request_id = result.get("request_id")
                status = result.get("status", "queued")
                
                # Send initial queue notification
                embed = discord.Embed(
                    title=f"🎯 {product_name} Queued!",
                    description=f"Your {product_name.lower()} has been added to the processing queue.",
                    color=0x00aaff
                )
                embed.add_field(
                    name="Status",
                    value=f"✅ {status.title()}",
                    inline=True
                )
                embed.add_field(
                    name="Request ID",
                    value=f"`{request_id}`",
                    inline=True
                )
                embed.add_field(
                    name="Processing Info",
                    value="Enhanced queue system prevents API conflicts and ensures optimal processing.",
                    inline=False
                )
                embed.set_footer(text="You will receive a notification when processing completes!")
                await interaction.followup.send(embed=embed)
                
                # Start polling for completion
                if request_id and isinstance(request_id, str):
                    asyncio.create_task(self._poll_queue_completion(interaction, request_id, product_name))
                else:
                    REDACTED_SECRETf"Invalid or missing request_id returned for {product_name}: {request_id}, skipping polling")
                
            else:
                # Handle queue errors
                error_type = result.get("error_type", "unknown")
                error_message = result.get("error_message", "Unknown error")
                
                if error_type == "duplicate":
                    embed = discord.Embed(
                        title=f"⚠️ {product_name} Already Processing",
                        description=f"You already have a {product_name.lower()} request in progress.",
                        color=0xffaa00
                    )
                    embed.add_field(
                        name="Collision Prevention",
                        value="Our enhanced queue system prevents duplicate requests to protect API limits.",
                        inline=False
                    )
                elif error_type == "capacity":
                    embed = discord.Embed(
                        title=f"⏳ System Busy",
                        description=f"The processing queue is currently full. Please try again in a moment.",
                        color=0xffaa00
                    )
                    embed.add_field(
                        name="Queue Status",
                        value="Enhanced queue system manages load to ensure consistent performance.",
                        inline=False
                    )
                else:
                    embed = discord.Embed(
                        title=f"❌ {product_name} Queue Error",
                        description=f"Failed to queue {product_name.lower()}: {error_message}",
                        color=0xff0000
                    )
                
                await interaction.followup.send(embed=embed)
                
        except Exception as e:
            logger.error(f"Background error queueing {product_name} mockup: {e}")
            embed = discord.Embed(
                title=f"❌ {product_name} System Error",
                description=f"An error occurred while queueing {product_name.lower()}.",
                color=0xff0000
            )
            embed.add_field(
                name="Error Details",
                value="Enhanced queue system encountered an issue. Please try again later.",
                inline=False
            )
            await interaction.followup.send(embed=embed)
        finally:
            # Remove from processing set
            self.processing_buttons.discard(product_type)

    async def _poll_queue_completion(self, interaction: discord.Interaction, 
                                   request_id: str, product_name: str):
        """Enhanced smart polling with adaptive intervals and intelligent backoff"""
        try:
            from services.enhanced_mockup_queue import get_enhanced_queue
            
            # Get queue instance
            enhanced_queue = await get_enhanced_queue()
            
            # Enhanced polling configuration
            polling_strategy = AdaptivePollingStrategy(
                product_type=product_name,
                request_id=request_id
            )
            
            consecutive_missing_polls = 0
            max_missing_polls = 3
            status_change_count = 0
            last_status = None
            last_progress = 0
            stale_status_count = 0  # Track how long status hasn't changed
            
            # Get initial queue stats for intelligent decisions
            queue_stats = enhanced_queue.get_queue_stats()
            total_pending = queue_stats.get('current_pending_requests', 0)
            processing_batches = queue_stats.get('current_processing_batches', 0)
            
            logger.info(f"Starting adaptive polling for {request_id}: {total_pending} pending, {processing_batches} processing")
            
            while not polling_strategy.should_stop():
                # Calculate adaptive sleep time based on queue state and history
                sleep_time = polling_strategy.get_next_interval(
                    queue_load=total_pending + processing_batches,
                    status_stability=stale_status_count,
                    consecutive_failures=consecutive_missing_polls
                )
                
                await asyncio.sleep(sleep_time)
                polling_strategy.increment_poll()
                
                # Check status with adaptive timeout
                status_timeout = polling_strategy.get_status_timeout()
                try:
                    status_info = await asyncio.wait_for(
                        enhanced_queue.get_request_status(request_id), 
                        timeout=status_timeout
                    )
                except asyncio.TimeoutError:
                    REDACTED_SECRETf"Status check timeout ({status_timeout}s) for {request_id}, poll {polling_strategy.poll_count}")
                    consecutive_missing_polls += 1
                    if consecutive_missing_polls >= max_missing_polls:
                        logger.error(f"Too many consecutive timeouts for {request_id}, stopping polling")
                        break
                    continue
                
                if not status_info:
                    consecutive_missing_polls += 1
                    REDACTED_SECRETf"Request {request_id} not found in queue (attempt {consecutive_missing_polls})")
                    
                    # Intelligent missing request handling
                    if consecutive_missing_polls >= max_missing_polls:
                        logger.error(f"Request {request_id} missing for {consecutive_missing_polls} consecutive polls, stopping")
                        await self._send_lost_request_notification(interaction, request_id, product_name)
                        break
                    continue
                else:
                    # Reset consecutive missing counter
                    consecutive_missing_polls = 0
                
                # Extract status and progress information
                status = status_info.get('status')
                progress = status_info.get('progress', 0)
                
                # Track status changes for adaptive polling
                if status != last_status:
                    status_change_count += 1
                    stale_status_count = 0
                    last_status = status
                    logger.info(f"Poll {polling_strategy.poll_count}: Status change for {request_id}: {status}")
                else:
                    stale_status_count += 1
                
                # Track progress changes
                if progress != last_progress:
                    last_progress = progress
                    logger.debug(f"Poll {polling_strategy.poll_count}: Progress update for {request_id}: {progress}%")
                
                # Send periodic progress updates for long-running jobs  
                if status and polling_strategy.should_send_progress_update(status):
                    await self._send_progress_update(interaction, request_id, product_name, status_info, polling_strategy)
                
                # Update queue stats periodically for adaptive decisions
                if polling_strategy.poll_count % 5 == 0:
                    queue_stats = enhanced_queue.get_queue_stats()
                    total_pending = queue_stats.get('current_pending_requests', 0)
                    processing_batches = queue_stats.get('current_processing_batches', 0)
                
                # Handle completion statuses
                if status == 'completed':
                    # Get result
                    result = await enhanced_queue.get_request_result(request_id)
                    await self._handle_completion_result(interaction, request_id, product_name, result, polling_strategy)
                    break
                    
                elif status == 'failed':
                    error = status_info.get('error', 'Processing failed')
                    await self._handle_failed_result(interaction, request_id, product_name, error)
                    break
                
                # Continue polling for pending/processing status
                
            else:
                # Polling stopped due to timeout or max polls
                await self._handle_polling_timeout(interaction, request_id, product_name, polling_strategy)
                
        except Exception as e:
            logger.error(f"Error in adaptive polling for {request_id}: {e}")
            await self._handle_polling_error(interaction, request_id, product_name, e)

    async def _send_lost_request_notification(self, interaction: discord.Interaction, 
                                            request_id: str, product_name: str):
        """Send notification when request is lost"""
        embed = discord.Embed(
            title=f"❌ {product_name} Lost",
            description=f"Your {product_name.lower()} request was lost in processing. Please try again.",
            color=0xff0000
        )
        embed.add_field(
            name="Request ID",
            value=f"`{request_id}`",
            inline=True
        )
        embed.add_field(
            name="Recommendation",
            value="Try submitting a new request. If this persists, contact support.",
            inline=False
        )
        await interaction.followup.send(embed=embed)

    async def _send_progress_update(self, interaction: discord.Interaction, request_id: str, 
                                  product_name: str, status_info: dict, polling_strategy: 'AdaptivePollingStrategy'):
        """Send periodic progress update to user"""
        status = status_info.get('status', 'unknown')
        progress = status_info.get('progress', 0)
        elapsed_time = time.time() - polling_strategy.start_time
        
        embed = discord.Embed(
            title=f"⏳ {product_name} Progress Update",
            description=f"Your {product_name.lower()} is still being processed.",
            color=0x00aaff
        )
        embed.add_field(
            name="Status",
            value=f"📊 {status.title()}" + (f" ({progress:.0f}%)" if progress > 0 else ""),
            inline=True
        )
        embed.add_field(
            name="Elapsed Time",
            value=f"⏱️ {elapsed_time:.0f}s",
            inline=True
        )
        embed.add_field(
            name="Poll Count",
            value=f"🔄 {polling_strategy.poll_count}",
            inline=True
        )
        embed.add_field(
            name="Adaptive Polling",
            value="Smart intervals reduce system load while monitoring your request.",
            inline=False
        )
        
        await interaction.followup.send(embed=embed)
        polling_strategy.mark_progress_update_sent()

    async def _handle_completion_result(self, interaction: discord.Interaction, request_id: str,
                                      product_name: str, result: dict, polling_strategy: 'AdaptivePollingStrategy'):
        """Handle successful completion result"""
        elapsed_time = time.time() - polling_strategy.start_time
        
        if result and result.get('success'):
            embed = discord.Embed(
                title=f"✅ {product_name} Complete!",
                description=f"Your {product_name.lower()} mockup has been successfully created.",
                color=0x00ff00
            )
            embed.add_field(
                name="Processing Time",
                value=f"⏱️ {elapsed_time:.1f}s ({polling_strategy.poll_count} polls)",
                inline=True
            )
            embed.add_field(
                name="Adaptive Efficiency",
                value=f"🎯 Smart polling optimized for {product_name.lower()}",
                inline=True
            )
            
            # Check if mockup image is available in the result
            mockup_image_bytes = result.get('image_bytes')
            if mockup_image_bytes:
                # Create Discord file from image bytes
                image_file = discord.File(
                    BytesIO(mockup_image_bytes), 
                    filename=f"{product_name.lower().replace(' ', '_')}_mockup.png"
                )
                embed.set_image(url=f"attachment://{product_name.lower().replace(' ', '_')}_mockup.png")
                await interaction.followup.send(embed=embed, file=image_file)
            else:
                await interaction.followup.send(embed=embed)
        else:
            await self._handle_failed_result(
                interaction, request_id, product_name, 
                result.get('error_message', 'Unknown error') if result else 'No result data'
            )

    async def _handle_failed_result(self, interaction: discord.Interaction, request_id: str,
                                  product_name: str, error: str):
        """Handle failed result"""
        embed = discord.Embed(
            title=f"❌ {product_name} Failed",
            description=f"Failed to create {product_name.lower()}: {error}",
            color=0xff0000
        )
        embed.add_field(
            name="Request ID",
            value=f"`{request_id}`",
            inline=True
        )
        await interaction.followup.send(embed=embed)

    async def _handle_polling_timeout(self, interaction: discord.Interaction, request_id: str,
                                    product_name: str, polling_strategy: 'AdaptivePollingStrategy'):
        """Handle polling timeout"""
        elapsed_time = time.time() - polling_strategy.start_time
        expected_time = polling_strategy.expected_duration
        
        embed = discord.Embed(
            title=f"⏳ {product_name} Still Processing",
            description=f"Your {product_name.lower()} is taking longer than expected but may complete in the background.",
            color=0xffaa00
        )
        embed.add_field(
            name="Request ID",
            value=f"`{request_id}`",
            inline=True
        )
        embed.add_field(
            name="Processing Time",
            value=f"⏱️ {elapsed_time:.0f}s (expected ~{expected_time:.0f}s)",
            inline=True
        )
        embed.add_field(
            name="Smart Polling Complete",
            value=f"🎯 Adaptive system completed {polling_strategy.poll_count} optimized checks",
            inline=False
        )
        embed.add_field(
            name="Note", 
            value="Complex mockups can take longer during high demand periods.",
            inline=False
        )
        await interaction.followup.send(embed=embed)

    async def _handle_polling_error(self, interaction: discord.Interaction, request_id: str,
                                  product_name: str, error: Exception):
        """Handle polling system error"""
        embed = discord.Embed(
            title=f"❌ {product_name} System Error",
            description="A system error occurred during smart polling.",
            color=0xff0000
        )
        embed.add_field(
            name="Request ID",
            value=f"`{request_id}`",
            inline=True
        )
        embed.add_field(
            name="Error Type",
            value="Adaptive polling system error",
            inline=True
        )
        await interaction.followup.send(embed=embed)


class EnhancedWidescreenButtonView(EnhancedAspectRatioButtonView):
                    # Get result
                    result = await enhanced_queue.get_request_result(request_id)
                    
                    if result and result.get('success'):
                        embed = discord.Embed(
                            title=f"✅ {product_name} Complete!",
                            description=f"Your {product_name.lower()} mockup has been successfully created.",
                            color=0x00ff00
                        )
                        embed.add_field(
                            name="Processing Time",
                            value=f"Completed after {poll_count} status checks",
                            inline=True
                        )
                        
                        # Check if mockup image is available in the result
                        mockup_image_bytes = result.get('image_bytes')
                        if mockup_image_bytes:
                            # Create Discord file from image bytes
                            image_file = discord.File(
                                BytesIO(mockup_image_bytes), 
                                filename=f"{product_name.lower().replace(' ', '_')}_mockup.png"
                            )
                            embed.set_image(url=f"attachment://{product_name.lower().replace(' ', '_')}_mockup.png")
                            await interaction.followup.send(embed=embed, file=image_file)
                        else:
                            await interaction.followup.send(embed=embed)
                    else:
                        embed = discord.Embed(
                            title=f"❌ {product_name} Failed",
                            description=f"Processing completed but {product_name.lower()} creation failed.",
                            color=0xff0000
                        )
                        error_msg = result.get('error_message', 'Unknown error') if result else 'No result data'
                        embed.add_field(
                            name="Error Details",
                            value=error_msg,
                            inline=False
                        )
                        await interaction.followup.send(embed=embed)
                    break
                    
                elif status == 'failed':
                    error = status_info.get('error', 'Processing failed')
                    embed = discord.Embed(
                        title=f"❌ {product_name} Failed",
                        description=f"Failed to create {product_name.lower()}: {error}",
                        color=0xff0000
                    )
                    await interaction.followup.send(embed=embed)
                    break
                
                # Log progress for long-running jobs
                if poll_count % 5 == 0:  # Every 5 polls
                    logger.info(f"Still polling {request_id} for {product_name} (poll {poll_count}/{max_polls}, status: {status})")
                
                # Status is still 'pending' or 'processing', continue polling
                
            else:
                # Timeout reached after max_polls
                REDACTED_SECRETf"Polling timeout for {request_id} after {max_polls} attempts")
                embed = discord.Embed(
                    title=f"⏳ {product_name} Still Processing",
                    description=f"Your {product_name.lower()} is taking longer than expected. It may complete in the background.",
                    color=0xffaa00
                )
                embed.add_field(
                    name="Request ID",
                    value=f"`{request_id}`",
                    inline=True
                )
                embed.add_field(
                    name="Note", 
                    value="Long processing times can occur during high demand periods.",
                    inline=False
                )
                await interaction.followup.send(embed=embed)
                
        except Exception as e:
            logger.error(f"Error polling queue completion for {request_id}: {e}")
            # Send error message for critical polling failures
            try:
                embed = discord.Embed(
                    title=f"❌ {product_name} System Error",
                    description="A system error occurred while checking your request status.",
                    color=0xff0000
                )
                embed.add_field(
                    name="Request ID",
                    value=f"`{request_id}`",
                    inline=True
                )
                await interaction.followup.send(embed=embed)
            except:
                # Don't fail if we can't send error message
                pass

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