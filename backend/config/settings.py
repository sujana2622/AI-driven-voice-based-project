"""
Configuration Settings
"""
import os
from datetime import timedelta

class Config:
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.environ.get('DEBUG', 'True') == 'True'

    # Database
    SQLALCHEMY_DATABASE_URI = 'sqlite:///voice_system.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT / Session
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)

    # Google Speech API
    GOOGLE_SPEECH_API_KEY = os.environ.get('GOOGLE_SPEECH_API_KEY', '')
    GOOGLE_APPLICATION_CREDENTIALS = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', '')

    # Supported Languages
    SUPPORTED_LANGUAGES = {
        'te': 'Telugu',
        'hi': 'Hindi',
        'ta': 'Tamil',
        'kn': 'Kannada',
        'ml': 'Malayalam',
        'en': 'English',
    }

    # TTS Settings
    TTS_RATE  = 150    # words per minute
    TTS_VOLUME = 1.0

    # Audio Upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '../../uploads')
    ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'ogg', 'webm', 'm4a'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///voice_parent_system_dev.db'


class ProductionConfig(Config):
    DEBUG = False
