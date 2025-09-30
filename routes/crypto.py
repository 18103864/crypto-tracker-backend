from flask import Blueprint, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

crypto_bp = Blueprint('crypto', __name__)

# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100 per minute"]
)

@crypto_bp.route('/coins/list', methods=['GET'])
@limiter.limit("10 per minute")
def get_coin_list():
    try:
        from app import crypto_service
        coins = crypto_service.get_coin_list()
        return jsonify(coins), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@crypto_bp.route('/coins/search', methods=['GET'])
@limiter.limit("20 per minute")
def search_coins():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'error': 'Query parameter required'}), 400
        
        from app import crypto_service
        results = crypto_service.search_coins(query)
        return jsonify(results), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@crypto_bp.route('/coins/trending', methods=['GET'])
@limiter.limit("5 per minute")
def get_trending():
    try:
        from app import crypto_service
        trending = crypto_service.get_trending()
        return jsonify(trending), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@crypto_bp.route('/coins/prices', methods=['POST'])
@limiter.limit("30 per minute")
def get_prices():
    try:
        data = request.get_json()
        coin_ids = data.get('coin_ids', '')
        vs_currencies = data.get('vs_currencies', 'usd')
        
        if not coin_ids:
            return jsonify({'error': 'coin_ids required'}), 400
        
        from app import crypto_service
        prices = crypto_service.get_price(coin_ids, vs_currencies)
        return jsonify(prices), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@crypto_bp.route('/coins/<coin_id>', methods=['GET'])
@limiter.limit("20 per minute")
def get_coin_details(coin_id):
    try:
        from app import crypto_service
        details = crypto_service.get_coin_details(coin_id)
        return jsonify(details), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@crypto_bp.route('/coins/market', methods=['GET'])
@limiter.limit("10 per minute")
def get_market_data():
    try:
        vs_currency = request.args.get('vs_currency', 'usd')
        per_page = int(request.args.get('per_page', 100))
        page = int(request.args.get('page', 1))
        
        from app import crypto_service
        market_data = crypto_service.get_market_data(vs_currency, per_page, page)
        return jsonify(market_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500