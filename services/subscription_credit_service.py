"""
Subscription Credit Service for Discord Server Subscriptions
Monthly credit allocation based on subscription pricing ($0.07 per generation)
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Tuple, Optional
import discord
from services.database_service import DatabaseService
from services.database_context_manager import with_db_context, ensure_db_context, with_atomic_transaction
from models import db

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
                "tier_name": "Free Creator",
                "monthly_credits": 10,      # Increased to 10 free credits per month
                "generation_cost": 1,
                "color": 0x00D4AA,         # Bright teal instead of gray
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
                db.session.commit()
            
            # Reset free sticker count if it's a new month
            current_month_start = self._get_month_start()
            if not db_user.free_stickers_reset or current_month_start > db_user.free_stickers_reset:
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = current_month_start
                db.session.commit()
            
            # Check if user has exceeded free tier limit (15 stickers per month - increased!)
            free_limit = 15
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
        # Ensure timezone is preserved
        result = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if date.tzinfo and not result.tzinfo:
            result = result.replace(tzinfo=date.tzinfo)
        elif not result.tzinfo:
            result = result.replace(tzinfo=timezone.utc)
        return result
    
    def _should_reset_monthly_credits(self, user_record) -> bool:
        """Check if monthly credits should be reset"""
        if not hasattr(user_record, 'monthly_credits_reset') or not user_record.monthly_credits_reset:
            return True
            
        current_month_start = self._get_month_start()
        last_reset_month_start = self._get_month_start(user_record.monthly_credits_reset)
        
        return current_month_start > last_reset_month_start
    
    def _check_weekly_bonus_eligibility(self, db_user, tier_info: Dict) -> Tuple[bool, int]:
        """Check if user is eligible for weekly bonus credits (first month only)"""
        if tier_info["tier_name"] != "Free User":
            return False, 0  # Only for free users
            
        now = datetime.now(timezone.utc)
        
        # Only during first month of account
        account_age_days = (now - db_user.created_at).days
        if account_age_days > 30:
            return False, 0  # After first month
            
        # Check if already claimed 4 weekly bonuses (max for first month)
        bonus_count = getattr(db_user, 'weekly_bonus_claimed_count', 0) or 0
        if bonus_count >= 4:
            return False, 0  # Max bonuses reached
            
        # Check if a week has passed since last claim
        last_claim = getattr(db_user, 'last_weekly_bonus_claim', None)
        if last_claim:
            days_since_claim = (now - last_claim).days
            if days_since_claim < 7:
                return False, 0  # Too soon
                
        return True, 2  # Eligible for 2 bonus credits
    
    def _get_achievements_definitions(self) -> Dict:
        """Define all available achievements"""
        return {
            "first_generation": {
                "name": "🎨 First Creation",
                "description": "Created your first image",
                "reward_credits": 3,
                "emoji": "🎨"
            },
            "streak_3": {
                "name": "🔥 3-Day Streak", 
                "description": "Logged in for 3 consecutive days",
                "reward_credits": 2,
                "emoji": "🔥"
            },
            "streak_7": {
                "name": "⚡ Week Warrior",
                "description": "Logged in for 7 consecutive days", 
                "reward_credits": 5,
                "emoji": "⚡"
            },
            "streak_14": {
                "name": "💎 Two Week Champion",
                "description": "Logged in for 14 consecutive days",
                "reward_credits": 10,
                "emoji": "💎"
            },
            "generations_10": {
                "name": "🚀 Creative Explorer",
                "description": "Generated 10 images",
                "reward_credits": 3,
                "emoji": "🚀"
            },
            "generations_25": {
                "name": "🌟 Art Enthusiast", 
                "description": "Generated 25 images",
                "reward_credits": 5,
                "emoji": "🌟"
            },
            "generations_50": {
                "name": "👑 Master Creator",
                "description": "Generated 50 images", 
                "reward_credits": 10,
                "emoji": "👑"
            },
            "referral_1": {
                "name": "🤝 Community Builder",
                "description": "Referred your first friend",
                "reward_credits": 5,
                "emoji": "🤝"
            }
        }
    
    def _check_daily_login_bonus(self, db_user) -> Tuple[bool, int, str]:
        """Check if user is eligible for daily login bonus"""
        now = datetime.now(timezone.utc)
        today = now.date()
        
        # Check if already claimed today
        last_bonus = getattr(db_user, 'last_daily_bonus', None)
        if last_bonus and last_bonus.date() == today:
            return False, 0, "Already claimed today"
            
        # Calculate streak bonus
        streak = getattr(db_user, 'daily_login_streak', 0) or 0
        
        if streak >= 14:
            bonus = 3  # Premium bonus for 2+ week streaks
            message = f"🔥 STREAK MASTER! Day {streak + 1} bonus"
        elif streak >= 7:
            bonus = 2  # Good bonus for 1+ week streaks
            message = f"⚡ Week Warrior! Day {streak + 1} bonus"
        elif streak >= 3:
            bonus = 1  # Small bonus for 3+ day streaks
            message = f"🔥 Building streak! Day {streak + 1} bonus"
        else:
            bonus = 1  # Base daily bonus
            message = f"☀️ Good morning! Daily login bonus"
            
        return True, bonus, message
    
    @with_db_context 
    def claim_daily_bonus(self, discord_id: str, user: discord.User) -> Tuple[bool, str]:
        """Claim daily login bonus and update streak"""
        try:
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            eligible, bonus_amount, message = self._check_daily_login_bonus(db_user)
            
            if not eligible:
                return False, "❌ Daily bonus already claimed today! Come back tomorrow 😊"
            
            now = datetime.now(timezone.utc)
            yesterday = now - timedelta(days=1)
            
            # Update streak
            last_bonus = getattr(db_user, 'last_daily_bonus', None)
            current_streak = getattr(db_user, 'daily_login_streak', 0) or 0
            
            if last_bonus and last_bonus.date() == yesterday.date():
                # Consecutive day - continue streak
                new_streak = current_streak + 1
            else:
                # Start new streak
                new_streak = 1
                
            # Update user data
            db_user.daily_login_streak = new_streak
            db_user.longest_login_streak = max(getattr(db_user, 'longest_login_streak', 0) or 0, new_streak)
            db_user.last_daily_bonus = now
            
            # Award bonus credits
            db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - bonus_amount
            db.session.commit()
            
            # Check for streak achievements
            achievement_msg = self._check_and_award_achievements(db_user, discord_id, user)
            
            full_message = f"🎉 **{message}**\n✨ Earned **{bonus_amount}** credits!\n🔥 Current streak: **{new_streak}** days"
            
            if achievement_msg:
                full_message += f"\n\n{achievement_msg}"
                
            logger.info(f"User {discord_id} claimed daily bonus: {bonus_amount} credits, streak: {new_streak}")
            return True, full_message
            
        except Exception as e:
            logger.error(f"Error claiming daily bonus: {e}")
            return False, "❌ Error claiming daily bonus. Please try again!"
    
    def _check_and_award_achievements(self, db_user, discord_id: str, user: discord.User) -> str:
        """Check and award any new achievements"""
        try:
            achievements_def = self._get_achievements_definitions()
            current_achievements = getattr(db_user, 'achievements_earned', None) or []
            if isinstance(current_achievements, str):
                import json
                current_achievements = json.loads(current_achievements) if current_achievements else []
            elif not isinstance(current_achievements, list):
                current_achievements = []
                
            new_achievements = []
            total_bonus = 0
            
            # Check streak achievements
            streak = getattr(db_user, 'daily_login_streak', 0) or 0
            if streak >= 14 and 'streak_14' not in current_achievements:
                new_achievements.append('streak_14')
            elif streak >= 7 and 'streak_7' not in current_achievements:
                new_achievements.append('streak_7')
            elif streak >= 3 and 'streak_3' not in current_achievements:
                new_achievements.append('streak_3')
            
            # Check generation achievements
            total_gens = getattr(db_user, 'total_generations', 0) or 0
            if total_gens >= 50 and 'generations_50' not in current_achievements:
                new_achievements.append('generations_50')
            elif total_gens >= 25 and 'generations_25' not in current_achievements:
                new_achievements.append('generations_25')
            elif total_gens >= 10 and 'generations_10' not in current_achievements:
                new_achievements.append('generations_10')
            elif total_gens >= 1 and 'first_generation' not in current_achievements:
                new_achievements.append('first_generation')
            
            # Check referral achievements
            referral_count = getattr(db_user, 'referral_count', 0) or 0
            if referral_count >= 1 and 'referral_1' not in current_achievements:
                new_achievements.append('referral_1')
            
            # Award new achievements
            if new_achievements:
                for achievement_id in new_achievements:
                    achievement = achievements_def[achievement_id]
                    current_achievements.append(achievement_id)
                    total_bonus += achievement['reward_credits']
                
                # Update database
                db_user.achievements_earned = current_achievements
                db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - total_bonus
                db.session.commit()
                
                # Build achievement message
                achievement_msgs = []
                for achievement_id in new_achievements:
                    ach = achievements_def[achievement_id]
                    achievement_msgs.append(f"{ach['emoji']} **{ach['name']}** (+{ach['reward_credits']} credits)")
                
                return f"🏆 **ACHIEVEMENT UNLOCKED!**\n" + "\n".join(achievement_msgs)
            
            return ""
            
        except Exception as e:
            logger.error(f"Error checking achievements: {e}")
            return ""
    
    @with_db_context
    def track_generation(self, discord_id: str, user: discord.User) -> str:
        """Track a generation and check for achievements"""
        try:
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            # Increment total generations
            total_gens = getattr(db_user, 'total_generations', 0) or 0
            db_user.total_generations = total_gens + 1
            
            # Check for first generation bonus
            first_gen_bonus = getattr(db_user, 'first_generation_bonus', False)
            bonus_message = ""
            
            if not first_gen_bonus and total_gens == 0:  # First ever generation
                db_user.first_generation_bonus = True
                db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - 3  # 3 credit welcome bonus
                bonus_message = "\n🎉 **WELCOME BONUS!** +3 credits for your first creation!"
            
            db.session.commit()
            
            # Check for achievements
            achievement_msg = self._check_and_award_achievements(db_user, discord_id, user)
            
            return bonus_message + ("\n" + achievement_msg if achievement_msg else "")
            
        except Exception as e:
            logger.error(f"Error tracking generation: {e}")
            return ""
    
    def _generate_referral_code(self, discord_id: str) -> str:
        """Generate a unique referral code for a user"""
        import hashlib
        # Create a short, unique code based on user ID
        hash_input = f"ref_{discord_id}_{discord_id[-4:]}"
        code_hash = hashlib.md5(hash_input.encode()).hexdigest()[:6].upper()
        return f"BEE{code_hash}"
    
    @with_db_context
    def get_referral_code(self, discord_id: str, user: discord.User) -> str:
        """Get or generate user's referral code"""
        try:
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            referral_code = getattr(db_user, 'referral_code', None)
            
            if not referral_code:
                # Generate new referral code
                referral_code = self._generate_referral_code(discord_id)
                db_user.referral_code = referral_code
                db.session.commit()
                
            return referral_code
            
        except Exception as e:
            logger.error(f"Error getting referral code: {e}")
            return self._generate_referral_code(discord_id)
    
    @with_db_context 
    def use_referral_code(self, new_user_id: str, new_username: str, referral_code: str) -> Tuple[bool, str]:
        """Use a referral code when joining the server"""
        try:
            # Check if user already has referral
            new_user = self.db.get_or_create_user(new_user_id, new_username)
            if getattr(new_user, 'referred_by', None):
                return False, "❌ You've already used a referral code!"
            
            # Find referrer by referral code
            referrer = self.db.session.query(self.db.User).filter_by(referral_code=referral_code).first()
            if not referrer:
                return False, "❌ Invalid referral code! Please check and try again."
                
            if referrer.discord_id == new_user_id:
                return False, "❌ You cannot use your own referral code!"
            
            # Register the referral
            new_user.referred_by = referrer.discord_id
            
            # Give bonuses to both users
            new_user.monthly_credits_used = (new_user.monthly_credits_used or 0) - 5  # 5 credits for new user
            
            referrer.referral_count = (getattr(referrer, 'referral_count', 0) or 0) + 1
            referrer.monthly_credits_used = (referrer.monthly_credits_used or 0) - 5  # 5 credits for referrer
            
            db.session.commit()
            
            # Check for achievements for referrer
            achievement_msg = self._check_and_award_achievements(referrer, referrer.discord_id, None)
            
            logger.info(f"Referral code {referral_code} used: {new_user_id} referred by {referrer.discord_id}")
            
            return True, (
                f"🎉 **Welcome to the community!**\n\n"
                f"✨ You've been referred by **{referrer.username}**!\n"
                f"🎁 Both of you earned **5 bonus credits**!\n\n"
                f"🌟 Use `/credits` to see your rewards\n"
                f"🚀 Start creating with `/image` commands!"
                + (f"\n\n{achievement_msg}" if achievement_msg else "")
            )
            
        except Exception as e:
            logger.error(f"Error using referral code: {e}")
            return False, "❌ Error processing referral code. Please try again."
    
    @with_db_context
    def claim_weekly_bonus(self, discord_id: str, user: discord.User) -> Tuple[bool, str]:
        """Claim weekly bonus credits for free tier users in first month"""
        try:
            tier_info = self.get_user_subscription_tier(user)
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            eligible, bonus_amount = self._check_weekly_bonus_eligibility(db_user, tier_info)
            
            if not eligible:
                return False, "❌ No weekly bonus available. Check back later!"
                
            # Initialize bonus tracking if needed
            if not hasattr(db_user, 'weekly_bonus_claimed_count') or db_user.weekly_bonus_claimed_count is None:
                db_user.weekly_bonus_claimed_count = 0
                
            # Claim the bonus by reducing used credits (effectively adding available credits)
            db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - bonus_amount
            db_user.weekly_bonus_claimed_count += 1
            db_user.last_weekly_bonus_claim = datetime.now(timezone.utc)
            db.session.commit()
            
            remaining_bonuses = 4 - db_user.weekly_bonus_claimed_count
            
            logger.info(f"User {discord_id} claimed weekly bonus: {bonus_amount} credits")
            return True, (
                f"🎉 **Weekly Bonus Claimed!**\n"
                f"✨ Added {bonus_amount} credits to your account\n"
                f"🗓️ {remaining_bonuses} weekly bonuses remaining this month"
            )
            
        except Exception as e:
            logger.error(f"Error claiming weekly bonus: {e}")
            return False, "❌ Error claiming bonus. Please try again."
    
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
                db.session.commit()
            
            # Reset monthly credits if it's a new month
            if self._should_reset_monthly_credits(db_user):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                db.session.commit()
                logger.info(f"Reset monthly credits for user {discord_id}")
            
            # Calculate remaining credits
            monthly_allowance = tier_info["monthly_credits"]
            used_this_month = db_user.monthly_credits_used or 0
            remaining_credits = max(0, monthly_allowance - used_this_month)
            
            # Calculate next reset (first day of next month)
            next_month = current_month_start + timedelta(days=32)
            next_reset = self._get_month_start(next_month)
            
            # Check weekly bonus eligibility
            weekly_bonus_eligible, weekly_bonus_amount = self._check_weekly_bonus_eligibility(db_user, tier_info)
            
            return {
                "tier": tier_info,
                "monthly_allowance": monthly_allowance,
                "used_this_month": used_this_month,
                "remaining": remaining_credits,
                "reset_date": db_user.monthly_credits_reset,
                "next_reset": next_reset,
                "has_credits": remaining_credits > 0,
                "weekly_bonus_eligible": weekly_bonus_eligible,
                "weekly_bonus_amount": weekly_bonus_amount,
                "weekly_bonuses_claimed": getattr(db_user, 'weekly_bonus_claimed_count', 0) or 0
            }
            
        except Exception as e:
            logger.error(f"Error getting credit info for user {discord_id}: {e}")
            return self._get_default_credits_info()
    
    def _get_default_credits_info(self) -> Dict:
        """Return safe defaults for free tier"""
        tier_info = self.subscription_tiers["free"]
        return {
            "tier": tier_info,
            "monthly_allowance": 10,  # Updated to reflect improved free tier
            "used_this_month": 0,
            "remaining": 10,
            "reset_date": datetime.now(timezone.utc),
            "next_reset": self._get_month_start(datetime.now(timezone.utc) + timedelta(days=32)),
            "has_credits": True,
            "weekly_bonus_eligible": True,
            "weekly_bonus_amount": 2,
            "weekly_bonuses_claimed": 0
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
            
            if tier_name == "Free Creator":
                next_reset = credit_info["next_reset"]
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                # Check if they can claim daily bonus
                daily_eligible, daily_amount, daily_msg = self._check_daily_login_bonus(self.db.get_or_create_user(discord_id, user.display_name))
                
                message = f"🎨 **Hey Creative Soul!** You've used your {credit_info['monthly_allowance']} monthly credits!\n\n"
                
                # Encourage daily bonus if available
                if daily_eligible:
                    message += f"🌟 **GOOD NEWS!** Claim your daily bonus now!\n• Use `/daily-bonus` to get {daily_amount} credits\n• Keep your streak going! 🔥\n\n"
                
                message += (
                    f"💡 **More ways to earn FREE credits:**\n"
                    f"• 🌅 Daily login bonuses (up to 3 credits/day!)\n"
                    f"• 🏆 Unlock achievements for bonus credits\n"
                    f"• 🤝 Refer friends for 5 credits each\n\n"
                    f"🚀 **Ready to create without limits?**\n"
                    f"• **Supporter** ($4/month): 57 credits + perks\n"
                    f"• **Supporter+** ($5/month): 71 credits + more perks\n" 
                    f"• **Super Supporter** ($10/month): 143 credits + VIP status\n\n"
                    f"📅 Your credits reset in **{days_until_reset} days**! 🎉\n"
                    f"🔗 **[Level up your creativity here!]({self.server_invite_url})**"
                )
                return False, message, cost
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
    
    @with_atomic_transaction
    def deduct_credits(self, discord_id: str, user: discord.User, command_type: str = "standard") -> bool:
        """
        Deduct credits for an image generation (SECURITY FIX: No double checking)
        This method assumes can_afford_generation has already been called.
        """
        try:
            # SECURITY FIX: Don't call can_afford_generation again, just get cost and deduct
            cost = self._get_command_cost(command_type, user)
            
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            # Handle free tier sticker usage separately
            if command_type == "sticker":
                tier = self.get_user_subscription_tier(user)
                if tier["tier_name"] == "Free User":
                    # Increment free sticker usage counter
                    if not hasattr(db_user, 'free_stickers_used_this_month'):
                        db_user.free_stickers_used_this_month = 0
                    db_user.free_stickers_used_this_month = (db_user.free_stickers_used_this_month or 0) + 1
                    # SECURITY FIX: No manual commit - atomic transaction decorator handles it
                    logger.info(f"Free tier user {discord_id} used 1 free sticker. Total used: {db_user.free_stickers_used_this_month}")
                    return True
            
            # Deduct credits from database for paid users or standard commands
            if cost > 0:
                db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) + cost
                # SECURITY FIX: No manual commit - atomic transaction decorator handles it
            
            # For admin users, we track usage but don't limit based on remaining credits
            if self.is_admin(user):
                achievement_msg = ""
                if command_type != "sticker":
                    achievement_msg = self.track_generation(discord_id, user)
                logger.info(f"Admin {user.name} used {cost} credit for {command_type} (usage tracking only). Total used: {db_user.monthly_credits_used}")
                return True, achievement_msg if achievement_msg else ""
            
            # Track generation and check for achievements/bonuses (except for stickers and free tier specials)
            achievement_msg = ""
            if command_type != "sticker":
                achievement_msg = self.track_generation(discord_id, user)
            
            if cost > 0:
                remaining = self.get_user_credits_info(discord_id, user)["remaining"]
                logger.info(f"Deducted {cost} credit from user {discord_id} for {command_type}. {remaining} remaining.")
            else:
                logger.info(f"User {discord_id} used free {command_type} service.")
            
            # Return achievement message if any
            return True, achievement_msg if achievement_msg else ""
            
        except Exception as e:
            logger.error(f"Error deducting credits: {e}")
            return False, ""
    
    @with_atomic_transaction
    def refund_credits(self, discord_id: str, user: discord.User, command_type: str = "standard") -> bool:
        """Refund credits when image generation fails (SECURITY FIX)"""
        try:
            cost = self._get_command_cost(command_type, user)
            
            if cost <= 0:
                return True  # Nothing to refund
            
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            # Handle free tier sticker refunds separately
            if command_type == "sticker":
                tier = self.get_user_subscription_tier(user)
                if tier["tier_name"] == "Free User":
                    # Decrement free sticker usage counter
                    if hasattr(db_user, 'free_stickers_used_this_month') and db_user.free_stickers_used_this_month > 0:
                        db_user.free_stickers_used_this_month = (db_user.free_stickers_used_this_month or 0) - 1
                        # SECURITY FIX: No manual commit - atomic transaction decorator handles it
                        logger.info(f"Refunded free sticker for user {discord_id}. Total used: {db_user.free_stickers_used_this_month}")
                    return True
            
            # Refund credits by reducing used credits
            db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - cost
            # SECURITY FIX: No manual commit - atomic transaction decorator handles it
            
            logger.info(f"Refunded {cost} credit to user {discord_id} for failed {command_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error refunding credits: {e}")
            return False
    
    @with_atomic_transaction
    def atomic_check_and_deduct_credits(self, discord_id: str, user: discord.User, command_type: str = "standard") -> Tuple[bool, str, int]:
        """
        Atomically check if user can afford generation AND deduct credits in single transaction
        CRITICAL SECURITY FIX: Prevents any race conditions or bypasses
        
        Returns:
            Tuple of (success, message, cost)
        """
        try:
            # Admin bypass with tracking
            if self.is_admin(user):
                cost = self._get_command_cost(command_type, user)
                self._init_admin_user(discord_id, user.display_name)
                
                # Track admin usage but don't limit
                db_user = self.db.get_or_create_user(discord_id, user.display_name)
                if cost > 0:
                    db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) + cost
                
                return True, f"Admin bypass: Generation costs {cost} credit (unlimited for admin)", cost
            
            cost = self._get_command_cost(command_type, user)
            
            # Get user's current credit information
            db_user = self.db.get_or_create_user(discord_id, user.display_name)
            
            # Initialize monthly credit tracking if not exists
            now = datetime.now(timezone.utc)
            current_month_start = self._get_month_start(now)
            
            if not hasattr(db_user, 'monthly_credits_used') or db_user.monthly_credits_used is None:
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
            
            # Reset monthly credits if it's a new month
            if self._should_reset_monthly_credits(db_user):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                logger.info(f"Reset monthly credits for user {discord_id}")
            
            # Get subscription tier and calculate remaining credits
            tier_info = self.get_user_subscription_tier(user)
            monthly_allowance = tier_info["monthly_credits"]
            used_this_month = db_user.monthly_credits_used or 0
            remaining_credits = max(0, monthly_allowance - used_this_month)
            
            # Special handling for free tier stickers
            if command_type == "sticker" and tier_info["tier_name"] == "Free User":
                return self._atomic_handle_free_sticker_usage(db_user, discord_id, user)
            
            # ATOMIC CHECK: Verify user has enough credits
            if remaining_credits < cost:
                # User doesn't have enough credits - generate appropriate error message
                next_reset = current_month_start + timedelta(days=32)
                next_reset = self._get_month_start(next_reset)
                days_until_reset = (next_reset - now).days
                
                if tier_info["tier_name"] == "Free Creator":
                    # Check if they can claim daily bonus
                    daily_eligible, daily_amount, daily_msg = self._check_daily_login_bonus(db_user)
                    
                    message = f"🎨 **Hey Creative Soul!** You've used your {monthly_allowance} monthly credits!\n\n"
                    
                    if daily_eligible:
                        message += f"🌟 **GOOD NEWS!** Claim your daily bonus now!\n• Use `/daily-bonus` to get {daily_amount} credits\n• Keep your streak going! 🔥\n\n"
                    
                    message += (
                        f"💡 **More ways to earn FREE credits:**\n"
                        f"• 🌅 Daily login bonuses (up to 3 credits/day!)\n"
                        f"• 🏆 Unlock achievements for bonus credits\n"
                        f"• 🤝 Refer friends for 5 credits each\n\n"
                        f"🚀 **Ready to create without limits?**\n"
                        f"• **Supporter** ($4/month): 57 credits + perks\n"
                        f"• **Supporter+** ($5/month): 71 credits + more perks\n" 
                        f"• **Super Supporter** ($10/month): 143 credits + VIP status\n\n"
                        f"📅 Your credits reset in **{days_until_reset} days**! 🎉\n"
                        f"🔗 **[Level up your creativity here!]({self.server_invite_url})**"
                    )
                else:
                    message = (
                        f"❌ No credits remaining this month!\n"
                        f"💎 **{tier_info['tier_name']}** ({tier_info['monthly_cost']}/month): {used_this_month}/{monthly_allowance} used\n"
                        f"📅 Credits reset in **{days_until_reset} days** ({next_reset.strftime('%B %d')})\n\n"
                        f"💰 **Need more credits?** Contact an admin to purchase additional credits!"
                    )
                
                return False, message, cost
            
            # ATOMIC DEDUCT: User has enough credits, deduct them NOW
            db_user.monthly_credits_used = used_this_month + cost
            
            # Track generation and check for achievements (except for stickers)
            achievement_msg = ""
            if command_type != "sticker":
                # Increment total generations
                total_gens = getattr(db_user, 'total_generations', 0) or 0
                db_user.total_generations = total_gens + 1
                
                # Check for first generation bonus
                first_gen_bonus = getattr(db_user, 'first_generation_bonus', False)
                if not first_gen_bonus and total_gens == 0:
                    db_user.first_generation_bonus = True
                    db_user.monthly_credits_used = db_user.monthly_credits_used - 3  # 3 credit welcome bonus
                    achievement_msg = "\n🎉 **WELCOME BONUS!** +3 credits for your first creation!"
                
                # Check for achievements
                achievement_msg += self._check_and_award_achievements(db_user, discord_id, user)
            
            remaining_after = remaining_credits - cost
            success_message = f"✅ Deducted {cost} credit. {remaining_after} remaining."
            if achievement_msg:
                success_message += achievement_msg
                
            logger.info(f"Atomically deducted {cost} credit from user {discord_id} for {command_type}. {remaining_after} remaining.")
            return True, success_message, cost
            
        except Exception as e:
            logger.error(f"Error in atomic credit check and deduct: {e}")
            return False, "Error processing credits", 1
    
    def _atomic_handle_free_sticker_usage(self, db_user, discord_id: str, user: discord.User) -> Tuple[bool, str, int]:
        """Handle sticker usage for free tier users atomically"""
        try:
            # Initialize free sticker usage tracking if not exists
            if not hasattr(db_user, 'free_stickers_used_this_month'):
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = self._get_month_start()
            
            # Reset free sticker count if it's a new month
            current_month_start = self._get_month_start()
            if not db_user.free_stickers_reset or current_month_start > db_user.free_stickers_reset:
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = current_month_start
            
            # Check if user has exceeded free tier limit
            free_limit = 15
            used_this_month = db_user.free_stickers_used_this_month or 0
            
            if used_this_month >= free_limit:
                next_reset = current_month_start + timedelta(days=32)
                next_reset = self._get_month_start(next_reset)
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                message = (
                    f"❌ **Free tier sticker limit reached!**\n\n"
                    f"🏷️ You've used **{used_this_month}/{free_limit}** free stickers this month\n"
                    f"📅 Limit resets in **{days_until_reset} days** ({next_reset.strftime('%B %d')})\n\n"
                    f"🚀 **Subscribe for unlimited stickers at reduced cost:**\n"
                    f"• **Supporter** ($4/month): Stickers at 1¢ each\n"
                    f"• **Supporter+** ($5/month): Stickers at 1¢ each\n"
                    f"• **Super Supporter** ($10/month): Stickers at 1¢ each\n\n"
                    f"🔗 **[Join Our Discord Server]({self.server_invite_url})**"
                )
                return False, message, 0
            
            # ATOMIC DEDUCT: Increment free sticker usage
            db_user.free_stickers_used_this_month = used_this_month + 1
            remaining_free = free_limit - (used_this_month + 1)
            
            logger.info(f"Atomically used free sticker for user {discord_id}. {remaining_free} remaining.")
            return True, f"Free sticker created! {remaining_free} free stickers remaining this month", 0
            
        except Exception as e:
            logger.error(f"Error handling atomic free sticker usage: {e}")
            return False, "Error checking free sticker allowance", 0
    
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
            if tier["tier_name"] == "Free Creator":
                # Get daily bonus info
                db_user = self.db.get_or_create_user(str(user.id), user.display_name)
                daily_eligible, daily_amount, daily_msg = self._check_daily_login_bonus(db_user)
                streak = getattr(db_user, 'daily_login_streak', 0) or 0
                total_gens = getattr(db_user, 'total_generations', 0) or 0
                
                if credit_info['remaining'] > 0:
                    embed.add_field(
                        name="💎 Your Creative Power",
                        value=f"**{credit_info['remaining']} credits** ready to create magic! ✨\n*{total_gens} masterpieces created so far!*",
                        inline=False
                    )
                else:
                    embed.add_field(
                        name="🎨 Creative Energy Status", 
                        value=f"You've created **{total_gens} amazing images** this month!\n*Time to recharge your creative energy! 🔋*",
                        inline=False
                    )
                
                # Daily bonus status
                if daily_eligible:
                    embed.add_field(
                        name="🌟 Daily Bonus Ready!",
                        value=f"**{daily_msg}** - Get **{daily_amount} credits** now!\n🔥 Current streak: **{streak} days**\nUse `/daily-bonus` to claim!",
                        inline=False
                    )
                elif streak > 0:
                    embed.add_field(
                        name="🔥 Streak Master!",
                        value=f"Amazing **{streak}-day streak!** Come back tomorrow for more bonus credits!",
                        inline=False
                    )
                
                # Show weekly bonus info for free users
                if credit_info.get('weekly_bonus_eligible', False):
                    embed.add_field(
                        name="🎁 Weekly Bonus Available!",
                        value=f"Claim **{credit_info.get('weekly_bonus_amount', 0)} bonus credits** this week!\nUse `/claim-weekly-bonus` command",
                        inline=False
                    )
                elif credit_info.get('weekly_bonuses_claimed', 0) < 4:
                    remaining = 4 - credit_info.get('weekly_bonuses_claimed', 0)
                    embed.add_field(
                        name="🎁 New Creator Bonuses",
                        value=f"**{remaining}** weekly bonuses remaining in your first month!\n*Welcome to the creative community! 🎨*",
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
            if tier["tier_name"] == "Free Creator":
                embed.add_field(
                    name="🚀 Level Up Your Creativity!",
                    value=(
                        "🌟 **Supporter** ($4/month): 57 credits + unlimited stickers\n"
                        "⭐ **Supporter+** ($5/month): 71 credits + premium features\n"
                        "💎 **Super Supporter** ($10/month): 143 credits + VIP status\n\n"
                        "🎁 **Current Free Creator benefits:**\n"
                        "• 10 monthly credits + 15 stickers\n"
                        "• Daily login bonuses (up to 3/day!)\n"
                        "• Achievement rewards & first creation bonus\n"
                        "• Referral bonuses (5 credits per friend!)"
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
                name="✨ How to Maximize Your Credits",
                value=(
                    "🎨 **1 credit = 1 amazing creation**\n"
                    "🔄 **Monthly reset:** Fresh credits every 1st\n"
                    "🌅 **Daily bonuses:** Login for up to 3 credits/day\n"
                    "🏆 **Achievements:** Earn bonus credits for milestones\n"
                    "🤝 **Referrals:** 5 credits for each friend you bring\n"
                    "🎁 **First creation bonus:** Extra 3 credits welcome gift"
                ),
                inline=False
            )
            
            embed.set_footer(text="🎨 Keep creating amazing art! You're doing fantastic! ✨")
            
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
            db.session.commit()
    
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
            db.session.commit()
            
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
            db.session.commit()
            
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