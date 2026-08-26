import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

class Config:
    PORT = int(os.getenv('PORT', 5000))
    SECRET_KEY = os.getenv('SECRET_KEY', 'nyayaai-fallback-secret-2026')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'nyayaai-jwt-fallback-2026')
    JWT_ACCESS_TOKEN_EXPIRES_HOURS = 24
    
    # MongoDB
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/nyayaAI')
    DB_NAME = 'nyayaAI'
    
    # Storage
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', str(BASE_DIR / 'uploads'))
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 100 * 1024 * 1024)) # 100 MB max
    
    ALLOWED_EXTENSIONS = {
        'image': {'jpg', 'jpeg', 'png', 'webp', 'bmp', 'tiff'},
        'video': {'mp4', 'avi', 'mov', 'mkv', 'webm', '3gp'},
        'audio': {'mp3', 'wav', 'aac', 'ogg', 'm4a', 'flac'},
        'document': {'pdf', 'doc', 'docx', 'txt', 'rtf'}
    }
    
    # Security
    BCRYPT_LOG_ROUNDS = 12
    ENABLE_AUDIT_LOGS = os.getenv('ENABLE_AUDIT_LOGS', 'true').lower() == 'true'
