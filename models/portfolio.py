from datetime import datetime
from bson import ObjectId

class Portfolio:
    @staticmethod
    def create_transaction(db, user_id, transaction_data):
        transaction = {
            'user_id': ObjectId(user_id),
            'crypto_id': transaction_data['crypto_id'],
            'symbol': transaction_data['symbol'],
            'name': transaction_data['name'],
            'amount': float(transaction_data['amount']),
            'price': float(transaction_data['price']),
            'transaction_type': transaction_data['transaction_type'],  # 'buy' or 'sell'
            'date': transaction_data.get('date', datetime.utcnow()),
            'created_at': datetime.utcnow()
        }
        
        result = db.transactions.insert_one(transaction)
        return str(result.inserted_id)
    
    @staticmethod
    def get_user_transactions(db, user_id):
        transactions = db.transactions.find(
            {'user_id': ObjectId(user_id)}
        ).sort('date', -1)
        
        return [{
            '_id': str(t['_id']),
            'crypto_id': t['crypto_id'],
            'symbol': t['symbol'],
            'name': t['name'],
            'amount': t['amount'],
            'price': t['price'],
            'transaction_type': t['transaction_type'],
            'date': t['date'],
            'total': t['amount'] * t['price']
        } for t in transactions]
    
    @staticmethod
    def get_portfolio_summary(db, user_id):
        pipeline = [
            {'$match': {'user_id': ObjectId(user_id)}},
            {'$group': {
                '_id': '$crypto_id',
                'symbol': {'$first': '$symbol'},
                'name': {'$first': '$name'},
                'total_amount': {'$sum': {
                    '$cond': [
                        {'$eq': ['$transaction_type', 'buy']},
                        '$amount',
                        {'$multiply': ['$amount', -1]}
                    ]
                }},
                'avg_price': {'$avg': '$price'},
                'transactions': {'$push': {
                    'type': '$transaction_type',
                    'amount': '$amount',
                    'price': '$price',
                    'date': '$date'
                }}
            }},
            {'$match': {'total_amount': {'$gt': 0}}}
        ]
        
        return list(db.transactions.aggregate(pipeline))

class User:
    @staticmethod
    def create_user(db, email, password_hash):
        user = {
            'email': email,
            'password_hash': password_hash,
            'created_at': datetime.utcnow()
        }
        
        result = db.users.insert_one(user)
        return str(result.inserted_id)
    
    @staticmethod
    def find_by_email(db, email):
        user = db.users.find_one({'email': email})
        if user:
            user['_id'] = str(user['_id'])
        return user
    
    @staticmethod
    def find_by_id(db, user_id):
        user = db.users.find_one({'_id': ObjectId(user_id)})
        if user:
            user['_id'] = str(user['_id'])
        return user