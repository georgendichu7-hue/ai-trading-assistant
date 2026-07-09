import pandas as pd
from loguru import logger
from config import TradingConfig
from indicators import TechnicalIndicators
from datetime import datetime

class TradingEngine:
    """Generate trading signals based on technical analysis"""
    
    def __init__(self):
        self.config = TradingConfig
        self.signals = []
        
    def analyze_instrument(self, df, instrument):
        """Analyze single instrument and generate signal
        
        Args:
            df (pd.DataFrame): OHLC data with indicators
            instrument (str): Currency pair
            
        Returns:
            dict: Trading signal with details
        """
        if df.empty or len(df) < 50:
            return None
        
        # Get latest values
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        signal = {
            'timestamp': latest['timestamp'],
            'instrument': instrument,
            'price': latest['close'],
            'signal': 'HOLD',
            'strength': 0,
            'indicators': {}
        }
        
        # Extract indicator values
        ma_20 = latest['MA_20']
        ma_50 = latest['MA_50']
        rsi = latest['RSI']
        macd = latest['MACD']
        macd_signal = latest['MACD_Signal']
        bb_upper = latest['BB_Upper']
        bb_lower = latest['BB_Lower']
        
        signal['indicators'] = {
            'MA_20': float(ma_20) if pd.notna(ma_20) else None,
            'MA_50': float(ma_50) if pd.notna(ma_50) else None,
            'RSI': float(rsi) if pd.notna(rsi) else None,
            'MACD': float(macd) if pd.notna(macd) else None,
            'BB_Upper': float(bb_upper) if pd.notna(bb_upper) else None,
            'BB_Lower': float(bb_lower) if pd.notna(bb_lower) else None,
        }
        
        # Initialize signal strength
        buy_signals = 0
        sell_signals = 0
        total_signals = 0
        
        # Moving Average Strategy
        if pd.notna(ma_20) and pd.notna(ma_50):
            total_signals += 1
            if ma_20 > ma_50 and prev['MA_20'] <= prev['MA_50']:
                buy_signals += 1
            elif ma_20 < ma_50 and prev['MA_20'] >= prev['MA_50']:
                sell_signals += 1
        
        # RSI Strategy
        if pd.notna(rsi):
            total_signals += 1
            if rsi < self.config.RSI_OVERSOLD and prev['RSI'] >= self.config.RSI_OVERSOLD:
                buy_signals += 1
            elif rsi > self.config.RSI_OVERBOUGHT and prev['RSI'] <= self.config.RSI_OVERBOUGHT:
                sell_signals += 1
        
        # MACD Strategy
        if pd.notna(macd) and pd.notna(macd_signal):
            total_signals += 1
            if macd > macd_signal and prev['MACD'] <= prev['MACD_Signal']:
                buy_signals += 1
            elif macd < macd_signal and prev['MACD'] >= prev['MACD_Signal']:
                sell_signals += 1
        
        # Bollinger Bands Strategy
        if pd.notna(bb_lower) and pd.notna(bb_upper):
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
        """Analyze multiple instruments
        
        Args:
            data_dict (dict): {instrument: DataFrame}
            
        Returns:
            list: Trading signals for all instruments
        """
        signals = []
        
        for instrument, df in data_dict.items():
            # Add indicators
            df = TechnicalIndicators.add_all_indicators(df)
            
            # Generate signal
            signal = self.analyze_instrument(df, instrument)
            if signal:
                signals.append(signal)
                logger.info(f"{instrument}: {signal['signal']} (Strength: {signal['strength']:.2f})")
        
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
