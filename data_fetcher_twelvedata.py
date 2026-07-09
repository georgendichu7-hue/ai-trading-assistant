import requests
from datetime import datetime
from loguru import logger
from config import TradingConfig
import pytz
import json

class TwelveDataFetcher:
    """Fetch forex market data from Twelve Data API"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or TradingConfig.TWELVE_DATA_API_KEY
        self.base_url = TradingConfig.TWELVE_DATA_BASE_URL
        
        if not self.api_key:
            logger.error("TWELVE_DATA_API_KEY not found in .env file")
            raise ValueError("API key is required")
    
    def _make_request(self, endpoint, params):
        """Make API request to Twelve Data"""
        try:
            url = f"{self.base_url}/{endpoint}"
            params['apikey'] = self.api_key
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request error: {str(e)}")
            return None
    
    def fetch_candles(self, symbol, interval='1h', count=500):
        """Fetch candlestick data from Twelve Data
        
        Args:
            symbol (str): Currency pair (e.g., 'EUR/USD')
            interval (str): Timeframe (1min, 5min, 15min, 30min, 1h, 4h, 1day)
            count (int): Number of candles to fetch
            
        Returns:
            list: OHLC data
        """
        try:
            params = {
                'symbol': symbol,
                'interval': interval,
                'format': 'JSON'
            }
            
            data = self._make_request('time_series', params)
            
            if not data:
                logger.warning(f"No data returned for {symbol}")
                return []
            
            if data.get('status') == 'error':
                logger.error(f"API Error: {data.get('message')}")
                return []
            
            candles = data.get('values', [])
            
            if not candles:
                logger.warning(f"No candles returned for {symbol}")
                return []
            
            # Parse candlestick data
            records = []
            for candle in candles[:count]:
                try:
                    record = {
                        'timestamp': datetime.fromisoformat(candle['datetime'].replace('Z', '+00:00')),
                        'open': float(candle['open']),
                        'high': float(candle['high']),
                        'low': float(candle['low']),
                        'close': float(candle['close']),
                        'volume': int(candle.get('volume', 0)),
                        'symbol': symbol
                    }
                    records.append(record)
                except (ValueError, KeyError) as e:
                    logger.warning(f"Error parsing candle: {str(e)}")
                    continue
            
            # Reverse to get chronological order
            records.reverse()
            logger.info(f"Fetched {len(records)} candles for {symbol}")
            
            return records
            
        except Exception as e:
            logger.error(f"Error fetching candles for {symbol}: {str(e)}")
            return []
    
    def fetch_current_price(self, symbol):
        """Get current bid/ask prices
        
        Args:
            symbol (str): Currency pair (e.g., 'EUR/USD')
            
        Returns:
            dict: {'bid': float, 'ask': float, 'last': float, 'timestamp': datetime}
        """
        try:
            params = {
                'symbol': symbol,
                'format': 'JSON'
            }
            
            data = self._make_request('quote', params)
            
            if not data or data.get('status') == 'error':
                logger.warning(f"Could not fetch price for {symbol}")
                return None
            
            return {
                'last': float(data.get('last_price', 0)),
                'bid': float(data.get('bid', data.get('last_price', 0))),
                'ask': float(data.get('ask', data.get('last_price', 0))),
                'timestamp': datetime.now(pytz.UTC)
            }
            
        except Exception as e:
            logger.error(f"Error fetching current price for {symbol}: {str(e)}")
            return None
    
    def fetch_multiple_symbols(self, symbols, interval='1h', count=500):
        """Fetch data for multiple symbols
        
        Args:
            symbols (list): List of currency pairs
            interval (str): Timeframe
            count (int): Number of candles
            
        Returns:
            dict: {symbol: list of candles}
        """
        data = {}
        for symbol in symbols:
            logger.info(f"Fetching data for {symbol}...")
            candles = self.fetch_candles(symbol, interval, count)
            if candles:
                data[symbol] = candles
        return data
    
    def validate_connection(self):
        """Test API connection"""
        try:
            logger.info("Testing Twelve Data API connection...")
            price = self.fetch_current_price('EUR/USD')
            
            if price:
                logger.info(f"✅ Connection successful! EUR/USD: {price['last']:.5f}")
                return True
            else:
                logger.error("❌ Connection failed")
                return False
        except Exception as e:
            logger.error(f"❌ Connection test failed: {str(e)}")
            return False
