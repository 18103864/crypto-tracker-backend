import requests
import time
from typing import Dict, List, Optional

class CryptoService:
    def __init__(self, api_key: Optional[str] = None):
        self.base_url = "https://api.coingecko.com/api/v3"
        self.api_key = api_key
        self.session = requests.Session()
        
        if api_key:
            self.session.headers.update({'x-cg-demo-api-key': api_key})
    
    def get_coin_list(self) -> List[Dict]:
        """Get list of all available cryptocurrencies"""
        try:
            response = self.session.get(f"{self.base_url}/coins/list")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching coin list: {e}")
            return []
    
    def get_price(self, coin_ids: str, vs_currencies: str = "usd") -> Dict:
        """Get current prices for specified coins"""
        try:
            params = {
                'ids': coin_ids,
                'vs_currencies': vs_currencies,
                'include_market_cap': 'true',
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true',
                'include_last_updated_at': 'true'
            }
            
            response = self.session.get(f"{self.base_url}/simple/price", params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching prices: {e}")
            return {}
    
    def get_coin_details(self, coin_id: str) -> Dict:
        """Get detailed information about a specific coin"""
        try:
            params = {
                'localization': 'false',
                'tickers': 'false',
                'market_data': 'true',
                'community_data': 'false',
                'developer_data': 'false',
                'sparkline': 'false'
            }
            
            response = self.session.get(f"{self.base_url}/coins/{coin_id}", params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching coin details: {e}")
            return {}
    
    def search_coins(self, query: str) -> Dict:
        """Search for cryptocurrencies"""
        try:
            params = {'query': query}
            response = self.session.get(f"{self.base_url}/search", params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error searching coins: {e}")
            return {}
    
    def get_trending(self) -> Dict:
        """Get trending cryptocurrencies"""
        try:
            response = self.session.get(f"{self.base_url}/search/trending")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching trending coins: {e}")
            return {}
    
    def get_market_data(self, vs_currency: str = "usd", per_page: int = 100, page: int = 1) -> List[Dict]:
        """Get market data for cryptocurrencies"""
        try:
            params = {
                'vs_currency': vs_currency,
                'order': 'market_cap_desc',
                'per_page': per_page,
                'page': page,
                'sparkline': 'false',
                'price_change_percentage': '24h,7d'
            }
            
            response = self.session.get(f"{self.base_url}/coins/markets", params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching market data: {e}")
            return []