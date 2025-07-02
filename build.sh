#!/bin/bash
# Build script for Discord AI Image Bot deployment

echo "🚀 Starting Discord AI Image Bot build process..."

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install --upgrade pip

# Install all dependencies
pip install discord.py openai aiohttp flask sqlalchemy psycopg2-binary python-dotenv requests pillow google-genai fal-client woocommerce flask-sqlalchemy

# Create necessary directories
echo "📁 Creating application directories..."
mkdir -p logs
mkdir -p generated_images

echo "✅ Build process completed successfully!"