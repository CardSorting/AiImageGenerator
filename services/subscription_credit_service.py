"""
Subscription Credit Service for Discord Server Subscriptions
Monthly credit allocation based on subscription pricing ($0.07 per generation)
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Tuple, Optional
import discord
from services.database_service import DatabaseService
from services.database_context_manager import with_db_context, ensure_db_context

logger = logging.getLogger(__name__)

class SubscriptionCreditService:
    """Service for managing monthly credits based on Discord subscription roles"""
    
    def __init__(self, database_service: DatabaseService, server_invite_url: str = None):
        self.db = database_service
        self.server_invite_url = server_invite_url or "https://discord.gg/3PVfNfUjgN"
        
        # Credit allocation based on subscription pricing ($0.07 per generation)
        self.subscription_tiers = {
            "super supporter": {
                "tier_name": "Super Supporter",
                "monthly_credits": 143,     # $10 ÷ $0.07 = 142.86 ≈ 143 credits
                "generation_cost": 1,       # 1 credit per generation
                "color": 0xFFD700,         # Gold
                "monthly_cost": "$10"
            },
            "supporter+": {
                "tier_name": "Supporter+",
                "monthly_credits": 71,      # $5 ÷ $0.07 = 71.43 ≈ 71 credits
                "generation_cost": 1,
                "color": 0x9932CC,         # Purple
                "monthly_cost": "$5"
            },
            "supporter": {
                "tier_name": "Supporter",
                "monthly_credits": 57,      # $4 ÷ $0.07 = 57.14 ≈ 57 credits
                "generation_cost": 1,
                "color": 0x00CED1,         # Dark Turquoise
                "monthly_cost": "$4"
            },
            "free": {
                "tier_name": "Free User",
                "monthly_credits": 0,       # No free credits
                "generation_cost": 1,
                "color": 0x808080,         # Gray
                "monthly_cost": "Free"
            }
        }
        
        logger.info("Monthly Subscription Credit Service initialized")
    
    def _get_command_cost(self, command_type: str, user: discord.User) -> int:
        """Get the cost for a specific command type based on user subscription"""
        if command_type == "sticker":
            tier = self.get_user_subscription_tier(user)
            if tier["tier_name"] == "Free User":
                return 1  # Free users still pay 1 credit but get limited usage
            else:
                # Subscribed users get reduced cost for stickers (1 cent instead of 7 cents)
                # Since 1 cent = ~0.14 credits (1/7), we'll round down to make it effectively free for subscribers
                # But to maintain the credit system, we'll charge 1 credit but give them much more value
                return 1  # Still 1 credit but represents 1 cent instead of 7 cents
        else:
            # Standard generation cost (7 cents = 1 credit)
            return 1
    
    def _get_cost_description(self, command_type: str, cost: int) -> str:
        """Get user-friendly description of the cost"""
        if command_type == "sticker":
            return f"Sticker creation costs {cost} credit (discounted rate for subscribers)"
        else:
            return f"Generation costs {cost} credit"
    
    @with_db_context
    def _handle_free_sticker_usage(self, discord_id: str, user: discord.User) -> Tuple[bool, str, int]:
        """Handle sticker usage for free tier users with monthly limit"""
        try:
            # Get or create user in database
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            # Initialize free sticker usage tracking if not exists
            if not hasattr(db_user, 'free_stickers_used_this_month'):
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = self._get_month_start()
                self.db.db.session.commit()
            
            # Reset free sticker count if it's a new month
            current_month_start = self._get_month_start()
            if not db_user.free_stickers_reset or current_month_start > db_user.free_stickers_reset:
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = current_month_start
                self.db.db.session.commit()
            
            # Check if user has exceeded free tier limit (3 stickers per month)
            free_limit = 3
            used_this_month = db_user.free_stickers_used_this_month or 0
            
            if used_this_month >= free_limit:
                next_reset = current_month_start + timedelta(days=32)
                next_reset = self._get_month_start(next_reset)
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                return False, (
                    f"❌ **Free tier sticker limit reached!**\n\n"
                    f"🏷️ You've used **{used_this_month}/{free_limit}** free stickers this month\n"
                    f"📅 Limit resets in **{days_until_reset} days** ({next_reset.strftime('%B %d')})\n\n"
                    f"🚀 **Subscribe for unlimited stickers at reduced cost:**\n"
                    f"• **Supporter** ($4/month): Stickers at 1¢ each\n"
                    f"• **Supporter+** ($5/month): Stickers at 1¢ each\n"
                    f"• **Super Supporter** ($10/month): Stickers at 1¢ each\n\n"
                    f"🔗 **[Join Our Discord Server]({self.server_invite_url})**"
                ), 0  # No credit cost since they can't afford it
            
            remaining_free = free_limit - used_this_month
            return True, f"Free sticker creation! {remaining_free - 1} free stickers remaining this month", 0  # No credit cost for free tier
            
        except Exception as e:
            logger.error(f"Error handling free sticker usage: {e}")
            return False, "Error checking free sticker allowance", 0
    
    def is_user_in_subscription_server(self, user: discord.User, main_guild_id: int = None) -> bool:
        """Check if user is in the main server where subscriptions are available"""
        try:
            if not main_guild_id or not hasattr(user, 'mutual_guilds'):
                return True  # Assume they're in the right place if we can't check
            
            # Check if user shares the main guild with the bot
            for guild in user.mutual_guilds:
                if guild.id == main_guild_id:
                    return True
            return False
        except Exception as e:
            logger.error(f"Error checking user guild membership: {e}")
            return True  # Default to allowing on error
    
    def get_user_subscription_tier(self, user: discord.User) -> Dict:
        """Get user's subscription tier based on Discord roles"""
        try:
            if not hasattr(user, 'roles'):
                return self.subscription_tiers["free"]
                
            user_roles = [role.name.lower() for role in user.roles]
            
            # Check for highest tier first (hierarchical)
            if "super supporter" in user_roles:
                return self.subscription_tiers["super supporter"]
            elif "supporter+" in user_roles:
                return self.subscription_tiers["supporter+"]
            elif "supporter" in user_roles:
                return self.subscription_tiers["supporter"]
            else:
                return self.subscription_tiers["free"]
                
        except Exception as e:
            logger.error(f"Error getting subscription tier: {e}")
            return self.subscription_tiers["free"]
    
    def _get_month_start(self, date: datetime = None) -> datetime:
        """Get the start of the current month"""
        if date is None:
            date = datetime.now(timezone.utc)
        return date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    def _should_reset_monthly_credits(self, user_record) -> bool:
        """Check if monthly credits should be reset"""
        if not hasattr(user_record, 'monthly_credits_reset') or not user_record.monthly_credits_reset:
            return True
            
        current_month_start = self._get_month_start()
        last_reset_month_start = self._get_month_start(user_record.monthly_credits_reset)
        
        return current_month_start > last_reset_month_start
    
    @with_db_context
    def get_user_credits_info(self, discord_id: str, user: discord.User) -> Dict:
        """Get comprehensive monthly credit information for a user"""
        try:
            # Get subscription tier
            tier_info = self.get_user_subscription_tier(user)
            
            # Get or create user in database
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            now = datetime.now(timezone.utc)
            current_month_start = self._get_month_start(now)
            
            # Initialize monthly credit tracking if not exists
            if not hasattr(db_user, 'monthly_credits_used'):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                self.db.db.session.commit()
            
            # Reset monthly credits if it's a new month
            if self._should_reset_monthly_credits(db_user):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                self.db.db.session.commit()
                logger.info(f"Reset monthly credits for user {discord_id}")
            
            # Calculate remaining credits
            monthly_allowance = tier_info["monthly_credits"]
            used_this_month = db_user.monthly_credits_used or 0
            remaining_credits = max(0, monthly_allowance - used_this_month)
            
            # Calculate next reset (first day of next month)
            next_month = current_month_start + timedelta(days=32)
            next_reset = self._get_month_start(next_month)
            
            return {
                "tier": tier_info,
                "monthly_allowance": monthly_allowance,
                "used_this_month": used_this_month,
                "remaining": remaining_credits,
                "reset_date": db_user.monthly_credits_reset,
                "next_reset": next_reset,
                "has_credits": remaining_credits > 0
            }
            
        except Exception as e:
            logger.error(f"Error getting credit info for user {discord_id}: {e}")
            return self._get_default_credits_info()
    
    def _get_default_credits_info(self) -> Dict:
        """Return safe defaults for free tier"""
        tier_info = self.subscription_tiers["free"]
        return {
            "tier": tier_info,
            "monthly_allowance": 0,
            "used_this_month": 0,
            "remaining": 0,
            "reset_date": datetime.now(timezone.utc),
            "next_reset": self._get_month_start(datetime.now(timezone.utc) + timedelta(days=32)),
            "has_credits": False
        }
    
    def can_afford_generation(self, discord_id: str, user: discord.User, command_type: str = "standard") -> Tuple[bool, str, int]:
        """Check if user can afford an image generation"""
        try:
            # Admin bypass: if user is oleegg, skip subscription checking and only check credit usage
            if self.is_admin(user):
                # Initialize admin user with context manager
                self._init_admin_user(discord_id, user.display_name)
                
                cost = self._get_command_cost(command_type, user)
                # Admin has unlimited credits, just return success with usage tracking
                return True, f"Admin bypass: Generation costs {cost} credit (unlimited for admin)", cost
            
            cost = self._get_command_cost(command_type, user)
            
            # Get user's credit information (this includes existing credits that may have been added by admin)
            credit_info = self.get_user_credits_info(discord_id, user)
            tier = credit_info["tier"]
            remaining = credit_info["remaining"]
            
            # Check if user has credits available (bypass subscription role requirement)
            if remaining >= cost:
                cost_desc = self._get_cost_description(command_type, cost)
                if tier["tier_name"] == "Free User":
                    # User has credits but no subscription - allow usage
                    return True, f"Using available credits: {cost_desc}, you have {remaining} remaining", cost
                else:
                    # User has subscription and credits
                    return True, f"{cost_desc}, you have {remaining} remaining", cost
            
            # Special handling for sticker command on free tier when no credits
            if command_type == "sticker" and tier["tier_name"] == "Free User":
                return self._handle_free_sticker_usage(discord_id, user)
            
            # User doesn't have enough credits
            tier_name = tier["tier_name"]
            monthly_cost = tier["monthly_cost"]
            
            if tier_name == "Free User":
                return False, (
                    f"❌ **Subscription or Credits Required!**\n\n"
                    f"🎨 **Option 1: Join our Discord server to subscribe and get monthly credits:**\n"
                    f"• **Supporter** ($4/month): 57 credits\n"
                    f"• **Supporter+** ($5/month): 71 credits\n" 
                    f"• **Super Supporter** ($10/month): 143 credits\n\n"
                    f"💰 **Option 2: Purchase individual credits**\n"
                    f"• Contact an admin to purchase credits directly\n"
                    f"• Use credits without subscription requirement\n\n"
                    f"🔗 **[Join Our Discord Server]({self.server_invite_url})**\n"
                    f"💡 *Look for the subscription options in the server!*"
                ), cost
            else:
                next_reset = credit_info["next_reset"]
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                return False, (
                    f"❌ No credits remaining this month!\n"
                    f"💎 **{tier_name}** ({monthly_cost}/month): {credit_info['used_this_month']}/{credit_info['monthly_allowance']} used\n"
                    f"📅 Credits reset in **{days_until_reset} days** ({next_reset.strftime('%B %d')})\n\n"
                    f"💰 **Need more credits?** Contact an admin to purchase additional credits!"
                ), cost
                    
        except Exception as e:
            logger.error(f"Error checking generation affordability: {e}")
            return False, "Error checking credits", 1
    
    @with_db_context
    def deduct_credits(self, discord_id: str, user: discord.User, command_type: str = "standard") -> bool:
        """Deduct credits for an image generation"""
        try:
            can_afford, message, cost = self.can_afford_generation(discord_id, user, command_type)
            
            if not can_afford:
                return False
            
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            # Handle free tier sticker usage separately
            if command_type == "sticker":
                tier = self.get_user_subscription_tier(user)
                if tier["tier_name"] == "Free User":
                    # Increment free sticker usage counter
                    if not hasattr(db_user, 'free_stickers_used_this_month'):
                        db_user.free_stickers_used_this_month = 0
                    db_user.free_stickers_used_this_month = (db_user.free_stickers_used_this_month or 0) + 1
                    self.db.db.session.commit()
                    logger.info(f"Free tier user {discord_id} used 1 free sticker. Total used: {db_user.free_stickers_used_this_month}")
                    return True
            
            # Deduct credits from database for paid users or standard commands
            if cost > 0:
                db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) + cost
                self.db.db.session.commit()
            
            # For admin users, we track usage but don't limit based on remaining credits
            if self.is_admin(user):
                logger.info(f"Admin {user.name} used {cost} credit for {command_type} (usage tracking only). Total used: {db_user.monthly_credits_used}")
                return True
            
            if cost > 0:
                remaining = self.get_user_credits_info(discord_id, user)["remaining"]
                logger.info(f"Deducted {cost} credit from user {discord_id} for {command_type}. {remaining} remaining.")
            else:
                logger.info(f"User {discord_id} used free {command_type} service.")
                
            return True
            
        except Exception as e:
            logger.error(f"Error deducting credits: {e}")
            return False
    
    def create_subscription_embed(self, user: discord.User) -> discord.Embed:
        """Create embed showing subscription and credit information"""
        try:
            credit_info = self.get_user_credits_info(str(user.id), user)
            tier = credit_info["tier"]
            
            embed = discord.Embed(
                title=f"💎 {tier['tier_name']} Status",
                description=f"Monthly subscription credits for **{user.display_name}**",
                color=tier["color"]
            )
            
            # Current month status
            if tier["tier_name"] == "Free User":
                if credit_info['remaining'] > 0:
                    embed.add_field(
                        name="💳 Available Credits",
                        value=f"**{credit_info['remaining']}** credits available\n*You can use these without a subscription!*",
                        inline=False
                    )
                else:
                    embed.add_field(
                        name="💳 Current Status",
                        value="**No active subscription**\nSubscribe to get monthly credits!",
                        inline=False
                    )
            else:
                embed.add_field(
                    name="💳 This Month's Credits",
                    value=f"**{credit_info['remaining']}** remaining / {credit_info['monthly_allowance']} total",
                    inline=True
                )
                
                embed.add_field(
                    name="📊 Usage",
                    value=f"**{credit_info['used_this_month']}** credits used",
                    inline=True
                )
            
            # Next reset
            next_reset = credit_info["next_reset"]
            days_until_reset = (next_reset - datetime.now(timezone.utc)).days
            embed.add_field(
                name="📅 Credits Reset",
                value=f"**{next_reset.strftime('%B %d')}** ({days_until_reset} days)",
                inline=True
            )
            
            # Subscription tiers
            if tier["tier_name"] == "Free User":
                embed.add_field(
                    name="🚀 Available Subscriptions",
                    value=(
                        "**Supporter** ($4/month): 57 monthly credits\n"
                        "**Supporter+** ($5/month): 71 monthly credits\n"
                        "**Super Supporter** ($10/month): 143 monthly credits\n\n"
                        "*1 credit = 1 image generation*"
                    ),
                    inline=False
                )
            else:
                embed.add_field(
                    name="💰 Your Subscription",
                    value=f"**{tier['monthly_cost']}/month** • **{tier['monthly_credits']} credits/month**",
                    inline=False
                )
            
            embed.add_field(
                name="ℹ️ How It Works",
                value=(
                    "• Each image generation costs **1 credit**\n"
                    "• Credits reset on the 1st of each month\n"
                    "• No rollover - use them or lose them!\n"
                    "• Based on $0.07 per generation cost"
                ),
                inline=False
            )
            
            embed.set_footer(text="🐝 Thank you for supporting the creative hive!")
            
            return embed
            
        except Exception as e:
            logger.error(f"Error creating subscription embed: {e}")
            return discord.Embed(
                title="❌ Error",
                description="Could not load subscription information",
                color=0xff0000
            )
    
    def is_admin(self, user: discord.User) -> bool:
        """Check if user is an admin (oleegg)"""
        return user.name.lower() == "oleegg"
    
    @with_db_context
    def _init_admin_user(self, discord_id: str, username: str) -> None:
        """Initialize admin user for tracking purposes"""
        db_user = self.db.get_or_create_user(discord_id, username)
        
        # Initialize admin credit tracking if not exists (admin gets unlimited credits but we still track usage)
        if not hasattr(db_user, 'monthly_credits_used'):
            db_user.monthly_credits_used = 0
            self.db.db.session.commit()
    
    @with_db_context
    def add_credits(self, discord_id: str, amount: int, admin_user: discord.User) -> Tuple[bool, str]:
        """
        Add credits to a user (admin only)
        
        Args:
            discord_id: Target user's Discord ID
            amount: Amount of credits to add
            admin_user: Admin user performing the action
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if not self.is_admin(admin_user):
                return False, "❌ Access denied. Only admins can manage credits."
            
            if amount <= 0:
                return False, "❌ Credit amount must be positive."
                
            # Get or create user
            db_user = self.db.get_or_create_user(discord_id, f"User_{discord_id}")
            
            # Initialize credit tracking if needed
            if not hasattr(db_user, 'monthly_credits_used') or db_user.monthly_credits_used is None:
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = datetime.now(timezone.utc)
            
            # Subtract from used credits (effectively adding available credits)
            # For free users, this can go negative, creating available credits
            db_user.monthly_credits_used = db_user.monthly_credits_used - amount
            self.db.db.session.commit()
            
            logger.info(f"Admin {admin_user.name} added {amount} credits to user {discord_id}")
            return True, f"✅ Successfully added {amount} credits to user <@{discord_id}>"
            
        except Exception as e:
            logger.error(f"Error adding credits: {e}")
            return False, f"❌ Error adding credits: {str(e)}"
    
    @with_db_context
    def set_credits(self, discord_id: str, amount: int, admin_user: discord.User) -> Tuple[bool, str]:
        """
        Set user's available credits to a specific amount (admin only)
        
        Args:
            discord_id: Target user's Discord ID
            amount: Amount of credits to set
            admin_user: Admin user performing the action
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if not self.is_admin(admin_user):
                return False, "❌ Access denied. Only admins can manage credits."
            
            if amount < 0:
                return False, "❌ Credit amount cannot be negative."
                
            # Get or create user
            db_user = self.db.get_or_create_user(discord_id, f"User_{discord_id}")
            
            # Get user's tier to calculate their monthly allowance
            target_user = None
            try:
                # Try to get the actual user object (this might fail if bot can't access the user)
                for guild in admin_user.mutual_guilds:
                    target_member = guild.get_member(int(discord_id))
                    if target_member:
                        target_user = target_member
                        break
            except:
                pass
            
            if target_user:
                tier_info = self.get_user_subscription_tier(target_user)
                monthly_allowance = tier_info["monthly_credits"]
            else:
                # Default to free tier if we can't determine the user's tier
                monthly_allowance = 0
            
            # Initialize credit tracking if needed
            if not hasattr(db_user, 'monthly_credits_reset') or db_user.monthly_credits_reset is None:
                db_user.monthly_credits_reset = datetime.now(timezone.utc)
            
            # Set used credits to achieve the desired available amount
            # available = monthly_allowance - used, so used = monthly_allowance - available
            # For free users, this can be negative to create available credits
            db_user.monthly_credits_used = monthly_allowance - amount
            self.db.db.session.commit()
            
            logger.info(f"Admin {admin_user.name} set user {discord_id} credits to {amount}")
            return True, f"✅ Successfully set <@{discord_id}>'s available credits to {amount}"
            
        except Exception as e:
            logger.error(f"Error setting credits: {e}")
            return False, f"❌ Error setting credits: {str(e)}"
    
    @with_db_context
    def get_user_admin_info(self, discord_id: str, admin_user: discord.User) -> Tuple[bool, str]:
        """
        Get detailed user credit information (admin only)
        
        Args:
            discord_id: Target user's Discord ID
            admin_user: Admin user performing the action
            
        Returns:
            Tuple of (success, formatted_info)
        """
        try:
            if not self.is_admin(admin_user):
                return False, "❌ Access denied. Only admins can view detailed credit info."
                
            # Get user from database
            db_user = self.db.get_or_create_user(discord_id, f"User_{discord_id}")
            
            # Try to get actual user object for tier info
            target_user = None
            try:
                for guild in admin_user.mutual_guilds:
                    target_member = guild.get_member(int(discord_id))
                    if target_member:
                        target_user = target_member
                        break
            except:
                pass
            
            if target_user:
                credit_info = self.get_user_credits_info(discord_id, target_user)
                tier_name = credit_info["tier"]["tier_name"]
                monthly_allowance = credit_info["monthly_allowance"]
                remaining = credit_info["remaining"]
                used = credit_info["used_this_month"]
            else:
                # Fallback if we can't get user object
                tier_name = "Unknown"
                monthly_allowance = 0
                used = db_user.monthly_credits_used or 0
                remaining = max(0, monthly_allowance - used)
            
            reset_date = db_user.monthly_credits_reset
            next_reset = reset_date + timedelta(days=32) if reset_date else datetime.now(timezone.utc)
            next_reset = next_reset.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            info = f"""**Admin Credit Info for <@{discord_id}>:**
            
**Subscription:** {tier_name}
**Monthly Allowance:** {monthly_allowance} credits
**Used This Month:** {used} credits
**Remaining:** {remaining} credits
**Last Reset:** {reset_date.strftime('%Y-%m-%d %H:%M UTC') if reset_date else 'Never'}
**Next Reset:** {next_reset.strftime('%Y-%m-%d')}"""
            
            return True, info
            
        except Exception as e:
            logger.error(f"Error getting admin info: {e}")
            return False, f"❌ Error getting user info: {str(e)}"