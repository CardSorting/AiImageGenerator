"""Setup configuration for Discord AI Image Bot"""
from setuptools import setup, find_packages

setup(
    name="discord-ai-image-bot",
    version="2.0.0",
    description="Discord AI Image Bot with WooCommerce integration",
    author="DreamBees",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "aiohttp>=3.12.13",
        "better-profanity>=0.7.0",
        "discord-py>=2.5.2",
        "fal-client>=0.7.0",
        "flask>=3.1.1",
        "flask-sqlalchemy>=3.1.1",
        "google-genai>=1.21.1",
        "openai>=1.91.0",
        "pillow>=11.2.1",
        "psycopg2-binary>=2.9.10",
        "python-dotenv>=1.1.1",
        "requests>=2.32.4",
        "sqlalchemy>=2.0.41",
        "woocommerce>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "discord-bot=bot:main",
        ],
    },
)