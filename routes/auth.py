from flask import Blueprint, request, jsonify, current_app
from flask_bcrypt import Bcrypt
import jwt
from datetime import datetime, timedelta
from bson import ObjectId
from models.portfolio import User

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

def generate_token(user_id: str, secret: str) -> str:
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, secret, algorithm='HS256')

def verify_token(token: str, secret: str) -> dict:
    try:
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        return {'user_id': payload['user_id'], 'valid': True}
    except jwt.ExpiredSignatureError:
        return {'error': 'Token expired', 'valid': False}
    except jwt.InvalidTokenError:
        return {'error': 'Invalid token', 'valid': False}

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        # Check if user already exists
        db = current_app.mongo_db
        existing_user = User.find_by_email(db, email)
        if existing_user:
            return jsonify({'error': 'User already exists'}), 400
        
        # Hash password
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create user
        user_id = User.create_user(db, email, password_hash)
        
        # Generate token
        token = generate_token(user_id, current_app.config['JWT_SECRET'])
        
        return jsonify({
            'message': 'User created successfully',
            'token': token,
            'user_id': user_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        # Find user
        db = current_app.mongo_db
        user = User.find_by_email(db, email)
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Check password
        if not bcrypt.check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Generate token
        token = generate_token(user['_id'], current_app.config['JWT_SECRET'])
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user_id': user['_id']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/verify', methods=['POST'])
def verify():
    try:
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        # Remove 'Bearer ' prefix if present
        if token.startswith('Bearer '):
            token = token[7:]
        
        result = verify_token(token, current_app.config['JWT_SECRET'])
        
        if not result['valid']:
            return jsonify({'error': result.get('error', 'Invalid token')}), 401
        
        return jsonify({'valid': True, 'user_id': result['user_id']}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500