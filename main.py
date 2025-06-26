"""
Main application file for Discord AI Image Bot
Initializes Flask app and database
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from models import db

class Base(DeclarativeBase):
    pass

# Create the Flask app
app = Flask(__name__)

# Setup secret key
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "discord-ai-image-bot-secret"

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the database
db.init_app(app)

# Create tables
with app.app_context():
    # Import models to ensure they're registered
    from models import User, Session, Image, ProductMockup, UserQuery, RateLimit
    
    # Create all tables
    db.create_all()
    print("Database tables created successfully!")

if __name__ == "__main__":
    app.run(debug=True)