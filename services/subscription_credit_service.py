"""
Subscription Credit Service for Discord Server Subscriptions
Monthly credit allocation based on subscription pricing ($0.15 per generation)
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Tuple, Optional
import discord
from services.database_service import DatabaseService

logger = logging.getLogger(__name__)

class SubscriptionCreditService:
    """Service for managing monthly credits based on Discord subscription roles"""
    
    def __init__(self, database_service: DatabaseService, server_invite_url: str = None):
        self.db = database_service
        self.server_invite_url = server_invite_url or "https://discord.gg/3PVfNfUjgN"
        
        # Credit allocation based on subscription pricing ($0.15 per generation)
        self.subscription_tiers = {
            "super supporter": {
                "tier_name": "Super Supporter",
                "monthly_credits": 67,      # $10 ÷ $0.15 = 66.67 → 67 credits
                "generation_cost": 1,       # 1 credit per generation
                "color": 0xFFD700,         # Gold
                "monthly_cost": "$10"
            },
            "supporter+": {
                "tier_name": "Supporter+",
                "monthly_credits": 33,      # $5 ÷ $0.15 = 33.33 → 33 credits
                "generation_cost": 1,
                "color": 0x9932CC,         # Purple
                "monthly_cost": "$5"
            },
            "supporter": {
                "tier_name": "Supporter",
                "monthly_credits": 27,      # $4 ÷ $0.15 = 26.67 → 27 credits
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
            # Return safe defaults for free tier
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
    
    def can_afford_generation(self, discord_id: str, user: discord.User) -> Tuple[bool, str, int]:
        """Check if user can afford an image generation"""
        try:
            credit_info = self.get_user_credits_info(discord_id, user)
            tier = credit_info["tier"]
            cost = tier["generation_cost"]  # Always 1 credit
            remaining = credit_info["remaining"]
            
            if remaining >= cost:
                return True, f"Generation costs {cost} credit, you have {remaining} remaining", cost
            else:
                tier_name = tier["tier_name"]
                monthly_cost = tier["monthly_cost"]
                
                if tier_name == "Free User":
                    return False, (
                        f"❌ **Subscription Required!**\n\n"
                        f"🎨 **Join our Discord server to subscribe and get monthly credits:**\n"
                        f"• **Supporter** ($4/month): 27 credits\n"
                        f"• **Supporter+** ($5/month): 33 credits\n" 
                        f"• **Super Supporter** ($10/month): 67 credits\n\n"
                        f"🔗 **[Join Our Discord Server]({self.server_invite_url})**\n"
                        f"💡 *Look for the subscription options in the server!*"
                    ), cost
                else:
                    next_reset = credit_info["next_reset"]
                    days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                    
                    return False, (
                        f"❌ No credits remaining this month!\n"
                        f"💎 **{tier_name}** ({monthly_cost}/month): {credit_info['used_this_month']}/{credit_info['monthly_allowance']} used\n"
                        f"📅 Credits reset in **{days_until_reset} days** ({next_reset.strftime('%B %d')})"
                    ), cost
                    
        except Exception as e:
            logger.error(f"Error checking generation affordability: {e}")
            return False, "Error checking credits", 1
    
    def deduct_credits(self, discord_id: str, user: discord.User) -> bool:
        """Deduct credits for an image generation"""
        try:
            can_afford, message, cost = self.can_afford_generation(discord_id, user)
            
            if not can_afford:
                return False
            
            # Deduct credits from database
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) + cost
            self.db.db.session.commit()
            
            remaining = self.get_user_credits_info(discord_id, user)["remaining"]
            logger.info(f"Deducted {cost} credit from user {discord_id}. {remaining} remaining.")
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
                        "**Supporter** ($4/month): 27 monthly credits\n"
                        "**Supporter+** ($5/month): 33 monthly credits\n"
                        "**Super Supporter** ($10/month): 67 monthly credits\n\n"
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
                    "• Based on $0.15 per generation cost"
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