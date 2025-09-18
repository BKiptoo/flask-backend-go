# app/config.py
from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    # General Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-jwt-secret-key')  # For JWT tokens

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL',
                                        # 'sqlite:///app.db'
                                        )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Mail configuration for password reset emails
    MAIL_SERVER = os.getenv('MAIL_SERVER')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')

    # Frontend URL for reset links (adjust based on your React app)
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')

    # CORS settings for React frontend
    CORS_ORIGINS = [FRONTEND_URL]