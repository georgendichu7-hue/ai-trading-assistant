from loguru import logger
from datetime import datetime

class TechnicalIndicators:
    """Calculate technical analysis indicators without pandas/numpy"""
    
    @staticmethod
    def moving_average(data, period, price_key='close'):
        """Simple Moving Average (SMA)"""
        if len(data) < period:
            return None
        
        prices = [candle[price_key] for candle in data[-period:]]
        return sum(prices) / len(prices)
    
    @staticmethod
    def exponential_moving_average(data, period, price_key='close'):
        """Exponential Moving Average (EMA)"""
        if len(data) < period:
            return None
        
        k = 2 / (period + 1)
        prices = [candle[price_key] for candle in data]
        
        ema = prices[0]
        for price in prices[1:]:
            ema = price * k + ema * (1 - k)
        
        return ema
    
    @staticmethod
    def rsi(data, period=14, price_key='close'):
        """Relative Strength Index (RSI)"""
        if len(data) < period + 1:
            return None
        
        prices = [candle[price_key] for candle in data]
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def macd(data, fast=12, slow=26, signal=9, price_key='close'):
        """MACD (Moving Average Convergence Divergence)"""
        if len(data) < slow:
            return None, None, None
        
        ema_fast = TechnicalIndicators.exponential_moving_average(data, fast, price_key)
        ema_slow = TechnicalIndicators.exponential_moving_average(data, slow, price_key)
        
        if ema_fast is None or ema_slow is None:
            return None, None, None
        
        macd_line = ema_fast - ema_slow
        
        # For signal line, we'd need historical MACD values
        # Simplified: use current MACD as approximation
        signal_line = macd_line
        histogram = 0
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(data, period=20, std_dev=2, price_key='close'):
        """Bollinger Bands"""
        if len(data) < period:
            return None, None, None
        
        prices = [candle[price_key] for candle in data[-period:]]
        sma = sum(prices) / len(prices)
        
        # Calculate standard deviation
        variance = sum((p - sma) ** 2 for p in prices) / len(prices)
        std = variance ** 0.5
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return upper_band, sma, lower_band
    
    @staticmethod
    def atr(data, period=14):
        """Average True Range"""
        if len(data) < period + 1:
            return None
        
        true_ranges = []
        
        for i in range(1, len(data)):
            high_low = data[i]['high'] - data[i]['low']
            high_close = abs(data[i]['high'] - data[i-1]['close'])
            low_close = abs(data[i]['low'] - data[i-1]['close'])
            
            tr = max(high_low, high_close, low_close)
            true_ranges.append(tr)
        
        atr = sum(true_ranges[-period:]) / period
        return atr
    
    @staticmethod
    def add_all_indicators(data):
        """Add all indicators to data"""
        try:
            if not data or len(data) < 50:
                logger.warning("Not enough data to calculate indicators")
                return data
            
            # Add indicators
            data_with_indicators = []
            
            for i, candle in enumerate(data):
                candle_data = dict(candle)  # Create copy
                
                # Calculate indicators using data up to this point
                data_slice = data[:i+1]
                
                candle_data['MA_20'] = TechnicalIndicators.moving_average(data_slice, 20)
                candle_data['MA_50'] = TechnicalIndicators.moving_average(data_slice, 50)
                candle_data['EMA_12'] = TechnicalIndicators.exponential_moving_average(data_slice, 12)
                candle_data['RSI'] = TechnicalIndicators.rsi(data_slice, period=14)
                
                macd, macd_signal, macd_hist = TechnicalIndicators.macd(data_slice)
                candle_data['MACD'] = macd
                candle_data['MACD_Signal'] = macd_signal
                candle_data['MACD_Hist'] = macd_hist
                
                bb_upper, bb_middle, bb_lower = TechnicalIndicators.bollinger_bands(data_slice)
                candle_data['BB_Upper'] = bb_upper
                candle_data['BB_Middle'] = bb_middle
                candle_data['BB_Lower'] = bb_lower
                
                candle_data['ATR'] = TechnicalIndicators.atr(data_slice)
                
                data_with_indicators.append(candle_data)
            
            logger.info("All indicators added successfully")
            return data_with_indicators
            
        except Exception as e:
            logger.error(f"Error adding indicators: {str(e)}")
            return data
