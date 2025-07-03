#!/usr/bin/env python3
"""
Simple debug script to test Seedream 3 API directly
"""
import os
import replicate

def test_seedream_direct():
    """Test Seedream 3 API directly"""
    print("Testing Seedream 3 API directly...")
    
    # Get API key  
    api_key = os.getenv('REPLICATE_API_TOKEN')
    if not api_key:
        print("Error: REPLICATE_API_TOKEN not found")
        return False
    
    # Clean the token if it has export prefix
    if api_key.startswith('export'):
        # Extract token from export command
        parts = api_key.split('=', 1)
        if len(parts) > 1:
            api_key = parts[1].strip().strip('"').strip("'")
    
    print(f"API Key length: {len(api_key)}")
    
    # Initialize client
    client = replicate.Client(api_token=api_key)
    
    # Test model
    model = "bytedance/seedream-3"
    input_data = {
        "prompt": "a red apple on white background",
        "width": 512,
        "height": 512,
        "num_inference_steps": 20,
        "guidance_scale": 7.5,
        "output_format": "jpg",
        "output_quality": 80
    }
    
    print(f"Calling model: {model}")
    print(f"Input: {input_data}")
    
    try:
        output = client.run(model, input=input_data)
        print(f"Output type: {type(output)}")
        print(f"Output: {output}")
        
        if isinstance(output, bytes):
            print(f"✓ Got binary data: {len(output)} bytes")
            # Check if it's a valid image
            if output.startswith(b'\xff\xd8\xff'):
                print("✓ Appears to be valid JPEG data")
                return True
            elif output.startswith(b'\x89PNG'):
                print("✓ Appears to be valid PNG data")
                return True
            else:
                print("? Unknown binary format")
                print(f"First 20 bytes: {output[:20]}")
                return True
        elif isinstance(output, str):
            print(f"✓ Got string URL: {output}")
            return True
        elif isinstance(output, list):
            print(f"✓ Got list with {len(output)} items")
            for i, item in enumerate(output):
                print(f"  Item {i}: {type(item)} - {item}")
            return True
        else:
            print(f"? Unexpected output type: {type(output)}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_seedream_direct()