#!/usr/bin/env python3
"""
Database migration script to add missing sticker tracking columns to users table.
Run this script to add the free_stickers_used_this_month and free_stickers_reset columns.
"""

import os
import psycopg2
from datetime import datetime, timezone

def migrate_database():
    """Add missing sticker columns to users table"""
    
    # Get database URL from environment
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("ERROR: DATABASE_URL environment variable not set")
        return False
    
    # Fix postgres:// URL format if needed
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    
    try:
        # Connect to database
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'users' 
            AND column_name IN ('free_stickers_used_this_month', 'free_stickers_reset');
        """)
        
        existing_columns = [row[0] for row in cursor.fetchall()]
        
        # Add missing columns
        if 'free_stickers_used_this_month' not in existing_columns:
            print("Adding free_stickers_used_this_month column...")
            cursor.execute("""
                ALTER TABLE users 
                ADD COLUMN free_stickers_used_this_month INTEGER DEFAULT 0;
            """)
            print("✓ Added free_stickers_used_this_month column")
        else:
            print("✓ free_stickers_used_this_month column already exists")
        
        if 'free_stickers_reset' not in existing_columns:
            print("Adding free_stickers_reset column...")
            cursor.execute("""
                ALTER TABLE users 
                ADD COLUMN free_stickers_reset TIMESTAMP WITH TIME ZONE DEFAULT NOW();
            """)
            print("✓ Added free_stickers_reset column")
        else:
            print("✓ free_stickers_reset column already exists")
        
        # Commit changes
        conn.commit()
        print("\n✅ Database migration completed successfully!")
        
        return True
        
    except Exception as e:
        print(f"❌ Database migration failed: {e}")
        if 'conn' in locals():
            conn.rollback()
        return False
        
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("🚀 Starting database migration for sticker tracking columns...")
    success = migrate_database()
    exit(0 if success else 1)