# Discord AI Image Bot

## Overview

This is a Discord bot that generates AI images using OpenAI's DALL-E API. The bot allows Discord users to request custom images through slash commands, with built-in rate limiting to manage API costs and prevent spam.

## System Architecture

The bot follows a modular Python architecture with clear separation of concerns:

- **Bot Core**: Main Discord bot implementation using discord.py
- **Configuration Management**: Centralized configuration using environment variables
- **Rate Limiting**: Custom rate limiter to control API usage per user
- **Image Generation**: OpenAI DALL-E integration for AI image creation
- **Logging**: Comprehensive logging system for monitoring and debugging

## Key Components

### 1. Bot Core (`bot.py`)
- **Purpose**: Main Discord bot class and event handlers
- **Technology**: discord.py with slash commands support
- **Features**: 
  - Message content intents enabled
  - Async event handling
  - Command prefix support
  - Comprehensive logging

### 2. Configuration (`config.py`)
- **Purpose**: Centralized configuration management
- **Pattern**: Environment variable-based configuration with validation
- **Settings**:
  - Discord bot token
  - OpenAI API key
  - Rate limiting parameters
  - Image generation settings
  - Logging configuration

### 3. Rate Limiter (`utils/rate_limiter.py`)
- **Purpose**: Prevent spam and manage API costs
- **Implementation**: Time-window based rate limiting per user
- **Default Limits**: 3 uses per 10-minute window
- **Features**: Automatic cleanup of old entries

### 4. Image Generator (`utils/image_generator.py`)
- **Purpose**: Handle AI image generation via OpenAI API
- **Model**: GPT Image (gpt-image-1) for superior image generation
- **Settings**: 1024x1024 resolution, standard quality
- **Features**: Prompt validation, cleaning, and base64 image handling

## Data Flow

1. **User Interaction**: User sends slash command with image prompt
2. **Rate Limiting**: System checks if user is within usage limits
3. **Prompt Processing**: Prompt is validated and cleaned
4. **Image Generation**: OpenAI DALL-E API generates image
5. **Response**: Bot sends generated image back to Discord channel
6. **Logging**: All activities are logged for monitoring

## External Dependencies

### Core Dependencies
- **discord.py**: Discord bot framework
- **openai**: OpenAI API client for DALL-E integration
- **python-dotenv**: Environment variable management
- **aiohttp**: Async HTTP client for API requests

### Third-Party Services
- **Discord API**: Bot hosting and user interaction
- **OpenAI API**: AI image generation via GPT Image
- **Replit**: Development and hosting environment

## Deployment Strategy

### Environment Setup
- **Platform**: Replit with Python 3.11
- **Package Management**: UV package manager
- **Environment Variables**: Configured via .env file
- **Logging**: File and console output

### Configuration Requirements
- Discord bot token (required)
- OpenAI API key (required)
- Optional rate limiting and image generation settings

### Startup Process
1. Load environment variables
2. Validate configuration
3. Initialize bot components
4. Connect to Discord
5. Register slash commands

## Changelog

```
Changelog:
- June 25, 2025. Initial setup with DALL-E 3
- June 25, 2025. Upgraded to GPT Image (gpt-image-1) for superior image generation
```

## User Preferences

```
Preferred communication style: Simple, everyday language.
```