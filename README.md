# AI Trading Assistant

An intelligent, autonomous trading assistant designed to optimize forex market trends and provide data-driven trading recommendations. This system analyzes market data using advanced technical indicators and machine learning principles to help make informed trading decisions.

## Features

✨ **Market Analysis**
- Real-time forex data fetching from OANDA API
- Multiple technical indicators (MA, EMA, RSI, MACD, Bollinger Bands, ATR)
- Trend detection and pattern recognition
- Multi-timeframe analysis support

🤖 **Intelligent Signal Generation**
- Automated trading signal generation based on multiple indicators
- Signal strength calculation (0-1 scale)
- BUY/SELL/HOLD recommendations
- Consensus-based decision making

⚠️ **Risk Management**
- Position sizing based on account risk percentage
- Stop-loss and take-profit calculation
- Dynamic risk-reward ratios
- Maximum position limits
- Margin monitoring

📊 **Performance Tracking**
- Account metrics monitoring
- Trade validation system
- Logging and reporting
- Historical data analysis

🔗 **Integration Ready**
- OANDA Forex API integration
- Extensible architecture for other brokers
- API-ready for third-party tools
- Modular design for easy customization

## Installation

### Prerequisites
- Python 3.8+
- pip
- Virtual environment (recommended)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/georgendichu7-hue/ai-trading-assistant.git
   cd ai-trading-assistant
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API credentials**
   ```bash
   cp .env.example .env
   # Edit .env with your OANDA API credentials
   ```

## Configuration

### OANDA API Setup

1. Create account at [OANDA](https://www.oanda.com)
2. Generate API token in Account Settings
3. Add to `.env`:
   ```
   OANDA_API_KEY=your_key_here
   OANDA_ACCOUNT_ID=your_account_id
   ```

### Trading Parameters

Edit `config.py` to customize:

```python
# Risk Management
RISK_PER_TRADE = 0.02  # 2% per trade
MAX_POSITIONS = 5
STOP_LOSS_PIPS = 50
TAKE_PROFIT_RATIO = 2.0  # 1:2 risk-reward

# Technical Analysis
MA_SHORT = 20
MA_LONG = 50
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
```

## Usage

### Quick Start

```bash
python main.py
```

This will:
1. Fetch latest market data for EUR_USD, GBP_USD, USD_JPY
2. Analyze using technical indicators
3. Generate trading signals
4. Display recommendations
5. Show account status

### Basic Python Usage

```python
from main import TradingAssistant

# Initialize
assistant = TradingAssistant(account_balance=10000)

# Run analysis
signals = assistant.run_analysis(
    instruments=['EUR_USD', 'GBP_USD'],
    timeframe='H1'
)

# Display results
assistant.print_signals(signals)

# Validate trades
valid_trades = assistant.validate_and_execute(signals)
```

### Advanced Usage

#### Fetch Data
```python
from data_fetcher import DataFetcher

fetcher = DataFetcher()
data = fetcher.fetch_candles('EUR_USD', granularity='H1', count=500)
```

#### Add Indicators
```python
from indicators import TechnicalIndicators

data = TechnicalIndicators.add_all_indicators(data)
print(data[['close', 'MA_20', 'RSI', 'MACD']].tail())
```

#### Generate Signals
```python
from trading_engine import TradingEngine

engine = TradingEngine()
signal = engine.analyze_instrument(data, 'EUR_USD')
print(f"Signal: {signal['signal']} (Strength: {signal['strength']})")
```

#### Risk Management
```python
from risk_manager import RiskManager

rm = RiskManager(account_balance=10000)

# Calculate position size
position = rm.calculate_position_size(
    entry_price=1.1050,
    stop_loss_price=1.1000
)

# Calculate SL/TP
sl_tp = rm.calculate_stop_loss_take_profit(
    entry_price=1.1050,
    signal_type='BUY'
)
```

## Technical Indicators

The system uses the following indicators:

| Indicator | Period | Usage |
|-----------|--------|-------|
| SMA (20, 50) | 20, 50 | Trend identification |
| EMA (12) | 12 | Faster trend response |
| RSI | 14 | Overbought/oversold detection |
| MACD | 12, 26, 9 | Momentum and crossovers |
| Bollinger Bands | 20, 2 SD | Support/resistance levels |
| ATR | 14 | Volatility measurement |
| Stochastic | 14, 3 | Oscillator signals |

## Signal Generation Logic

Signals are generated through consensus-based analysis:

1. **Moving Average Crossover** - SMA 20 crosses above/below SMA 50
2. **RSI Extremes** - RSI exits oversold (<30) or overbought (>70)
3. **MACD Crossover** - MACD line crosses signal line
4. **Bollinger Bands** - Price touches upper or lower band

**Signal Strength** = (Buy Signals - Sell Signals) / Total Signals

- **Strong BUY**: Strength > 0.5
- **Strong SELL**: Strength < -0.5
- **HOLD**: Strength between -0.5 and 0.5

## Risk Management

### Position Sizing
```
Position Size = Risk Amount / Pips at Risk
Risk Amount = Account Balance × Risk Percentage
```

### Stop Loss & Take Profit
```
SL = Entry ± ATR (or fixed pips)
TP = Entry ± (ATR × Risk-Reward Ratio)
```

### Validation Checks
- ✓ Maximum positions not exceeded
- ✓ No duplicate positions for same instrument
- ✓ Signal strength above threshold
- ✓ Sufficient margin available

## Project Structure

```
ai-trading-assistant/
├── main.py                 # Entry point
├── config.py               # Configuration
├── data_fetcher.py         # Data acquisition
├── indicators.py           # Technical analysis
├── trading_engine.py       # Signal generation
├── risk_manager.py         # Risk management
├── requirements.txt        # Dependencies
├── .env.example            # Environment template
├── .gitignore              # Git ignore rules
├── README.md               # This file
└── logs/                   # Log files
```

## Logging

Logs are saved to `logs/trading_assistant.log`

```python
from loguru import logger

logger.info("Information message")
logger.warning("Warning message")
logger.error("Error message")
```

## API Integration Examples

### OANDA API
```python
from data_fetcher import DataFetcher

fetcher = DataFetcher(
    api_key='your_api_key',
    account_id='your_account_id'
)

# Fetch prices
prices = fetcher.fetch_current_price('EUR_USD')

# Fetch candles
candles = fetcher.fetch_candles('EUR_USD', 'H1', count=500)
```

### Extending to Other Brokers

Add new data fetcher classes for other brokers:

```python
class InteractiveBrokersDataFetcher(DataFetcher):
    def __init__(self, api_key=None):
        # Custom initialization
        pass
    
    def fetch_candles(self, instrument, granularity, count):
        # Custom implementation
        pass
```

## Performance Metrics

Track performance with:

```python
assistant.print_account_status()
# Shows:
# - Current Balance
# - Equity
# - Open Positions
# - Margin Used
# - Available Margin
```

## Backtesting

Backtest strategies (to be implemented):

```python
from backtest import Backtester

bt = Backtester()
results = bt.run_backtest(
    instrument='EUR_USD',
    start_date='2023-01-01',
    end_date='2023-12-31',
    initial_capital=10000
)
```

## Best Practices

✅ **Do's**
- Always use stop-loss and take-profit
- Start with demo trading
- Monitor signals regularly
- Diversify across multiple pairs
- Keep risk per trade low (1-2%)
- Review logs regularly

❌ **Don'ts**
- Don't trade without stop-loss
- Don't use excessive leverage
- Don't ignore risk management
- Don't overtrade
- Don't disable validation

## Troubleshooting

### API Connection Error
```
Error: Unable to connect to OANDA API
```
**Solution**: Check API key and internet connection

### No Signals Generated
```
No signals generated
```
**Solution**: Ensure sufficient data (>50 candles) and valid instruments

### Insufficient Margin
```
Insufficient margin for position
```
**Solution**: Reduce position size or close existing positions

## Future Enhancements

- 🚀 Machine Learning models for prediction
- 📊 Backtesting framework
- 🔔 Real-time notifications
- 📱 Mobile app
- 🤖 AutoTrader integration
- 💾 Trade history database
- 📈 Performance analytics
- 🌐 Web dashboard

## Contributing

Contributions welcome! Please:

1. Fork repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## License

MIT License - see LICENSE file

## Disclaimer

⚠️ **IMPORTANT**: This tool is for educational and research purposes. Trading forex involves substantial risk. Past performance does not guarantee future results. Always:

- Use demo accounts for testing
- Start with small capital
- Never risk money you can't afford to lose
- Consult with financial advisors
- Understand all risks before trading

The authors assume no responsibility for trading losses.

## Support

For issues, questions, or suggestions:

1. Check existing issues
2. Review documentation
3. Open new GitHub issue
4. Contact maintainers

## Roadmap

- [ ] Live trading capability
- [ ] Email/SMS alerts
- [ ] Backtesting module
- [ ] Machine learning predictions
- [ ] Multiple broker support
- [ ] Web UI dashboard
- [ ] API server
- [ ] Docker containerization

---

**Last Updated**: 2024
**Version**: 1.0.0
**Status**: Active Development
