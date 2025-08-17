# WordPress Upload Fix - Missing image_bytes Issue

## Problem
WordPress upload jobs were failing with the error `'image_bytes'` because the job processor was expecting `image_bytes` in the input data, but mockup-generated WordPress upload jobs were using `mockup_image_bytes` instead.

## Root Cause
The issue occurred in the `_trigger_post_mockup_jobs` method in `services/job_processors.py` where WordPress upload jobs were being created with `mockup_image_bytes` in the input data:

```python
input_data={
    'mockup_image_bytes': mockup_image_bytes,  # ❌ Wrong key name
    'original_image_bytes': original_image_bytes,
    'product_category': product_category,
    # ... other fields
}
```

But the `process_wordpress_upload` method was expecting `image_bytes`:

```python
image_bytes = input_data['image_bytes']  # ❌ KeyError when key doesn't exist
```

## Solution
Updated the `process_wordpress_upload` method in `services/job_processors.py` to handle both key formats:

```python
# Extract input data - handle both regular uploads and mockup uploads
image_bytes = input_data.get('image_bytes') or input_data.get('mockup_image_bytes')
if not image_bytes:
    logger.error(f"WordPress upload failed - missing image data. Available keys: {list(input_data.keys())}")
    raise ValueError("No image_bytes or mockup_image_bytes found in input_data")

# Generate filename if not provided
filename = input_data.get('filename')
if not filename:
    # Generate filename from product category or use default
    product_category = input_data.get('product_category', 'product')
    filename = f"{product_category}_mockup.png"
```

## Changes Made

1. **Flexible Key Handling**: The processor now accepts both `image_bytes` and `mockup_image_bytes` keys
2. **Automatic Filename Generation**: If no filename is provided, it generates one based on the product category
3. **Better Error Logging**: Added detailed logging to help debug future issues
4. **Graceful Failure**: Clear error messages when image data is missing

## Testing
The fix was tested with:
- ✅ Regular upload format (`image_bytes`)
- ✅ Mockup upload format (`mockup_image_bytes`) 
- ✅ Missing image data (proper error handling)

## Impact
This fix resolves the WordPress upload job failures that were occurring after mockup generation, ensuring that:
- Mockup images are properly uploaded to WordPress
- The job queue doesn't get stuck with failed WordPress upload jobs
- Both regular and mockup-generated uploads work correctly

## Files Modified
- `services/job_processors.py` - Updated `process_wordpress_upload` method
