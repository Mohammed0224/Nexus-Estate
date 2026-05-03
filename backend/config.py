import os
from datetime import timedelta

class Config:
    # 1. Database URI - Default to SQLite file in root folder if env var is missing
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///../nexus_estate.db'
    
    # 2. Secret Key - Use a default dev key if env var is missing
    SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # 3. Disable modification tracking to save memory
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 4. JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'dev-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.environ.get('JWT_ACCESS_TOKEN_EXPIRES', 3600)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.environ.get('JWT_REFRESH_TOKEN_EXPIRES', 604800)))
    
    # 5. Upload Settings
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_IMAGE_SIZE_MB', 5)) * 1024 * 1024  # 5MB
    UPLOAD_FOLDER = os.path.abspath('../uploads')
    ALLOWED_EXTENSIONS = set(os.environ.get('ALLOWED_IMAGE_EXTENSIONS', 'jpg;jpeg;png;webp').split(';'))
    
    # 6. CDN/Storage URL (Local for dev)
    S3_CDN = os.environ.get('AWS_CDN_URL') or 'http://localhost:5000/uploads'