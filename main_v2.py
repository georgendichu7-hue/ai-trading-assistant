#!/usr/bin/env python3
"""
AI Trading Assistant - Main Entry Point
Autonomous trading system for forex market analysis using Twelve Data API
"""

import os
import sys
from datetime import datetime
from loguru import logger
from config import TradingConfig, app_config
from data_fetcher_twelvedata import TwelveDataFetcher
from trading_engine_v2 import TradingEngine
from risk_manager import RiskManager
from indicators_simple import TechnicalIndicators

# Configure logging
os.makedirs('logs', exist_ok=True)
logger.add(
    TradingConfig.LOG_FILE,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
    level=TradingConfig.LOG_LEVEL,
    rotation="500 MB"
)

class TradingAssistant:
    """Main AI Trading Assistant class"""
    
    def __init__(self, account_balance=10000):
        try:
            self.logger = logger
            self.data_fetcher = TwelveDataFetcher()
            self.trading_engine = TradingEngine()
            self.risk_manager = RiskManager(account_balance)
        except ValueError as e:
            self.logger.error(f"Initialization error: {str(e)}")
            raise
        
    def run_analysis(self, symbols=None, timeframe='1h', candle_count=500):
        """Run complete market analysis
        
        Args:
            symbols (list): Currency pairs to analyze
            timeframe (str): Candlestick timeframe
            candle_count (int): Number of candles to fetch
        """
        if symbols is None:
            symbols = TradingConfig.DEFAULT_INSTRUMENTS
        
        self.logger.info(f"Starting analysis for {len(symbols)} symbols")
        self.logger.info(f"Timeframe: {timeframe}")
        self.logger.info(f"Fetching {candle_count} candles per symbol")
        
        # Fetch data
        self.logger.info("Fetching market data...")
        data = self.data_fetcher.fetch_multiple_symbols(
            symbols, 
            interval=timeframe,
            count=candle_count
        )
        
        if not data:
            self.logger.error("No data fetched")
            return []
        
        # Analyze and generate signals
        self.logger.info("Analyzing symbols...")
        signals = self.trading_engine.analyze_multiple(data)
        
        return signals
    
    def print_signals(self, signals):
        """Print trading signals in formatted table
        
        Args:
            signals (list): Trading signals
        """
        if not signals:
            print("\nNo signals generated.\n")
            return
        
        print("\n" + "="*80)
        print(f"{'TRADING SIGNALS':<80}")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        for signal in signals:
            print(f"\nSymbol: {signal['symbol']}")
            print(f"Price: {signal['price']:.5f}")
            print(f"Signal: {signal['signal']} (Strength: {signal['strength']:.2f})")
            print(f"Indicators:")
            for ind, val in signal['indicators'].items():
                if val is not None:
                    print(f"  {ind}: {val}")
        
        print("\n" + "="*80 + "\n")
    
    def validate_and_execute(self, signals):
        """Validate signals and prepare for execution
        
        Args:
            signals (list): Trading signals
            
        Returns:
            list: Valid trades ready for execution
        """
        valid_trades = []
        
        for signal in signals:
            # Validate trade
            validation = self.risk_manager.validate_trade(
                signal, 
                current_positions=self.risk_manager.positions
            )
            
            if validation['valid']:
                # Calculate position details
                sl_tp = self.risk_manager.calculate_stop_loss_take_profit(
                    signal['price'],
                    signal['signal']
                )
                
                trade = {
                    'symbol': signal['symbol'],
                    'type': signal['signal'],
                    'entry_price': signal['price'],
                    'stop_loss': sl_tp['stop_loss'],
                    'take_profit': sl_tp['take_profit'],
                    'signal_strength': signal['strength'],
                    'timestamp': signal['timestamp']
                }
                
                valid_trades.append(trade)
                self.logger.info(f"Valid trade prepared: {trade['symbol']} {trade['type']}")
            else:
                self.logger.warning(
                    f"Trade invalid for {signal['symbol']}: {validation['reason']}"
                )
        
        return valid_trades
    
    def print_account_status(self):
        """Print account metrics"""
        metrics = self.risk_manager.get_account_metrics()
        
        print("\n" + "="*80)
        print(f"{'ACCOUNT STATUS':<80}")
        print("="*80)
        print(f"Balance: ${metrics['balance']:,.2f}")
        print(f"Equity: ${metrics['equity']:,.2f}")
        print(f"Open Positions: {metrics['open_positions']}")
        print(f"Margin Used: ${metrics['margin_used']:,.2f}")
        print(f"Margin Available: ${metrics['margin_available']:,.2f}")
        print("="*80 + "\n")

def main():
    """Main entry point"""
    
    print("\n" + "="*80)
    print("AI TRADING ASSISTANT - Market Analysis System")
    print("="*80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Environment: {'Production' if app_config.DEBUG == False else 'Development'}")
    print("="*80 + "\n")
    
    try:
        # Initialize assistant
        assistant = TradingAssistant(account_balance=10000)
        
        # Test connection first
        print("Testing Twelve Data API connection...")
        if not assistant.data_fetcher.validate_connection():
            print("\n❌ Failed to connect to Twelve Data API")
            print("Please check your API key in the .env file")
            return
        
        print("✅ Connection successful!\n")
        
        # Run analysis with more candles for better indicators
        signals = assistant.run_analysis(
            symbols=['EUR/USD', 'GBP/USD', 'USD/JPY'],
            timeframe='1h',
            candle_count=500
        )
        
        # Display signals
        assistant.print_signals(signals)
        
        # Validate and prepare trades
        if signals:
            valid_trades = assistant.validate_and_execute(signals)
            print(f"Valid Trades Ready: {len(valid_trades)}")
            for trade in valid_trades:
                print(f"  {trade['symbol']}: {trade['type']} @ {trade['entry_price']:.5f}")
        
        # Show account status
        assistant.print_account_status()
        
        logger.info("Analysis completed successfully")
        print("✓ Analysis completed. Check logs/trading_assistant.log for details.\n")
        
    except ValueError as e:
        print(f"\n❌ Error: {str(e)}")
        print("Please ensure TWELVE_DATA_API_KEY is set in your .env file")
        logger.error(f"ValueError: {str(e)}")
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        print("\n\nApplication terminated.\n")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        print(f"\nFatal error: {str(e)}\n")
        sys.exit(1)

if __name__ == '__main__':
    main()
