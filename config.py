import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    DEBUG = False
    TESTING = False
    
class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    
class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = "INFO"

class TradingConfig:
    """Trading specific configuration"""
    
    # Twelve Data API Configuration
    TWELVE_DATA_API_KEY = os.getenv('TWELVE_DATA_API_KEY', '')
    TWELVE_DATA_BASE_URL = os.getenv('TWELVE_DATA_BASE_URL', 'https://api.twelvedata.com')
    
    # Trading Parameters
    DEFAULT_INSTRUMENTS = ['EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/CAD', 'AUD/USD']
    TIMEFRAMES = ['1min', '5min', '15min', '30min', '1h', '4h', '1day']
    DEFAULT_TIMEFRAME = '1h'
    
    # Risk Management
    RISK_PER_TRADE = 0.02  # 2% per trade
    MAX_POSITIONS = 5
    MAX_LEVERAGE = 50
    STOP_LOSS_PIPS = 50
    TAKE_PROFIT_RATIO = 2.0  # 1:2 risk-reward
    
    # Technical Analysis
    MA_SHORT = 20
    MA_LONG = 50
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30
    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9
    
    # Data Configuration
    CANDLESTICK_COUNT = 500
    DATA_RETENTION_DAYS = 90
    
    # Logging
    LOG_FILE = 'logs/trading_assistant.log'
    LOG_LEVEL = 'INFO'

# Environment-based configuration
env = os.getenv('FLASK_ENV', 'development')
if env == 'production':
    app_config = ProductionConfig()
else:
    app_config = DevelopmentConfig()
