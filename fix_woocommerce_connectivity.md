# How to Fix WooCommerce Connectivity

## The Problem
Your domain `printeregg.com` is not accessible from this cloud environment, causing connection timeouts. This prevents the WooCommerce API from working.

## Solution Options

### Option 1: Check Your Hosting Settings (Recommended)
1. **Log into your hosting control panel** (cPanel, Plesk, etc.)
2. **Check firewall settings**:
   - Look for "IP Blocking" or "Security" settings
   - Ensure cloud platforms aren't blocked
   - Whitelist external API access

3. **Verify domain accessibility**:
   - Test if `https://printeregg.com` loads in your browser
   - Check if `https://printeregg.com/wp-json/` returns JSON data

### Option 2: WordPress Configuration
1. **Check permalink settings** in WordPress admin:
   - Go to Settings → Permalinks
   - Ensure you're NOT using "Plain" permalinks
   - Use "Post name" or another structure

2. **Verify WooCommerce REST API**:
   - WooCommerce → Settings → Advanced → REST API
   - Ensure "Enable the REST API" is checked
   - Test the endpoints work

### Option 3: Test with Alternative Domain
If connectivity issues persist, try testing with a different accessible domain:

1. Set up WooCommerce on a test site (like `yoursite.wpcomstaging.com`)
2. Update the environment secrets with the test domain
3. Verify the bot can connect successfully

### Option 4: Contact Your Hosting Provider
Ask your hosting provider to:
- Verify external API access is allowed
- Check if there are restrictions on REST API endpoints
- Ensure the domain resolves properly from external locations

## Quick Test Commands
You can test connectivity yourself:

```bash
# Test basic domain access
curl -I https://printeregg.com

# Test WordPress REST API
curl https://printeregg.com/wp-json/

# Test WooCommerce REST API
curl https://printeregg.com/wp-json/wc/v3/
```

## What Happens When Fixed
Once connectivity is restored, the bot will automatically:
- Process any queued sync jobs
- Start syncing new images to your WooCommerce store
- Create playmat products at $34.99 with unique descriptions

## Current Status
Your Discord bot works perfectly for image generation. The WooCommerce integration is ready to activate once the connectivity issue is resolved.