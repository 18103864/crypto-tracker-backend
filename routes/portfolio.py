from flask import Blueprint, request, jsonify, current_app
from models.portfolio import Portfolio
from models.portfolio import User
from routes.auth import verify_token
from datetime import datetime
from bson import ObjectId

portfolio_bp = Blueprint('portfolio', __name__)

def auth_required(f):
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        result = verify_token(token, current_app.config['JWT_SECRET'])
        if not result['valid']:
            return jsonify({'error': result.get('error', 'Invalid token')}), 401
        
        request.user_id = result['user_id']
        return f(*args, **kwargs)
    
    decorated_function.__name__ = f.__name__
    return decorated_function

@portfolio_bp.route('/transactions', methods=['POST'])
@auth_required
def add_transaction():
    try:
        data = request.get_json()
        
        required_fields = ['crypto_id', 'symbol', 'name', 'amount', 'price', 'transaction_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        if data['transaction_type'] not in ['buy', 'sell']:
            return jsonify({'error': 'transaction_type must be buy or sell'}), 400
        
        # Parse date if provided
        if 'date' in data and data['date']:
            try:
                data['date'] = datetime.fromisoformat(data['date'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'error': 'Invalid date format'}), 400
        
        db = current_app.mongo_db
        transaction_id = Portfolio.create_transaction(db, request.user_id, data)
        
        return jsonify({
            'message': 'Transaction added successfully',
            'transaction_id': transaction_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/transactions', methods=['GET'])
@auth_required
def get_transactions():
    try:
        db = current_app.mongo_db
        transactions = Portfolio.get_user_transactions(db, request.user_id)
        return jsonify(transactions), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/summary', methods=['GET'])
@auth_required
def get_portfolio_summary():
    try:
        db = current_app.mongo_db
        summary = Portfolio.get_portfolio_summary(db, request.user_id)
        return jsonify(summary), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@portfolio_bp.route('/transactions/<transaction_id>', methods=['DELETE'])
@auth_required
def delete_transaction(transaction_id):
    try:
        db = current_app.mongo_db
        result = db.transactions.delete_one({
            '_id': ObjectId(transaction_id),
            'user_id': ObjectId(request.user_id)
        })
        
        if result.deleted_count == 0:
            return jsonify({'error': 'Transaction not found'}), 404
        
        return jsonify({'message': 'Transaction deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@portfolio_bp.route('/profile', methods=['GET'])
@auth_required
def get_user_info():
    try:
        db = current_app.mongo_db
        user_info = User.find_by_id(db, request.user_id)
        if not user_info:
            return jsonify({'error': 'User not found'}), 404
        filtered_user_info = {
            '_id': str(user_info['_id']),
            'email': user_info['email']
        }
        return jsonify(filtered_user_info), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
