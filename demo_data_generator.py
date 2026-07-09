from datetime import datetime, timedelta
from loguru import logger
import random
import pytz

class DemoDataGenerator:
    """Generate realistic demo forex data for testing"""
    
    def __init__(self):
        self.logger = logger
    
    @staticmethod
    def generate_realistic_candles(symbol='EUR/USD', count=500, start_price=None):
        """Generate realistic OHLC candlestick data
        
        Args:
            symbol (str): Currency pair
            count (int): Number of candles to generate
            start_price (float): Starting price (uses realistic defaults if None)
            
        Returns:
            list: OHLC data
        """
        # Realistic starting prices
        prices = {
            'EUR/USD': 1.0850,
            'GBP/USD': 1.2650,
            'USD/JPY': 150.50,
            'AUD/USD': 0.6750,
            'USD/CAD': 1.3650
        }
        
        if start_price is None:
            start_price = prices.get(symbol, 1.0850)
        
        candles = []
        current_price = start_price
        current_time = datetime.now(pytz.UTC) - timedelta(hours=count)
        
        for i in range(count):
            # Random walk with trend
            trend = random.uniform(-0.0002, 0.0003)
            volatility = random.uniform(-0.0005, 0.0005)
            
            # Generate OHLC
            open_price = current_price
            close_price = current_price + trend + volatility
            
            # High and low around open/close
            high_price = max(open_price, close_price) + random.uniform(0, 0.0003)
            low_price = min(open_price, close_price) - random.uniform(0, 0.0003)
            
            volume = random.randint(100000, 5000000)
            
            candle = {
                'timestamp': current_time,
                'open': round(open_price, 5),
                'high': round(high_price, 5),
                'low': round(low_price, 5),
                'close': round(close_price, 5),
                'volume': volume,
                'symbol': symbol
            }
            
            candles.append(candle)
            current_price = close_price
            current_time += timedelta(hours=1)
        
        return candles
    
    @staticmethod
    def generate_multiple_symbols(symbols=None, count=500):
        """Generate demo data for multiple symbols
        
        Args:
            symbols (list): Currency pairs to generate
            count (int): Candles per symbol
            
        Returns:
            dict: {symbol: list of candles}
        """
        if symbols is None:
            symbols = ['EUR/USD', 'GBP/USD', 'USD/JPY']
        
        data = {}
        for symbol in symbols:
            logger.info(f"Generating demo data for {symbol}...")
            candles = DemoDataGenerator.generate_realistic_candles(symbol, count)
            data[symbol] = candles
            logger.info(f"Generated {len(candles)} candles for {symbol}")
        
        return data
    
    @staticmethod
    def get_demo_current_price(symbol='EUR/USD'):
        """Get simulated current price
        
        Args:
            symbol (str): Currency pair
            
        Returns:
            dict: Current price data
        """
        prices = {
            'EUR/USD': 1.0850,
            'GBP/USD': 1.2650,
            'USD/JPY': 150.50,
            'AUD/USD': 0.6750,
            'USD/CAD': 1.3650
        }
        
        base_price = prices.get(symbol, 1.0850)
        variance = random.uniform(-0.0010, 0.0010)
        current = base_price + variance
        
        return {
            'last': round(current, 5),
            'bid': round(current - 0.0002, 5),
            'ask': round(current + 0.0002, 5),
            'timestamp': datetime.now(pytz.UTC)
        }
