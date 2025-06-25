# WordPress Media Upload Setup Guide

## Current Issue
The Discord bot successfully creates WooCommerce products but fails to upload images to WordPress media library due to authentication requirements.

## Authentication Requirements

WordPress media uploads require specific authentication credentials that differ from WooCommerce API credentials:

### Option 1: WordPress Application Password (Recommended)
1. **Create WordPress Application Password:**
   - Log into your WordPress admin dashboard
   - Go to Users → Your Profile
   - Scroll down to "Application Passwords"
   - Create a new application password named "Discord Bot Media Upload"
   - Copy the generated password

2. **Required Environment Variables:**
   ```
   WP_USERNAME=your_wordpress_username
   WP_APP_PASSWORD=your_generated_application_password
   ```

### Option 2: WordPress User Authentication
1. **Create Dedicated User:**
   - Create a new WordPress user with Editor or Administrator role
   - This user needs media upload permissions

2. **Required Environment Variables:**
   ```
   WP_USERNAME=media_upload_user
   WP_PASSWORD=secure_password
   ```

## Current System Status

### Working Components ✅
- **Discord Bot**: Fully functional with instant image generation
- **WooCommerce Integration**: Products created successfully
- **Async Queue System**: Background processing works perfectly
- **Fallback System**: Products created with embedded base64 images in descriptions

### Needs WordPress Credentials ❌
- **WordPress Media Upload**: Requires WP_USERNAME and WP_APP_PASSWORD
- **Product Images**: Currently embedded in descriptions instead of proper media library

## Implementation Details

The bot uses a multi-tiered approach for image handling:

1. **Primary**: Upload to WordPress media library (requires credentials)
2. **Fallback**: Embed base64 image in product description (working)

## Benefits of Proper WordPress Media Upload

- **Better SEO**: Proper image metadata and alt text
- **Faster Loading**: Optimized image delivery
- **Better Management**: Images in WordPress media library
- **Professional Appearance**: Clean product pages
- **Image Optimization**: WordPress automatic image resizing

## Testing Results

```
✅ WooCommerce connection successful
❌ WordPress media upload: 401 - Authentication required
✅ Product creation successful (Product ID: 86)
✅ Fallback system working (base64 embedded images)
```

## Next Steps

1. **Provide WordPress Credentials**: Add WP_USERNAME and WP_APP_PASSWORD to environment
2. **Test Media Upload**: Verify image uploads work with proper authentication
3. **Monitor Performance**: Ensure system handles both success and failure gracefully

## Security Notes

- Use WordPress Application Passwords (not regular passwords)
- Limit user permissions to minimum required (Editor role)
- Store credentials securely in environment variables
- Never commit credentials to code repository