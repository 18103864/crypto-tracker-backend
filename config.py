import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    MONGODB_URI = os.getenv('MONGODB_URI')
    JWT_SECRET = os.getenv('JWT_SECRET', 'fallback-secret-key')
    COINGECKO_API_KEY = os.getenv('COINGECKO_API_KEY')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    
    # Rate limiting
    RATELIMIT_STORAGE_URL = "memory://"