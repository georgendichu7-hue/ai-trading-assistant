import numpy as np
import pandas as pd
from loguru import logger

class TechnicalIndicators:
    """Calculate technical analysis indicators"""
    
    @staticmethod
    def moving_average(data, period, column='close'):
        """Simple Moving Average (SMA)"""
        return data[column].rolling(window=period).mean()
    
    @staticmethod
    def exponential_moving_average(data, period, column='close'):
        """Exponential Moving Average (EMA)"""
        return data[column].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def rsi(data, period=14, column='close'):
        """Relative Strength Index (RSI)"""
        delta = data[column].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def macd(data, fast=12, slow=26, signal=9, column='close'):
        """MACD (Moving Average Convergence Divergence)"""
        ema_fast = data[column].ewm(span=fast, adjust=False).mean()
        ema_slow = data[column].ewm(span=slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(data, period=20, std_dev=2, column='close'):
        """Bollinger Bands"""
        sma = data[column].rolling(window=period).mean()
        std = data[column].rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return upper_band, sma, lower_band
    
    @staticmethod
    def atr(data, period=14):
        """Average True Range"""
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def stochastic(data, k_period=14, d_period=3, column='close'):
        """Stochastic Oscillator"""
        low_min = data[column].rolling(window=k_period).min()
        high_max = data[column].rolling(window=k_period).max()
        
        k_percent = 100 * (data[column] - low_min) / (high_max - low_min)
        d_percent = k_percent.rolling(window=d_period).mean()
        
        return k_percent, d_percent
    
    @staticmethod
    def add_all_indicators(data, config_dict=None):
        """Add all indicators to dataframe"""
        try:
            # Moving Averages
            data['MA_20'] = TechnicalIndicators.moving_average(data, 20)
            data['MA_50'] = TechnicalIndicators.moving_average(data, 50)
            data['EMA_12'] = TechnicalIndicators.exponential_moving_average(data, 12)
            
            # RSI
            data['RSI'] = TechnicalIndicators.rsi(data, period=14)
            
            # MACD
            data['MACD'], data['MACD_Signal'], data['MACD_Hist'] = TechnicalIndicators.macd(data)
            
            # Bollinger Bands
            data['BB_Upper'], data['BB_Middle'], data['BB_Lower'] = TechnicalIndicators.bollinger_bands(data)
            
            # ATR
            data['ATR'] = TechnicalIndicators.atr(data)
            
            # Stochastic
            data['Stoch_K'], data['Stoch_D'] = TechnicalIndicators.stochastic(data)
            
            logger.info("All indicators added successfully")
            return data
            
        except Exception as e:
            logger.error(f"Error adding indicators: {str(e)}")
            return data
