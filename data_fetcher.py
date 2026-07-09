import requests
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
from config import TradingConfig
import pytz

class DataFetcher:
    """Fetch forex market data from various APIs"""
    
    def __init__(self, api_key=None, account_id=None):
        self.api_key = api_key or TradingConfig.OANDA_API_KEY
        self.account_id = account_id or TradingConfig.OANDA_ACCOUNT_ID
        self.base_url = TradingConfig.OANDA_BASE_URL
        self.headers = self._get_headers()
        
    def _get_headers(self):
        """Prepare request headers"""
        return {
            'Authorization': f'Bearer {self.api_key}',
            'AcceptDatetimeFormat': 'UNIX',
            'ContentType': 'application/json'
        }
    
    def fetch_candles(self, instrument, granularity='H1', count=500):
        """Fetch candlestick data from OANDA API
        
        Args:
            instrument (str): Currency pair (e.g., 'EUR_USD')
            granularity (str): Timeframe (M5, M15, M30, H1, H4, D)
            count (int): Number of candles to fetch
            
        Returns:
            pd.DataFrame: OHLC data
        """
        try:
            url = f"{self.base_url}/v3/instruments/{instrument}/candles"
            params = {
                'granularity': granularity,
                'count': count,
                'price': 'MBAB'
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            candles = data.get('candles', [])
            
            if not candles:
                logger.warning(f"No candles returned for {instrument}")
                return pd.DataFrame()
            
            # Parse candlestick data
            records = []
            for candle in candles:
                record = {
                    'timestamp': datetime.fromtimestamp(
                        int(candle['time']), 
                        tz=pytz.UTC
                    ),
                    'open': float(candle['mid']['o']),
                    'high': float(candle['mid']['h']),
                    'low': float(candle['mid']['l']),
                    'close': float(candle['mid']['c']),
                    'volume': int(candle.get('volume', 0)),
                    'instrument': instrument
                }
                records.append(record)
            
            df = pd.DataFrame(records)
            df = df.sort_values('timestamp').reset_index(drop=True)
            logger.info(f"Fetched {len(df)} candles for {instrument}")
            
            return df
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching candles for {instrument}: {str(e)}")
            return pd.DataFrame()
    
    def fetch_current_price(self, instrument):
        """Get current bid/ask prices
        
        Args:
            instrument (str): Currency pair
            
        Returns:
            dict: {'bid': float, 'ask': float, 'timestamp': datetime}
        """
        try:
            url = f"{self.base_url}/v3/accounts/{self.account_id}/pricing"
            params = {'instruments': instrument}
            
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            prices = data.get('prices', [])
            
            if prices:
                price = prices[0]
                return {
                    'bid': float(price['bids'][0]['price']),
                    'ask': float(price['asks'][0]['price']),
                    'timestamp': datetime.now(pytz.UTC)
                }
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching current price for {instrument}: {str(e)}")
            return None
    
    def fetch_multiple_instruments(self, instruments, granularity='H1', count=500):
        """Fetch data for multiple instruments
        
        Args:
            instruments (list): List of currency pairs
            granularity (str): Timeframe
            count (int): Number of candles
            
        Returns:
            dict: {instrument: DataFrame}
        """
        data = {}
        for instrument in instruments:
            df = self.fetch_candles(instrument, granularity, count)
            if not df.empty:
                data[instrument] = df
        return data
