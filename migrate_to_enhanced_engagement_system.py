#!/usr/bin/env python3
"""
Comprehensive database migration for the Enhanced Engagement Credit System.

This migration adds all the new columns needed for:
- Daily login bonuses and streak tracking
- Achievement system
- Enhanced engagement features
- Referral system
- Weekly bonus tracking

Run this script to upgrade to the new highly engaging credit system.
"""

import os
import sys
import logging
from datetime import datetime, timezone
from sqlalchemy import text, inspect
from dotenv import load_dotenv

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import db, User
from main import app

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_column_exists(engine, table_name, column_name):
    """Check if a column exists in the table"""
    inspector = inspect(engine)
    columns = inspector.get_columns(table_name)
    return any(col['name'] == column_name for col in columns)

def add_engagement_columns():
    """Add all engagement system columns to the User table"""
    
    with app.app_context():
        engine = db.engine
        
        try:
            # Define all new columns needed
            new_columns = [
                # Weekly bonus tracking
                ("weekly_bonus_claimed_count", "INTEGER DEFAULT 0"),
                ("last_weekly_bonus_claim", "TIMESTAMP DEFAULT NULL"),
                
                # Daily engagement tracking
                ("daily_login_streak", "INTEGER DEFAULT 0"),
                ("longest_login_streak", "INTEGER DEFAULT 0"),
                ("last_daily_bonus", "TIMESTAMP DEFAULT NULL"),
                ("total_generations", "INTEGER DEFAULT 0"),
                
                # Achievement tracking
                ("achievements_earned", "JSONB DEFAULT '[]'"),
                ("first_generation_bonus", "BOOLEAN DEFAULT FALSE"),
                
                # Referral system
                ("referred_by", "VARCHAR(20) DEFAULT NULL"),
                ("referral_count", "INTEGER DEFAULT 0"),
                ("referral_bonus_credits", "INTEGER DEFAULT 0")
            ]
            
            columns_added = []
            columns_skipped = []
            
            for column_name, column_def in new_columns:
                if not check_column_exists(engine, 'users', column_name):
                    with engine.connect() as conn:
                        conn.execute(text(f"ALTER TABLE users ADD COLUMN {column_name} {column_def}"))
                        conn.commit()
                        columns_added.append(column_name)
                        logger.info(f"Added {column_name} column")
                else:
                    columns_skipped.append(column_name)
                    logger.info(f"Column {column_name} already exists, skipping")
            
            if columns_added:
                logger.info(f"Successfully added {len(columns_added)} new columns: {', '.join(columns_added)}")
            
            if columns_skipped:
                logger.info(f"Skipped {len(columns_skipped)} existing columns: {', '.join(columns_skipped)}")
                
            logger.info("Enhanced engagement system migration completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Migration failed: {e}")
            return False

def main():
    """Run the comprehensive engagement system migration"""
    logger.info("Starting Enhanced Engagement Credit System migration...")
    
    if add_engagement_columns():
        logger.info("Migration completed successfully!")
        print("\n🎉 Enhanced Engagement Credit System migration completed successfully!")
        print("\n✨ Your bot now has incredible engagement features:")
        print("\n🆓 Massive Free Tier Improvements:")
        print("   • 10 monthly credits (up from 0!)")
        print("   • 15 monthly stickers (up from 3!)")
        print("   • Renamed to 'Free Creator' tier")
        print("\n🌅 Daily Login System:")
        print("   • Daily bonuses up to 3 credits/day")
        print("   • Streak bonuses for consecutive days")
        print("   • Streak tracking and leaderboard potential")
        print("\n🏆 Achievement System:")
        print("   • First Creation: +3 credits welcome bonus")
        print("   • Streak achievements: 3, 7, 14 day bonuses")
        print("   • Generation milestones: 10, 25, 50 image rewards")
        print("   • Community Builder: referral achievement")
        print("\n🤝 Referral System:")
        print("   • 5 credits for referrer + referred user")
        print("   • Automatic welcome messages")
        print("   • Community growth incentives")
        print("\n📅 Weekly Bonuses:")
        print("   • 2 credits/week for new users (first month)")
        print("   • Welcome period engagement")
        print("\n🎮 New Commands Available:")
        print("   • /daily-bonus - Claim daily login bonus")
        print("   • /claim-weekly-bonus - Weekly bonus for new users") 
        print("   • /refer @friend - Refer friends for mutual bonuses")
        print("   • /credits - Enhanced status display")
        print("\n💬 Enhanced Messaging:")
        print("   • Positive, encouraging language throughout")
        print("   • Achievement celebrations")
        print("   • Helpful hints for earning more credits")
        print("\n📊 Free Tier Monthly Potential:")
        print("   • Base: 10 credits + 15 stickers")
        print("   • Daily bonuses: up to 90+ credits/month")
        print("   • Achievements: 20+ bonus credits")
        print("   • Referrals: 5+ credits per friend")
        print("   • Weekly bonuses: 8 credits (first month)")
        print("   • Total possible: 130+ credits/month for engaged free users!")
        print("\n🎯 Result: Users can now properly demo and engage with your service!")
    else:
        logger.error("Migration failed!")
        print("\n❌ Migration failed. Please check the logs and database connectivity.")
        sys.exit(1)

if __name__ == "__main__":
    main()