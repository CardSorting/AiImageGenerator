"""
Enhanced Button Views with Timeout Resolution
Implements immediate response pattern to prevent Discord timeout issues
"""
import logging
import discord
import asyncio
import time
import os
from typing import List
from io import BytesIO

from services.image_orchestration_service import ImageOrchestrationService
from services.woocommerce.extensible_product_factory import ExtensibleProductFactory
from services.button_queue_adapter import get_button_queue_adapter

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
                 aspect_ratio: str, credit_service=None):
        super().__init__(timeout=900)  # 15 minutes
        self.original_prompt = original_prompt
        self.original_user_id = original_user_id
        self.image_service = image_service
        self.image_bytes = image_bytes
        self.aspect_ratio = aspect_ratio
        self.credit_service = credit_service  # SECURITY FIX
        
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
        """Add individual product mockup buttons for this aspect ratio"""
        product_mappings = {
            "16:9": [
                {"product": "playmat", "label": "Gaming Playmat", "emoji": "🎮"},
                {"product": "business_card", "label": "Business Card", "emoji": "💼"}, 
                {"product": "mug", "label": "Coffee Mug", "emoji": "☕"}
            ],
            "1:1": [
                {"product": "shirt", "label": "T-Shirt", "emoji": "👕"},
                {"product": "hoodie", "label": "Hoodie", "emoji": "🧥"},
                {"product": "pinback_button", "label": "Button Pin", "emoji": "📍"},
                {"product": "magnet", "label": "Magnet", "emoji": "🧲"}
            ],
            "9:16": [
                {"product": "atc", "label": "Trading Card", "emoji": "🃏"},
                {"product": "phone_case", "label": "Phone Case", "emoji": "📱"},
                {"product": "instant_film", "label": "Instant Film", "emoji": "📷"}
            ],
            "4:3": [
                {"product": "notebook", "label": "Notebook", "emoji": "📓"},
                {"product": "poster", "label": "Poster", "emoji": "🖼️"},
                {"product": "coasters", "label": "Coasters", "emoji": "🥤"}
            ]
        }
        
        products = product_mappings.get(self.aspect_ratio, [])
        
        for i, product_info in enumerate(products):
            button = discord.ui.Button(
                label=product_info["label"],
                style=discord.ButtonStyle.secondary,
                emoji=product_info["emoji"],
                row=i // 3,  # 3 buttons per row
                custom_id=f"single_mockup_{product_info['product']}_{self.aspect_ratio}"
            )
            button.callback = self._create_single_mockup_callback(product_info["product"])
            self.add_item(button)

    def _create_single_mockup_callback(self, product_type: str):
        """Create callback function for individual product mockup button"""
        async def single_mockup_callback(interaction: discord.Interaction):
            # SECURITY FIX: Check credits BEFORE processing button interaction
            if self.credit_service:
                can_afford, credit_message, cost = self.credit_service.can_afford_generation(str(interaction.user.id), interaction.user)
                if not can_afford:
                    embed = discord.Embed(
                        title="❌ Credit Required",
                        description=credit_message,
                        color=0xff0000
                    )
                    
                    # Add subscription button for free users
                    view = None
                    if "Subscription Required" in credit_message:
                        try:
                            from ui.subscription_views import SubscriptionButtonView
                            server_invite = os.getenv("DISCORD_SERVER_INVITE", "https://discord.gg/3PVfNfUjgN")
                            view = SubscriptionButtonView(server_invite)
                        except ImportError:
                            pass
                    
                    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
                    return
                
                # SECURITY FIX: Deduct credits BEFORE mockup generation
                deduction_result = self.credit_service.deduct_credits(str(interaction.user.id), interaction.user)
                if not deduction_result:
                    embed = discord.Embed(
                        title="❌ Credit Deduction Failed",
                        description="Failed to deduct credits. Please check your credit balance.",
                        color=0xff0000
                    )
                    await interaction.response.send_message(embed=embed, ephemeral=True)
                    return
            
            await interaction.response.defer()
            
            try:
                logger.info(f"Creating single {product_type} mockup for {interaction.user.display_name}")
                
                # Create loading response
                embed = discord.Embed(
                    title=f"🎨 Creating {product_type.title()} Mockup",
                    description=f"Generating your **{product_type.replace('_', ' ').title()}** mockup...",
                    color=0x00d4aa
                )
                embed.add_field(
                    name="Status",
                    value="⏳ Processing your request...",
                    inline=False
                )
                await interaction.followup.send(embed=embed, ephemeral=True)
                
                # Generate single mockup using unified queue adapter
                enhanced_queue = get_button_queue_adapter()
                request_id = await enhanced_queue.submit_mockup_request(
                    user_id=interaction.user.id,
                    user_name=interaction.user.display_name,
                    product_category=product_type,
                    base_image_bytes=self.image_bytes,
                    original_prompt=self.original_prompt,
                    aspect_ratio=self.aspect_ratio,
                    discord_channel_id=interaction.channel_id
                )
                
                # Wait for completion with reasonable timeout
                timeout = 120.0  # 2 minutes for single mockup
                start_time = asyncio.get_event_loop().time()
                max_polls = 40  # Maximum 40 polls (2 minutes at 3 second intervals)
                poll_count = 0
                
                while (asyncio.get_event_loop().time() - start_time) < timeout and poll_count < max_polls:
                    status = await enhanced_queue.get_request_status(request_id)
                    
                    # Debug logging for infinite polling issue
                    logger.info(f"Polling status for {request_id}: {status}")
                    
                    if not status:
                        logger.info(f"No status returned for {request_id}, breaking")
                        break
                    
                    if status['status'] == 'completed':
                        result = await enhanced_queue.get_request_result(request_id)
                        if result and result.get("success"):
                            # Get the mockup image bytes and post directly to the channel
                            mockup_image_bytes = result.get('image_bytes')
                            if mockup_image_bytes:
                                # Create the mockup result embed and post to channel (not ephemeral)
                                import io
                                mockup_embed = discord.Embed(
                                    title=f"🎨 {product_type.replace('_', ' ').title()} Mockup Complete!",
                                    description=f"**Artist:** {interaction.user.display_name}\n**Prompt:** {self.original_prompt[:100]}{'...' if len(self.original_prompt) > 100 else ''}",
                                    color=0x00ff00
                                )
                                mockup_file = discord.File(io.BytesIO(mockup_image_bytes), filename=f"{product_type}_mockup.png")
                                mockup_embed.set_image(url=f"attachment://{product_type}_mockup.png")
                                
                                # Post mockup to channel (visible to everyone)
                                await interaction.followup.send(embed=mockup_embed, file=mockup_file)
                                
                                # Send ephemeral success confirmation
                                success_embed = discord.Embed(
                                    title=f"✅ {product_type.title()} Mockup Complete!",
                                    description=f"Your **{product_type.replace('_', ' ').title()}** mockup has been posted above!",
                                    color=0x00ff00
                                )
                                await interaction.followup.send(embed=success_embed, ephemeral=True)
                            else:
                                success_embed = discord.Embed(
                                    title=f"✅ {product_type.title()} Mockup Complete!",
                                    description=f"Your **{product_type.replace('_', ' ').title()}** mockup has been created successfully!",
                                    color=0x00ff00
                                )
                                await interaction.followup.send(embed=success_embed, ephemeral=True)
                        else:
                            # SECURITY FIX: Refund credits for failed mockup
                            if self.credit_service:
                                try:
                                    self.credit_service.refund_credits(str(interaction.user.id), interaction.user)
                                    logger.info(f"Refunded credits for failed {product_type} mockup by user {interaction.user.id}")
                                except Exception as refund_error:
                                    logger.error(f"Failed to refund credits for user {interaction.user.id}: {refund_error}")
                            
                            error_msg = result.get('error_message', 'Unknown error')
                            error_embed = discord.Embed(
                                title=f"❌ {product_type.title()} Mockup Failed",
                                description=f"Failed to create mockup: {error_msg}",
                                color=0xff0000
                            )
                            await interaction.followup.send(embed=error_embed, ephemeral=True)
                        return
                        
                    elif status['status'] == 'failed':
                        # SECURITY FIX: Refund credits for failed mockup
                        if self.credit_service:
                            try:
                                self.credit_service.refund_credits(str(interaction.user.id), interaction.user)
                                logger.info(f"Refunded credits for failed {product_type} mockup by user {interaction.user.id}")
                            except Exception as refund_error:
                                logger.error(f"Failed to refund credits for user {interaction.user.id}: {refund_error}")
                        
                        error_msg = status.get('error', 'Mockup generation failed')
                        error_embed = discord.Embed(
                            title=f"❌ {product_type.title()} Mockup Failed",
                            description=f"Error: {error_msg}",
                            color=0xff0000
                        )
                        await interaction.followup.send(embed=error_embed, ephemeral=True)
                        return
                    
                    # Check for unknown status and break to avoid infinite loop
                    elif status['status'] not in ['pending', 'processing']:
                        REDACTED_SECRETf"Unknown status '{status['status']}' for job {request_id}, breaking polling")
                        error_embed = discord.Embed(
                            title=f"⚠️ {product_type.title()} Mockup Status Unknown",
                            description=f"Job status: {status['status']}. Please check if your mockup completed in the background.",
                            color=0xffaa00
                        )
                        await interaction.followup.send(embed=error_embed, ephemeral=True)
                        return
                    
                    await asyncio.sleep(3)  # Poll every 3 seconds
                    poll_count += 1
                
                # Timeout case - SECURITY FIX: Refund credits for timeout
                if self.credit_service:
                    try:
                        self.credit_service.refund_credits(str(interaction.user.id), interaction.user)
                        logger.info(f"Refunded credits for timeout {product_type} mockup by user {interaction.user.id}")
                    except Exception as refund_error:
                        logger.error(f"Failed to refund credits for user {interaction.user.id}: {refund_error}")
                
                elapsed = asyncio.get_event_loop().time() - start_time
                timeout_embed = discord.Embed(
                    title=f"⏰ {product_type.title()} Mockup Timeout",
                    description=f"The mockup is taking longer than expected ({elapsed:.1f}s, {poll_count} polls). It may still complete in the background.",
                    color=0xffaa00
                )
                await interaction.followup.send(embed=timeout_embed, ephemeral=True)
                
            except Exception as e:
                # SECURITY FIX: Refund credits for unexpected errors
                if self.credit_service:
                    try:
                        self.credit_service.refund_credits(str(interaction.user.id), interaction.user)
                        logger.info(f"Refunded credits for error {product_type} mockup by user {interaction.user.id}")
                    except Exception as refund_error:
                        logger.error(f"Failed to refund credits for user {interaction.user.id}: {refund_error}")
                
                logger.error(f"Error in single mockup generation for {product_type}: {e}")
                error_embed = discord.Embed(
                    title=f"❌ {product_type.title()} Mockup Error",
                    description=f"An unexpected error occurred: {str(e)}",
                    color=0xff0000
                )
                await interaction.followup.send(embed=error_embed, ephemeral=True)
                
        return single_mockup_callback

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
                description=f"Creating mockups for: **{description}**\n\nGenerating {len(optimal_products)} mockups sequentially...",
                color=0x00d4aa
            )
            embed.add_field(
                name="Status",
                value="⏳ Starting generation...\n*Note: Mockups are processed one at a time due to API limitations*",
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
            "16:9": ["playmat", "business_card", "mug"],
            "1:1": ["shirt", "hoodie", "pinback_button", "magnet"],  
            "9:16": ["atc", "phone_case", "instant_film"],
            "4:3": ["notebook", "poster", "coasters"]
        }
        return optimal_mappings.get(aspect_ratio, [])
    
    async def _generate_aspect_ratio_mockups(self, interaction: discord.Interaction, 
                                           optimal_products: List[str], description: str):
        """Generate mockups with intelligent load balancing and high-capacity queue management"""
        successful_mockups = []
        failed_mockups = []
        total_products = len(optimal_products)
        
        # Dynamic load balancing parameters
        queue_load_info = await self._assess_queue_load()
        optimized_params = self._calculate_optimal_processing_params(total_products, queue_load_info)
        
        logger.info(f"Starting high-capacity mockup generation for {total_products} products "
                   f"(queue load: {queue_load_info['load_level']}, delay: {optimized_params['base_delay']}s)")
        
        # Send initial batch status with load-aware timing
        await self._send_batch_start_update(interaction, total_products, description, queue_load_info)
        
        # Implement intelligent batching with priority queuing
        if optimized_params['use_priority_batches']:
            successful_mockups, failed_mockups = await self._process_priority_batches(
                interaction, optimal_products, optimized_params
            )
        else:
            successful_mockups, failed_mockups = await self._process_sequential_tasks(
                interaction, optimal_products, optimized_params
            )
        
        logger.info(f"High-capacity mockup generation completed: {len(successful_mockups)} successful, "
                   f"{len(failed_mockups)} failed (load: {queue_load_info['load_level']})")
        
        # Send final status with load context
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
            
            # Generate product mockup using unified queue adapter
            enhanced_queue = get_button_queue_adapter()
            request_id = await enhanced_queue.submit_mockup_request(
                user_id=interaction.user.id,
                user_name=interaction.user.display_name,
                product_category=product_type,
                base_image_bytes=self.image_bytes,
                original_prompt=self.original_prompt,
                aspect_ratio=self.aspect_ratio,
                discord_channel_id=interaction.channel_id
            )
            
            # Wait for mockup completion (sequential processing due to API limitations)
            timeout = 180.0  # 3 minutes timeout to account for queue position
            start_time = asyncio.get_event_loop().time()
            last_update_time = start_time
            
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                current_time = asyncio.get_event_loop().time()
                status = await enhanced_queue.get_request_status(request_id)
                
                if not status:
                    break
                
                if status['status'] == 'completed':
                    result = await enhanced_queue.get_request_result(request_id)
                    return result if result else {"success": False, "error_message": "No result available"}
                elif status['status'] == 'failed':
                    return {"success": False, "error_message": status.get('error', 'Mockup generation failed')}
                
                # Provide periodic status updates (every 30 seconds)
                if current_time - last_update_time >= 30:
                    elapsed = int(current_time - start_time)
                    logger.info(f"{product_type} mockup still processing after {elapsed}s (queue: {status.get('status', 'pending')})")
                    last_update_time = current_time
                
                await asyncio.sleep(3)  # Poll every 3 seconds to reduce system load
            
            # Timeout case
            return {"success": False, "error_message": "Mockup generation timed out"}
            
        except Exception as e:
            logger.error(f"Error in delayed mockup generation for {product_type}: {e}")
            return {"success": False, "error_message": str(e)}
    
    async def _assess_queue_load(self) -> dict:
        """Assess current queue load and system capacity"""
        try:
            # Use button queue adapter for load assessment
            enhanced_queue = get_button_queue_adapter()
            
            # Get queue status
            queue_status = enhanced_queue.get_queue_stats()
            pending_jobs = queue_status.get('current_pending_requests', 0)
            processing_jobs = queue_status.get('current_processing_batches', 0)
            total_active = pending_jobs + processing_jobs
            
            # Determine load level
            if total_active >= 20:
                load_level = "high"
            elif total_active >= 10:
                load_level = "medium"
            else:
                load_level = "low"
            
            return {
                'load_level': load_level,
                'pending_jobs': pending_jobs,
                'processing_jobs': processing_jobs,
                'total_active': total_active,
                'capacity_ratio': min(total_active / 30.0, 1.0)  # Assume 30 is max capacity
            }
        except Exception as e:
            REDACTED_SECRETf"Failed to assess queue load: {e}")
            return {
                'load_level': 'unknown',
                'pending_jobs': 0,
                'processing_jobs': 0,
                'total_active': 0,
                'capacity_ratio': 0.5  # Conservative default
            }
    
    def _calculate_optimal_processing_params(self, product_count: int, queue_load_info: dict) -> dict:
        """Calculate optimal processing parameters based on load and product count"""
        load_level = queue_load_info['load_level']
        capacity_ratio = queue_load_info['capacity_ratio']
        
        # API requires sequential processing - force sequential mode regardless of load
        base_delay = 0.5  # Minimal delay since resource locking prevents API collisions
        max_concurrent = 1  # Always sequential processing due to API limitations
        use_priority_batches = False  # Disable batching due to API constraints
        batch_size = 1
        
        return {
            'base_delay': base_delay,
            'max_concurrent': max_concurrent,
            'use_priority_batches': use_priority_batches,
            'batch_size': batch_size,
            'adaptive_retry': load_level in ["high", "medium"]
        }
    
    async def _process_priority_batches(self, interaction: discord.Interaction, 
                                      optimal_products: List[str], params: dict) -> tuple:
        """Process products in priority-ordered batches for high load scenarios"""
        successful_mockups = []
        failed_mockups = []
        
        # Sort products by priority (fastest first during high load)
        priority_order = self._get_product_priority_order(optimal_products)
        
        # Process in small batches with adaptive delays
        batch_size = params['batch_size']
        base_delay = params['base_delay']
        
        for i in range(0, len(priority_order), batch_size):
            batch = priority_order[i:i + batch_size]
            batch_results = await self._process_batch_with_backoff(
                interaction, batch, base_delay * (i // batch_size + 1), params['adaptive_retry']
            )
            
            for product_type, result in batch_results:
                if result and result.get("success"):
                    successful_mockups.append(product_type)
                else:
                    failed_mockups.append(product_type)
            
            # Progress update for priority batches
            if len(successful_mockups) + len(failed_mockups) >= len(priority_order) // 2:
                await self._send_milestone_update(
                    interaction, len(successful_mockups), 
                    len(successful_mockups) + len(failed_mockups), 
                    len(priority_order)
                )
        
        return successful_mockups, failed_mockups
    
    async def _process_sequential_tasks(self, interaction: discord.Interaction,
                                      optimal_products: List[str], params: dict) -> tuple:
        """Process products sequentially to avoid collisions"""
        successful_mockups = []
        failed_mockups = []
        
        # Process sequentially instead of concurrently to avoid collisions
        base_delay = params['base_delay']
        
        for i, product_type in enumerate(optimal_products):
            try:
                # Wait for previous mockup to complete before starting next
                if i > 0:
                    await asyncio.sleep(base_delay)
                
                logger.info(f"Processing {product_type} mockup ({i+1}/{len(optimal_products)})")
                result = await self._generate_single_mockup_with_delay(interaction, product_type, 0)
                
                if result and result.get("success"):
                    successful_mockups.append(product_type)
                    logger.info(f"Successfully queued {product_type} mockup")
                else:
                    failed_mockups.append(product_type)
                    error_msg = result.get('error_message', 'Unknown error')
                    REDACTED_SECRETf"Failed to queue {product_type} mockup: {error_msg}")
                
                # Milestone updates
                completed_count = i + 1
                if self._should_send_progress_update(completed_count, len(optimal_products)):
                    await self._send_milestone_update(
                        interaction, len(successful_mockups), completed_count, len(optimal_products)
                    )
                        
            except Exception as e:
                logger.error(f"Error generating {product_type} mockup: {e}")
                failed_mockups.append(product_type)
        
        return successful_mockups, failed_mockups
    
    def _get_product_priority_order(self, products: List[str]) -> List[str]:
        """Order products by processing priority (fastest/most reliable first)"""
        # Priority order based on typical processing time and reliability
        priority_map = {
            'sticker': 1,      # Fastest, most reliable
            'pinback_button': 2,
            'magnet': 3,
            'business_card': 4,
            'atc': 5,
            'phone_case': 6,
            'instant_film': 7,
            'mug': 8,
            'notebook': 9,
            'shirt': 10,
            'hoodie': 11,
            'poster': 12,
            'playmat': 13,     # Slowest, most complex
            'coasters': 14
        }
        
        return sorted(products, key=lambda p: priority_map.get(p, 15))
    
    async def _process_batch_with_backoff(self, interaction: discord.Interaction,
                                        batch: List[str], base_delay: float, 
                                        adaptive_retry: bool) -> List[tuple]:
        """Process a batch with intelligent backoff and retry logic"""
        results = []
        
        for i, product_type in enumerate(batch):
            delay = base_delay + (i * 0.5)  # Stagger within batch
            
            # Try with backoff if adaptive retry is enabled
            max_attempts = 2 if adaptive_retry else 1
            
            for attempt in range(max_attempts):
                try:
                    if attempt > 0:
                        # Exponential backoff for retries
                        retry_delay = delay * (2 ** attempt)
                        await asyncio.sleep(retry_delay)
                        logger.info(f"Retrying {product_type} mockup (attempt {attempt + 1})")
                    
                    result = await self._generate_single_mockup_with_delay(
                        interaction, product_type, delay if attempt == 0 else 0
                    )
                    
                    results.append((product_type, result))
                    break  # Success, no need to retry
                    
                except Exception as e:
                    if attempt == max_attempts - 1:  # Last attempt
                        logger.error(f"Failed all attempts for {product_type}: {e}")
                        results.append((product_type, {"success": False, "error_message": str(e)}))
                    else:
                        REDACTED_SECRETf"Attempt {attempt + 1} failed for {product_type}: {e}")
        
        return results
    
    def _should_send_progress_update(self, completed_count: int, total_count: int) -> bool:
        """Determine if a progress update should be sent at this milestone"""
        if total_count <= 2:
            return False  # No progress updates for small batches
        
        # Send updates at 50% and 75% completion for larger batches
        progress_percentage = (completed_count / total_count) * 100
        return progress_percentage >= 50 and completed_count == int(total_count * 0.5) or \
               progress_percentage >= 75 and completed_count == int(total_count * 0.75)

    async def _send_batch_start_update(self, interaction: discord.Interaction,
                                     total_count: int, description: str, 
                                     queue_load_info: dict = None):
        """Send load-aware initial update when batch processing starts"""
        try:
            load_level = queue_load_info.get('load_level', 'unknown') if queue_load_info else 'unknown'
            total_active = queue_load_info.get('total_active', 0) if queue_load_info else 0
            
            # Adaptive messaging based on load
            if load_level == "high":
                title = f"🔄 Queue Busy - Processing {total_count} Mockups"
                status_msg = f"⏳ High load detected ({total_active} active jobs). Using priority processing."
                time_estimate = "~1-3 minutes per mockup"
                color = 0xffa500  # Orange for high load
            elif load_level == "medium":
                title = f"⚡ Processing {total_count} Mockups"
                status_msg = f"🚀 Medium load ({total_active} active jobs). Optimized batching enabled."
                time_estimate = "~30-90 seconds per mockup"
                color = 0x00d4aa  # Teal for medium load
            else:
                title = f"🚀 Sequential Processing - {total_count} Mockups"
                status_msg = f"✨ Low load ({total_active} active jobs). Sequential processing for reliability."
                time_estimate = "~30-60 seconds per mockup"
                color = 0x00ff00  # Green for low load
            
            embed = discord.Embed(
                title=title,
                description=f"Generating mockups for: **{description}**",
                color=color
            )
            embed.add_field(
                name="Queue Status",
                value=status_msg,
                inline=False
            )
            embed.add_field(
                name="Expected Time",
                value=time_estimate,
                inline=True
            )
            embed.add_field(
                name="Load Level",
                value=f"{load_level.title()} ({total_active} jobs)",
                inline=True
            )
            
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            REDACTED_SECRETf"Failed to send batch start update: {e}")

    async def _send_milestone_update(self, interaction: discord.Interaction,
                                   successful_count: int, completed_count: int,
                                   total_count: int):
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
                 image_service: ImageOrchestrationService, image_bytes: bytes, credit_service=None):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "16:9", credit_service)


class EnhancedSquareButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 1:1 square images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes, credit_service=None):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "1:1", credit_service)


class EnhancedPortraitButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 9:16 portrait images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes, credit_service=None):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "9:16", credit_service)


class EnhancedClassicButtonView(EnhancedAspectRatioButtonView):
    """Enhanced button view optimized for 4:3 classic images"""
    
    def __init__(self, original_prompt: str, original_user_id: int, 
                 image_service: ImageOrchestrationService, image_bytes: bytes, credit_service=None):
        super().__init__(original_prompt, original_user_id, image_service, image_bytes, "4:3", credit_service)


def get_enhanced_button_view_for_aspect_ratio(aspect_ratio: str, original_prompt: str, 
                                            original_user_id: int, image_service: ImageOrchestrationService, 
                                            image_bytes: bytes, credit_service=None) -> EnhancedAspectRatioButtonView:
    """
    Factory function to get appropriate enhanced button view for aspect ratio
    
    Args:
        aspect_ratio: Image aspect ratio
        original_prompt: Original image prompt
        original_user_id: User ID
        image_service: Image orchestration service
        image_bytes: Generated image bytes
        credit_service: Credit service for validation (SECURITY FIX)
        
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
    return view_class(original_prompt, original_user_id, image_service, image_bytes, credit_service)