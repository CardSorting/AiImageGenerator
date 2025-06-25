# WooCommerce Integration Troubleshooting Guide

## Current Status
✅ **Discord Bot**: Fully functional with instant image generation  
✅ **Async Queue System**: Working perfectly with background processing  
❌ **WooCommerce Sync**: Connection timeout - domain not accessible from this environment  

## Connection Issue Diagnosis

The WooCommerce integration is experiencing connectivity issues with `printeregg.com`. This is likely due to:

1. **Network Restrictions**: The domain may not be accessible from Replit's environment
2. **Firewall/Security**: The website may be blocking requests from cloud platforms
3. **Domain Configuration**: DNS or server configuration issues

## How the System Handles This

The bot architecture ensures robust operation:

- **Instant Discord Responses**: Image generation works immediately regardless of WooCommerce status
- **Background Processing**: WooCommerce sync attempts happen asynchronously without blocking users
- **Graceful Degradation**: Failed sync jobs are logged but don't affect Discord functionality
- **Retry Logic**: The queue system will retry failed jobs when connectivity is restored

## Verification Steps for Store Owners

To verify your WooCommerce setup is correct:

### 1. Check WooCommerce Installation
```bash
# Visit your WordPress admin panel
https://your-domain.com/wp-admin/

# Go to Plugins and verify WooCommerce is installed and activated
```

### 2. Enable WooCommerce REST API
```bash
# In WordPress admin:
# WooCommerce > Settings > Advanced > REST API
# Ensure "Enable the REST API" is checked
```

### 3. Generate API Keys
```bash
# In WooCommerce > Settings > Advanced > REST API > Keys
# Click "Add Key"
# Set permissions to "Read/Write"
# Copy the Consumer Key and Consumer Secret
```

### 4. Test Permalink Structure
```bash
# In WordPress admin:
# Settings > Permalinks
# Ensure you're NOT using "Plain" permalinks
# Use "Post name" or another pretty permalink structure
```

### 5. Test API Endpoints Directly
```bash
# Test if these URLs work in your browser:
https://your-domain.com/wp-json/
https://your-domain.com/wp-json/wc/v3/

# Should return JSON responses, not 404 errors
```

## Alternative Solutions

If domain connectivity issues persist:

### Option 1: Use a Different Domain
- Test with a domain that's accessible from cloud platforms
- Ensure the domain allows external API requests

### Option 2: Whitelist Replit IPs
- Contact your hosting provider to whitelist Replit's IP ranges
- Configure your firewall to allow external API requests

### Option 3: Use Webhooks (Future Enhancement)
- Implement webhook endpoints that your WooCommerce store can call
- This reverses the connection direction

## Testing When Fixed

Once connectivity is restored, the system will automatically:

1. **Process Queued Jobs**: Any failed sync jobs will be retried
2. **Sync New Images**: Fresh image generations will sync to WooCommerce
3. **Create Products**: Images will become playmat products at $34.99

## Current Bot Functionality

Even with WooCommerce sync issues, users enjoy full functionality:

- ✅ `/image` command generates beautiful AI images instantly
- ✅ Style transformation buttons for artistic variations
- ✅ `/edit` command for uploading and modifying images
- ✅ `/status` and `/finish` commands for session management
- ✅ Rate limiting prevents spam and manages API costs
- ✅ Comprehensive logging for monitoring and debugging

The WooCommerce integration is a bonus feature that will enhance the bot once connectivity is established.