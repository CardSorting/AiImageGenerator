#!/bin/bash
# Build script for Discord AI Image Bot deployment

set -e

echo "🚀 Starting Discord AI Image Bot build process..."

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install --no-cache-dir --upgrade pip

# Install from pyproject.toml
if [ -f "pyproject.toml" ]; then
    echo "Installing from pyproject.toml..."
    pip install -e .
else
    echo "⚠️ Warning: pyproject.toml not found, using fallback installation"
    pip install discord.py openai aiohttp flask sqlalchemy psycopg2-binary python-dotenv requests pillow google-genai fal-client woocommerce flask-sqlalchemy
fi

# Verify required environment variables
echo "🔧 Checking environment configuration..."
if [ -z "$DISCORD_BOT_TOKEN" ]; then
    echo "❌ Error: DISCORD_BOT_TOKEN environment variable is required"
    echo "Please configure this secret in your deployment settings"
    exit 1
fi

if [ -z "$OPENAI_API_KEY" ]; then
    echo "❌ Error: OPENAI_API_KEY environment variable is required"
    echo "Please configure this secret in your deployment settings"
    exit 1
fi

echo "✅ Environment variables validated"

# Create necessary directories
echo "📁 Creating application directories..."
mkdir -p logs
mkdir -p generated_images

# Set permissions
chmod +x bot.py
chmod +x run.py

echo "✅ Build process completed successfully!"
echo "🤖 Discord bot is ready for deployment"