# Discord AI Image Bot with WooCommerce Integration

A Discord bot that generates AI images using Google's Gemini Imagen API and automatically syncs them to your WooCommerce store as playmat products.

## Features

- Generate AI images through Discord slash commands
- Style transformation buttons for instant image variations
- Community remix functionality
- Rate limiting to manage API costs
- **WooCommerce Integration**: Auto-sync generated images as playmat products ($34.99)
- Comprehensive logging and error handling

## Quick Setup

### 1. Clone and Install Dependencies

```bash
# Clone the repository
git clone <your-repo-url>
cd discord-ai-image-bot

# Install dependencies (using UV package manager)
uv add discord.py python-dotenv aiohttp google-genai woocommerce requests pillow
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
# Required - Discord Bot Configuration
DISCORD_BOT_TOKEN=your_discord_bot_token_here

# Required - Gemini AI Configuration  
GEMINI_API_KEY=your_gemini_api_key_here

# Optional - WooCommerce Integration
WOOCOMMERCE_ENABLED=true
WOOCOMMERCE_STORE_URL=https://yourstore.com
WOOCOMMERCE_CONSUMER_KEY=ck_your_consumer_key_here
WOOCOMMERCE_CONSUMER_SECRET=cs_your_consumer_secret_here
```

### 3. Setting Up WooCommerce API

1. In your WordPress/WooCommerce admin, go to **WooCommerce > Settings > Advanced > REST API**
2. Click **Add Key** to create new API credentials
3. Set **Description**: "Discord AI Bot"
4. Set **User**: Your admin user
5. Set **Permissions**: Read/Write
6. Copy the Consumer Key and Consumer Secret to your `.env` file

### 4. Run the Bot

```bash
python bot.py
```

## WooCommerce Integration Details

When enabled, the bot automatically:

- Creates a new product for each generated image
- Sets product category to "Playmats"
- Prices products at $34.99
- Generates unique product names and descriptions
- Adds relevant tags based on the image prompt and creator
- Uploads the image to WooCommerce media library
- Sets stock quantity to 1 (limited edition)

### Product Information

Each synced product includes:
- **Unique Name**: "AI Art Playmat - [prompt snippet] - [timestamp]"
- **Category**: Playmats
- **Price**: $34.99
- **Description**: Detailed product description with original prompt and creator info
- **Tags**: AI Generated, Custom Playmat, creator name, and prompt-based tags
- **Stock**: 1 unit (limited edition)
- **Meta Data**: Discord user info, original prompt, creation date

## Discord Commands

- `/image [prompt]` - Generate a new AI image with style transformation options
- `/edit [prompt] [image]` - Edit an uploaded image with AI
- `/status` - Check your current usage and active sessions
- `/finish` - End your current image editing session
- `/help` - Display help information

## Rate Limits

- Default: 3 image generations per 10 minutes per user
- Configurable via environment variables

## Logging

All activities are logged to:
- Console output
- `discord_bot.log` file

## Architecture

The bot uses a modular architecture with clear separation of concerns:

- **Bot Core**: Discord interaction handling
- **Image Service**: AI image generation coordination
- **WooCommerce Service**: Product synchronization
- **Discord Service**: UI and embed management
- **Rate Limiter**: Usage control
- **Configuration**: Environment-based settings

## Troubleshooting

### WooCommerce Not Syncing

1. Check your WooCommerce API credentials
2. Ensure `WOOCOMMERCE_ENABLED=true` in your `.env`
3. Verify your store URL is correct (include https://)
4. Check bot logs for specific error messages

### Image Generation Failing

1. Verify your Gemini API key is valid
2. Check rate limits haven't been exceeded
3. Ensure prompts are appropriate (no policy violations)

### Discord Bot Not Responding

1. Verify Discord bot token is correct
2. Ensure bot has proper permissions in your Discord server
3. Check bot is online in Discord Developer Portal

## Support

Check the logs in `discord_bot.log` for detailed error information. All WooCommerce sync attempts are logged with success/failure status.