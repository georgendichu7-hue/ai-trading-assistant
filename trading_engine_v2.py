from loguru import logger
from config import TradingConfig
from indicators_simple import TechnicalIndicators
from datetime import datetime

class TradingEngine:
    """Generate trading signals based on technical analysis"""
    
    def __init__(self):
        self.config = TradingConfig
        self.signals = []
        
    def analyze_symbol(self, data, symbol):
        """Analyze single symbol and generate signal
        
        Args:
            data (list): OHLC data with indicators
            symbol (str): Currency pair
            
        Returns:
            dict: Trading signal with details
        """
        if not data or len(data) < 50:
            return None
        
        # Get latest and previous candles
        latest = data[-1]
        prev = data[-2] if len(data) > 1 else data[-1]
        
        signal = {
            'timestamp': latest.get('timestamp', datetime.now()),
            'symbol': symbol,
            'price': latest.get('close', 0),
            'signal': 'HOLD',
            'strength': 0,
            'indicators': {}
        }
        
        # Extract indicator values
        ma_20 = latest.get('MA_20')
        ma_50 = latest.get('MA_50')
        rsi = latest.get('RSI')
        macd = latest.get('MACD')
        macd_signal = latest.get('MACD_Signal')
        bb_upper = latest.get('BB_Upper')
        bb_lower = latest.get('BB_Lower')
        
        signal['indicators'] = {
            'MA_20': round(ma_20, 5) if ma_20 else None,
            'MA_50': round(ma_50, 5) if ma_50 else None,
            'RSI': round(rsi, 2) if rsi else None,
            'MACD': round(macd, 6) if macd else None,
            'BB_Upper': round(bb_upper, 5) if bb_upper else None,
            'BB_Lower': round(bb_lower, 5) if bb_lower else None,
        }
        
        # Count signals
        buy_signals = 0
        sell_signals = 0
        total_signals = 0
        
        # Moving Average Strategy
        if ma_20 is not None and ma_50 is not None:
            total_signals += 1
            prev_ma_20 = prev.get('MA_20')
            prev_ma_50 = prev.get('MA_50')
            
            if prev_ma_20 is not None and prev_ma_50 is not None:
                if ma_20 > ma_50 and prev_ma_20 <= prev_ma_50:
                    buy_signals += 1
                elif ma_20 < ma_50 and prev_ma_20 >= prev_ma_50:
                    sell_signals += 1
        
        # RSI Strategy
        if rsi is not None:
            total_signals += 1
            prev_rsi = prev.get('RSI')
            
            if prev_rsi is not None:
                if rsi < self.config.RSI_OVERSOLD and prev_rsi >= self.config.RSI_OVERSOLD:
                    buy_signals += 1
                elif rsi > self.config.RSI_OVERBOUGHT and prev_rsi <= self.config.RSI_OVERBOUGHT:
                    sell_signals += 1
        
        # MACD Strategy
        if macd is not None and macd_signal is not None:
            total_signals += 1
            prev_macd = prev.get('MACD')
            prev_macd_signal = prev.get('MACD_Signal')
            
            if prev_macd is not None and prev_macd_signal is not None:
                if macd > macd_signal and prev_macd <= prev_macd_signal:
                    buy_signals += 1
                elif macd < macd_signal and prev_macd >= prev_macd_signal:
                    sell_signals += 1
        
        # Bollinger Bands Strategy
        if bb_lower is not None and bb_upper is not None:
            total_signals += 1
            if latest['close'] < bb_lower:
                buy_signals += 1
            elif latest['close'] > bb_upper:
                sell_signals += 1
        
        # Determine signal
        if total_signals > 0:
            signal['strength'] = (buy_signals - sell_signals) / total_signals
            
            if buy_signals > sell_signals:
                signal['signal'] = 'BUY'
            elif sell_signals > buy_signals:
                signal['signal'] = 'SELL'
        
        return signal
    
    def analyze_multiple(self, data_dict):
        """Analyze multiple symbols
        
        Args:
            data_dict (dict): {symbol: list of candles}
            
        Returns:
            list: Trading signals for all symbols
        """
        signals = []
        
        for symbol, data in data_dict.items():
            # Add indicators
            data = TechnicalIndicators.add_all_indicators(data)
            
            # Generate signal
            signal = self.analyze_symbol(data, symbol)
            if signal:
                signals.append(signal)
                logger.info(f"{symbol}: {signal['signal']} (Strength: {signal['strength']:.2f})")
        
        self.signals = signals
        return signals
    
    def get_strong_signals(self, threshold=0.5):
        """Get signals above strength threshold
        
        Args:
            threshold (float): Minimum signal strength
            
        Returns:
            list: Filtered signals
        """
        return [s for s in self.signals if abs(s['strength']) >= threshold]
