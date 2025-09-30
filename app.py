from flask import Flask
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import Config
from services.crypto_service import CryptoService
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize MongoDB client with modern approach
mongo_client = MongoClient(app.config['MONGODB_URI'], server_api=ServerApi('1'))
mongo_db = mongo_client.crypto_portfolio

# Test connection
try:
    mongo_client.admin.command('ping')
    print("✅ Successfully connected to MongoDB!")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")

# Initialize CORS
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:3000"]}})

# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000 per hour"]
)
limiter.init_app(app)

# Initialize crypto service
crypto_service = CryptoService(app.config.get('COINGECKO_API_KEY'))

# Make mongo_db available to other modules
app.mongo_db = mongo_db

# Register blueprints
from routes.auth import auth_bp
from routes.crypto import crypto_bp
from routes.portfolio import portfolio_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(crypto_bp, url_prefix='/api/crypto')
app.register_blueprint(portfolio_bp, url_prefix='/api/portfolio')

@app.route('/api/health', methods=['GET'])
def health_check():
    return {'status': 'healthy', 'message': 'Crypto Portfolio API is running'}, 200

@app.errorhandler(429)
def ratelimit_handler(e):
    return {"error": "Rate limit exceeded", "message": str(e.description)}, 429

if __name__ == '__main__':
    app.run(debug=True, port=5000)