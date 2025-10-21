import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'learnai-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///learnai.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-2024'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # Twilio Configuration (For Email)
    TWILIO_ACCOUNT_SID = 'AC7ba82c0887bc403abe5bcab19b7ce07c'
    TWILIO_AUTH_TOKEN = '79b691c01e7a8dd7169379cb458d8f4d'
    
    SENDER_EMAIL = 'learnai.pvt@gmail.com'  # This will be used as sender identity
    
    # File Upload Configuration
    UPLOAD_FOLDER = 'certificates'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size