# Implementation Guide: Migrating to Separated Services Architecture

## Overview

This guide provides step-by-step instructions for migrating from the monolithic `ImageService` to the new separated services architecture. The refactoring improves code maintainability, testability, and follows the single responsibility principle.

## Migration Steps

### Step 1: Update Bot Integration

Replace the monolithic ImageService with ImageOrchestrationService in `bot.py`:

```python
# Before (monolithic)
from services.image_service import ImageService

# After (separated)
from services.image_orchestration_service import ImageOrchestrationService
```

### Step 2: Update Service Initialization

```python
# Before
self.image_service = ImageService(
    gemini_api_key=REDACTED_SECRET,
    woocommerce_service=woocommerce_service
)

# After
self.image_service = ImageOrchestrationService(
    gemini_api_key=REDACTED_SECRET,
    openai_api_key=REDACTED_SECRET,  # For editing features
    woocommerce_service=woocommerce_service
)
```

### Step 3: Update Method Calls

All existing method calls remain the same - the orchestration service maintains the same interface:

```python
# These calls work unchanged
image_bytes, metadata, is_edit = await self.image_service.create_new_image(...)
image_bytes, metadata, is_edit = await self.image_service.apply_style_transformation(...)
session_info = self.image_service.get_session_info(...)
```

## Architecture Benefits

### Single Responsibility Principle

Each service now has one clear purpose:

- **ImageGenerationService**: Only handles image generation
- **SessionManagementService**: Only manages user sessions
- **MetadataService**: Only creates and manages metadata
- **ImageEditingService**: Only handles image editing operations
- **ImageOrchestrationService**: Only coordinates other services

### Improved Testability

```python
# Before: Testing required mocking entire ImageService
def test_image_service():
    service = ImageService(api_key, woocommerce_service)
    # Hard to test individual components

# After: Test each service independently
def test_generation_service():
    service = ImageGenerationService(api_key)
    result = await service.generate_new_image("test")
    assert result is not None

def test_metadata_service():
    service = MetadataService()
    metadata = service.create_new_image_metadata("prompt", "revised", "16:9", {})
    assert metadata['type'] == 'new_image'
```

### Better Error Isolation

```python
# Before: Errors in any part could affect the entire service
# After: Errors are contained within specific services

try:
    generation_result = await self.generation_service.generate_new_image(...)
except GenerationError as e:
    # Handle generation-specific errors
    pass

try:
    metadata = self.metadata_service.create_metadata(...)
except MetadataError as e:
    # Handle metadata-specific errors
    pass
```

## Service Responsibilities

### ImageGenerationService
- Handles Gemini API interactions
- Manages image generation parameters
- Processes style transformations
- Returns standardized generation results

### SessionManagementService
- Tracks user sessions across channels
- Manages session lifecycle (create, update, expire)
- Provides session statistics
- Handles session cleanup

### MetadataService
- Creates type-specific metadata
- Validates metadata structure
- Manages display vs internal metadata
- Supports accessibility enhancements

### ImageEditingService
- Handles OpenAI Responses API
- Processes Discord attachments
- Validates edit requests
- Manages reference images

### ImageOrchestrationService
- Coordinates all services
- Manages workflow execution
- Handles cross-service errors
- Provides unified API

## Configuration Changes

### Environment Variables
No changes needed - existing environment variables work with new architecture.

### Dependencies
No new dependencies required - existing packages support the separated architecture.

## Performance Considerations

### Memory Usage
- Services are initialized once and reused
- No significant memory overhead
- Better garbage collection due to focused objects

### Execution Speed
- No performance degradation
- Method calls between services are minimal
- All async operations remain async

## Rollback Strategy

If issues arise during migration:

1. **Immediate Rollback**: Revert `bot.py` to use original `ImageService`
2. **Gradual Migration**: Migrate individual features one at a time
3. **Hybrid Approach**: Use both services during transition period

## Testing Strategy

### Unit Tests
```python
# Test individual services
pytest tests/test_image_generation_service.py
pytest tests/test_session_management_service.py
pytest tests/test_metadata_service.py
```

### Integration Tests
```python
# Test service coordination
pytest tests/test_image_orchestration_service.py
```

### End-to-End Tests
```python
# Test complete workflows
pytest tests/test_bot_integration.py
```

## Monitoring and Logging

Each service has its own logger for better debugging:

```python
# Generation service logs
logger = logging.getLogger('ImageGenerationService')

# Session service logs
logger = logging.getLogger('SessionManagementService')

# Metadata service logs
logger = logging.getLogger('MetadataService')
```

## Future Enhancements

The separated architecture makes it easy to:

1. **Add New Services**: Create new specialized services
2. **Swap Implementations**: Replace services without affecting others
3. **Scale Independently**: Scale specific services based on load
4. **Feature Flags**: Enable/disable services independently

## Conclusion

The separated services architecture provides:
- **Better Code Organization**: Clear separation of concerns
- **Improved Maintainability**: Easier to modify and extend
- **Enhanced Testability**: Test services independently
- **Better Error Handling**: Isolated error management
- **Future-Proof Design**: Easy to enhance and modify

The migration is seamless - existing bot functionality remains unchanged while gaining all the benefits of better architecture.