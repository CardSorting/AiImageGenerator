#!/usr/bin/env python3
"""
Demonstration of improved separation of concerns in the image service architecture.
This script shows how the refactored services work independently and together.
"""

import asyncio
import logging
from typing import Dict, Any

# Configure logging for demonstration
logging.basicConfig(level=logging.INFO, format='%(name)s - %(levelname)s - %(message)s')

# Mock services for demonstration (in real usage, these would use actual APIs)
class MockImageGenerationService:
    """Mock version of ImageGenerationService for demonstration"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def generate_new_image(self, prompt: str, aspect_ratio: str = "16:9") -> Dict[str, Any]:
        """Mock image generation"""
        self.logger.info(f"Generating {aspect_ratio} image: {prompt[:50]}...")
        
        # Simulate API call delay
        await asyncio.sleep(0.1)
        
        return {
            'image_bytes': b'mock_image_data',
            'prompt': prompt,
            'revised_prompt': f"Enhanced: {prompt}",
            'aspect_ratio': aspect_ratio,
            'generation_method': 'mock_gemini'
        }
    
    async def generate_style_transformation(self, original_prompt: str, style: str) -> Dict[str, Any]:
        """Mock style transformation"""
        self.logger.info(f"Applying {style} style to: {original_prompt[:30]}...")
        
        await asyncio.sleep(0.1)
        
        style_prompt = f"Transform into {style} style: {original_prompt}"
        return {
            'image_bytes': b'mock_styled_image_data',
            'original_prompt': original_prompt,
            'style_prompt': style_prompt,
            'style_applied': style,
            'generation_method': 'mock_gemini_style'
        }

class MockSessionManagementService:
    """Mock version of SessionManagementService for demonstration"""
    
    def __init__(self):
        self.sessions = {}
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def get_session_info(self, user_id: int, channel_id: int) -> Dict:
        """Mock session info retrieval"""
        session_key = f"{user_id}_{channel_id}"
        if session_key in self.sessions:
            self.logger.info(f"Retrieved session info for {session_key}")
            return self.sessions[session_key]
        return None
    
    def end_session(self, user_id: int, channel_id: int) -> tuple:
        """Mock session ending"""
        session_key = f"{user_id}_{channel_id}"
        if session_key in self.sessions:
            session_info = self.sessions.pop(session_key)
            self.logger.info(f"Ended session {session_key}")
            return True, session_info
        return False, None
    
    def get_session_stats(self) -> Dict:
        """Mock session statistics"""
        return {
            'active_sessions': len(self.sessions),
            'total_sessions': len(self.sessions) + 5  # Mock historical count
        }

class MockMetadataService:
    """Mock version of MetadataService for demonstration"""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def create_new_image_metadata(self, prompt: str, revised_prompt: str, 
                                 aspect_ratio: str, generation_data: Dict) -> Dict:
        """Mock metadata creation"""
        self.logger.info(f"Creating metadata for new image")
        
        return {
            'type': 'new_image',
            'prompt': prompt,
            'revised_prompt': revised_prompt,
            'aspect_ratio': aspect_ratio,
            'enable_style_buttons': True,
            'generation_method': generation_data.get('generation_method', 'unknown'),
            'created_at': '2025-06-26T03:30:00Z'
        }
    
    def create_style_transformation_metadata(self, original_prompt: str, style: str, 
                                           style_prompt: str, generation_data: Dict) -> Dict:
        """Mock style metadata creation"""
        self.logger.info(f"Creating {style} transformation metadata")
        
        return {
            'type': 'style_transformation',
            'original_prompt': original_prompt,
            'style_applied': style,
            'style_prompt': style_prompt,
            'is_style_transformation': True,
            'enable_style_buttons': False,
            'created_at': '2025-06-26T03:30:00Z'
        }
    
    def add_sync_metadata(self, metadata: Dict, sync_job_id: str, woocommerce_enabled: bool) -> Dict:
        """Mock sync metadata addition"""
        if sync_job_id:
            self.logger.info(f"Adding sync metadata for job {sync_job_id}")
        
        metadata.update({
            'sync_job_id': sync_job_id,
            'woocommerce_enabled': woocommerce_enabled,
            'sync_queued_at': '2025-06-26T03:30:00Z' if sync_job_id else None
        })
        return metadata

class MockOrchestrationService:
    """Mock version of ImageOrchestrationService for demonstration"""
    
    def __init__(self):
        self.generation_service = MockImageGenerationService("mock_api_key")
        self.session_service = MockSessionManagementService()
        self.metadata_service = MockMetadataService()
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def create_new_image(self, user_id: int, channel_id: int, prompt: str, 
                              user_name: str = None, aspect_ratio: str = "16:9"):
        """Mock orchestrated image creation"""
        self.logger.info(f"Orchestrating new image creation for user {user_id}")
        
        # Step 1: End any existing session (separation of concerns)
        self.session_service.end_session(user_id, channel_id)
        
        # Step 2: Generate image (single responsibility)
        generation_result = await self.generation_service.generate_new_image(prompt, aspect_ratio)
        
        # Step 3: Create metadata (focused service)
        metadata = self.metadata_service.create_new_image_metadata(
            prompt=prompt,
            revised_prompt=generation_result['revised_prompt'],
            aspect_ratio=aspect_ratio,
            generation_data=generation_result
        )
        
        # Step 4: Add sync metadata (if applicable)
        sync_job_id = f"sync_job_{user_id}_{channel_id}" if user_name else None
        metadata = self.metadata_service.add_sync_metadata(
            metadata, sync_job_id, sync_job_id is not None
        )
        
        self.logger.info("Image creation orchestration completed successfully")
        return generation_result['image_bytes'], metadata, False
    
    async def apply_style_transformation(self, user_id: int, original_prompt: str, style: str):
        """Mock orchestrated style transformation"""
        self.logger.info(f"Orchestrating {style} style transformation for user {user_id}")
        
        # Step 1: Generate styled image
        generation_result = await self.generation_service.generate_style_transformation(original_prompt, style)
        
        # Step 2: Create style metadata
        metadata = self.metadata_service.create_style_transformation_metadata(
            original_prompt=original_prompt,
            style=style,
            style_prompt=generation_result['style_prompt'],
            generation_data=generation_result
        )
        
        self.logger.info("Style transformation orchestration completed successfully")
        return generation_result['image_bytes'], metadata, True

async def demonstrate_separation_of_concerns():
    """Demonstrate how the separated services work together"""
    print("\n" + "="*60)
    print("SEPARATION OF CONCERNS DEMONSTRATION")
    print("="*60)
    
    # Initialize orchestration service
    orchestrator = MockOrchestrationService()
    
    print("\n1. DEMONSTRATING INDEPENDENT SERVICE OPERATIONS")
    print("-" * 50)
    
    # Show individual service operations
    print("\n→ Generation Service (isolated operation):")
    generation_result = await orchestrator.generation_service.generate_new_image(
        "A beautiful landscape", "16:9"
    )
    print(f"   Generated: {generation_result['generation_method']}")
    
    print("\n→ Metadata Service (isolated operation):")
    metadata = orchestrator.metadata_service.create_new_image_metadata(
        "Test prompt", "Enhanced test prompt", "16:9", generation_result
    )
    print(f"   Created metadata type: {metadata['type']}")
    
    print("\n→ Session Service (isolated operation):")
    session_stats = orchestrator.session_service.get_session_stats()
    print(f"   Session stats: {session_stats}")
    
    print("\n2. DEMONSTRATING ORCHESTRATED WORKFLOW")
    print("-" * 50)
    
    # Show coordinated operations
    print("\n→ Creating new image (orchestrated):")
    image_bytes, metadata, is_edit = await orchestrator.create_new_image(
        user_id=12345,
        channel_id=67890,
        prompt="A majestic dragon in a fantasy setting",
        user_name="TestUser",
        aspect_ratio="16:9"
    )
    
    print(f"   Result: {len(image_bytes)} bytes, metadata type: {metadata['type']}")
    print(f"   Sync enabled: {metadata['woocommerce_enabled']}")
    print(f"   Style buttons: {metadata['enable_style_buttons']}")
    
    print("\n→ Applying style transformation (orchestrated):")
    styled_bytes, styled_metadata, is_edit = await orchestrator.apply_style_transformation(
        user_id=12345,
        original_prompt="A majestic dragon in a fantasy setting",
        style="anime"
    )
    
    print(f"   Result: {len(styled_bytes)} bytes, style: {styled_metadata['style_applied']}")
    print(f"   Original prompt preserved: {styled_metadata['original_prompt'][:30]}...")
    
    print("\n3. BENEFITS OF SEPARATION OF CONCERNS")
    print("-" * 50)
    
    benefits = [
        "✓ Each service has a single, clear responsibility",
        "✓ Services can be tested independently",
        "✓ Changes to one service don't affect others",
        "✓ Easy to add new services or modify existing ones",
        "✓ Code is more readable and maintainable",
        "✓ Better error isolation and handling",
        "✓ Services can be reused in different contexts"
    ]
    
    for benefit in benefits:
        print(f"   {benefit}")
    
    print("\n4. ARCHITECTURE COMPARISON")
    print("-" * 50)
    
    print("\n   BEFORE (Monolithic):")
    print("   • Single ImageService class with 346+ lines")
    print("   • Mixed responsibilities in single methods")
    print("   • Hard to test individual features")
    print("   • Changes affect multiple concerns")
    
    print("\n   AFTER (Separated):")
    print("   • Five focused services, each under 200 lines")
    print("   • Clear single responsibility per service")
    print("   • Easy to test each service independently")
    print("   • Changes are isolated to specific services")
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETED SUCCESSFULLY")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(demonstrate_separation_of_concerns())