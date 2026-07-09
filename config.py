import os
from dotenv import load_dotenv
import yaml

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
    
    # API Configuration
    OANDA_API_KEY = os.getenv('OANDA_API_KEY', '')
    OANDA_ACCOUNT_ID = os.getenv('OANDA_ACCOUNT_ID', '')
    OANDA_BASE_URL = os.getenv('OANDA_BASE_URL', 'https://api-fxpractice.oanda.com')
    
    # Trading Parameters
    DEFAULT_INSTRUMENTS = ['EUR_USD', 'GBP_USD', 'USD_JPY', 'USD_CAD', 'AUD_USD']
    TIMEFRAMES = ['M5', 'M15', 'M30', 'H1', 'H4', 'D']
    DEFAULT_TIMEFRAME = 'H1'
    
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
    
    @classmethod
    def load_from_yaml(cls, filepath):
        """Load configuration from YAML file"""
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                config_data = yaml.safe_load(f)
                for key, value in config_data.items():
                    if hasattr(cls, key):
                        setattr(cls, key, value)

# Environment-based configuration
env = os.getenv('FLASK_ENV', 'development')
if env == 'production':
    app_config = ProductionConfig()
else:
    app_config = DevelopmentConfig()
