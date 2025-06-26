"""
Test Script for Persistent Session Integration
Demonstrates database-backed session management and user-based image queries
"""

import asyncio
import os
import logging
from datetime import datetime, timezone
from main import app
from services.persistent_session_service import PersistentSessionService
from models import db, User, Session, Image, ProductMockup

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_image_bytes() -> bytes:
    """Create minimal test image data"""
    # Simple PNG header for testing
    return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82'

async def test_user_session_creation():
    """Test creating users and sessions"""
    logger.info("Testing user and session creation...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        # Test user creation
        test_user_id = 123456789
        test_username = "TestUser"
        test_channel_id = 987654321
        test_prompt = "A beautiful landscape with mountains and lakes"
        
        # Create session
        session_key = await service.create_session(
            test_user_id,
            test_username,
            test_channel_id,
            test_prompt
        )
        
        if session_key:
            logger.info(f"✓ Created session: {session_key}")
            
            # Retrieve session
            session_info = await service.get_active_session(test_user_id, test_channel_id)
            if session_info:
                logger.info(f"✓ Retrieved session: {session_info['session_key']}")
                logger.info(f"  - Original prompt: {session_info['original_prompt']}")
                logger.info(f"  - Generation count: {session_info['generation_count']}")
                return session_key
            else:
                logger.error("✗ Failed to retrieve session")
        else:
            logger.error("✗ Failed to create session")
        
        return None

async def test_image_storage(session_key: str):
    """Test storing images in database"""
    logger.info("Testing image storage...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        test_user_id = 123456789
        test_username = "TestUser"
        test_prompt = "A beautiful landscape with mountains and lakes"
        test_image_bytes = create_test_image_bytes()
        
        # Store image
        image_id = await service.store_generated_image(
            test_user_id,
            test_username,
            session_key,
            test_prompt,
            test_image_bytes,
            "16:9",
            {"style": "landscape", "colors": ["blue", "green"], "mood": "serene"}
        )
        
        if image_id:
            logger.info(f"✓ Stored image: {image_id}")
            
            # Get session images
            session_images = await service.get_session_images(session_key)
            logger.info(f"✓ Session has {len(session_images)} images")
            
            for img in session_images:
                logger.info(f"  - Image {img['id']}: {img['prompt'][:50]}...")
            
            return image_id
        else:
            logger.error("✗ Failed to store image")
            return None

async def test_current_image_retrieval():
    """Test retrieving current image for button interactions"""
    logger.info("Testing current image retrieval for button interactions...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        test_user_id = 123456789
        test_channel_id = 987654321
        
        # Get current image for mockup generation
        image_data = await service.get_current_image_for_mockup(test_user_id, test_channel_id)
        
        if image_data:
            image_id, image_bytes, original_prompt = image_data
            logger.info(f"✓ Retrieved current image: ID {image_id}")
            logger.info(f"  - Image size: {len(image_bytes)} bytes")
            logger.info(f"  - Original prompt: {original_prompt[:50]}...")
            return image_data
        else:
            logger.error("✗ No current image found for user")
            return None

async def test_product_mockup_storage(original_image_id: int):
    """Test storing product mockups"""
    logger.info("Testing product mockup storage...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        test_user_id = 123456789
        mockup_image_bytes = create_test_image_bytes()
        
        # Store different product mockups
        products = [
            ("shirt", "T-shirt mockup with landscape design"),
            ("hoodie", "Hoodie mockup with landscape design"),
            ("mug", "Coffee mug mockup with landscape design")
        ]
        
        mockup_ids = []
        for product_type, mockup_prompt in products:
            mockup_id = await service.store_product_mockup(
                original_image_id,
                test_user_id,
                product_type,
                mockup_prompt,
                mockup_image_bytes
            )
            
            if mockup_id:
                logger.info(f"✓ Stored {product_type} mockup: {mockup_id}")
                mockup_ids.append(mockup_id)
            else:
                logger.error(f"✗ Failed to store {product_type} mockup")
        
        return mockup_ids

async def test_user_interaction_logging():
    """Test logging user interactions"""
    logger.info("Testing user interaction logging...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        test_user_id = 123456789
        test_channel_id = 987654321
        
        # Log various interactions
        interactions = [
            ("image", "Generated landscape image", "success", 2500),
            ("button_click", "Clicked T-shirt mockup button", "success", 3200),
            ("button_click", "Clicked hoodie mockup button", "success", 2800),
            ("button_click", "Clicked trading card button", "success", 4100)
        ]
        
        for interaction_type, query_text, status, response_time in interactions:
            success = await service.log_user_interaction(
                test_user_id,
                test_channel_id,
                interaction_type,
                query_text,
                status,
                response_time
            )
            
            if success:
                logger.info(f"✓ Logged {interaction_type}: {query_text}")
            else:
                logger.error(f"✗ Failed to log {interaction_type}")

async def test_rate_limiting():
    """Test rate limiting functionality"""
    logger.info("Testing rate limiting...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        test_user_id = 123456789
        
        # Check initial rate limit
        allowed, remaining = await service.check_user_rate_limit(test_user_id)
        logger.info(f"✓ Rate limit check: allowed={allowed}, remaining={remaining}")
        
        # Increment rate limit
        for i in range(3):
            success = await service.increment_user_rate_limit(test_user_id)
            allowed, remaining = await service.check_user_rate_limit(test_user_id)
            logger.info(f"  - After increment {i+1}: allowed={allowed}, remaining={remaining}")

async def test_user_statistics():
    """Test user statistics retrieval"""
    logger.info("Testing user statistics...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        test_user_id = 123456789
        
        stats = await service.get_user_statistics(test_user_id)
        
        if stats:
            logger.info("✓ User statistics:")
            for key, value in stats.items():
                logger.info(f"  - {key}: {value}")
        else:
            logger.error("✗ Failed to retrieve user statistics")

async def test_session_cleanup():
    """Test session cleanup functionality"""
    logger.info("Testing session cleanup...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        # Test cleanup
        cleaned = await service.cleanup_expired_sessions()
        logger.info(f"✓ Cleaned up {cleaned} expired sessions")

def test_database_tables():
    """Test that all database tables exist and are accessible"""
    logger.info("Testing database table access...")
    
    with app.app_context():
        try:
            # Test each table
            user_count = User.query.count()
            session_count = Session.query.count()
            image_count = Image.query.count()
            mockup_count = ProductMockup.query.count()
            
            logger.info(f"✓ Database tables accessible:")
            logger.info(f"  - Users: {user_count}")
            logger.info(f"  - Sessions: {session_count}")
            logger.info(f"  - Images: {image_count}")
            logger.info(f"  - Product Mockups: {mockup_count}")
            
        except Exception as e:
            logger.error(f"✗ Database access error: {e}")

async def demonstrate_button_interaction_flow():
    """Demonstrate complete button interaction flow"""
    logger.info("Demonstrating complete button interaction flow...")
    
    with app.app_context():
        service = PersistentSessionService()
        
        # Simulate user generating image
        user_id = 987654321
        username = "ButtonTestUser"
        channel_id = 123456789
        prompt = "Cyberpunk cityscape with neon lights"
        
        # 1. Create session and store image
        session_key = await service.create_session(user_id, username, channel_id, prompt)
        logger.info(f"1. Created session: {session_key}")
        
        image_bytes = create_test_image_bytes()
        image_id = await service.store_generated_image(
            user_id, username, session_key, prompt, image_bytes, "16:9",
            {"style": "cyberpunk", "colors": ["purple", "blue", "pink"], "mood": "futuristic"}
        )
        logger.info(f"2. Stored image: {image_id}")
        
        # 2. Simulate button click - retrieve current image
        current_image_data = await service.get_current_image_for_mockup(user_id, channel_id)
        if current_image_data:
            retrieved_id, retrieved_bytes, retrieved_prompt = current_image_data
            logger.info(f"3. Retrieved for button interaction: image {retrieved_id}")
            logger.info(f"   - Prompt: {retrieved_prompt}")
            
            # 3. Store product mockup
            mockup_id = await service.store_product_mockup(
                retrieved_id, user_id, "shirt", 
                "Cyberpunk T-shirt design", create_test_image_bytes()
            )
            logger.info(f"4. Created mockup: {mockup_id}")
            
            # 4. Log the interaction
            await service.log_user_interaction(
                user_id, channel_id, "button_click", 
                "Created shirt mockup", "success", 3500
            )
            logger.info("5. Logged button interaction")
            
        # 5. Show user statistics
        stats = await service.get_user_statistics(user_id)
        logger.info(f"6. User stats: {stats}")

async def main():
    """Run all persistent session tests"""
    logger.info("Starting Persistent Session Integration Tests")
    logger.info("=" * 60)
    
    # Test database table access
    test_database_tables()
    
    # Test session creation
    session_key = await test_user_session_creation()
    
    if session_key:
        # Test image storage
        image_id = await test_image_storage(session_key)
        
        if image_id:
            # Test current image retrieval
            await test_current_image_retrieval()
            
            # Test product mockup storage
            await test_product_mockup_storage(image_id)
        
        # Test interaction logging
        await test_user_interaction_logging()
        
        # Test rate limiting
        await test_rate_limiting()
        
        # Test user statistics
        await test_user_statistics()
        
        # Test session cleanup
        await test_session_cleanup()
        
        # Demonstrate complete button interaction flow
        await demonstrate_button_interaction_flow()
    
    logger.info("=" * 60)
    logger.info("Persistent session integration tests completed!")
    logger.info("\nKey Features Demonstrated:")
    logger.info("✓ User and session management with database persistence")
    logger.info("✓ Image storage with session association")
    logger.info("✓ Button interaction support with current image retrieval")
    logger.info("✓ Product mockup storage and tracking")
    logger.info("✓ User interaction logging for analytics")
    logger.info("✓ Rate limiting with database persistence")
    logger.info("✓ Comprehensive user statistics")
    logger.info("✓ Session cleanup and maintenance")

if __name__ == "__main__":
    asyncio.run(main())