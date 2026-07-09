import pandas as pd
from loguru import logger
from config import TradingConfig

class RiskManager:
    """Manage trading risk and position sizing"""
    
    def __init__(self, account_balance=10000):
        self.account_balance = account_balance
        self.positions = []
        self.config = TradingConfig
        
    def calculate_position_size(self, entry_price, stop_loss_price, risk_amount=None):
        """Calculate position size based on risk management
        
        Args:
            entry_price (float): Entry price
            stop_loss_price (float): Stop loss price
            risk_amount (float): Risk in currency units (if None, uses % of account)
            
        Returns:
            dict: Position size details
        """
        if risk_amount is None:
            risk_amount = self.account_balance * self.config.RISK_PER_TRADE
        
        pips_risk = abs(entry_price - stop_loss_price) * 10000
        
        if pips_risk == 0:
            logger.warning("Stop loss equals entry price")
            return None
        
        position_size = risk_amount / pips_risk
        
        return {
            'position_size': position_size,
            'risk_amount': risk_amount,
            'pips_risk': pips_risk,
            'reward_target': entry_price + (entry_price - stop_loss_price) * self.config.TAKE_PROFIT_RATIO
        }
    
    def validate_trade(self, signal, current_positions=None):
        """Validate if trade should be executed
        
        Args:
            signal (dict): Trading signal
            current_positions (list): Current open positions
            
        Returns:
            dict: Validation result
        """
        if current_positions is None:
            current_positions = self.positions
        
        validation = {
            'valid': True,
            'reason': 'OK',
            'max_positions_reached': False,
            'insufficient_balance': False
        }
        
        # Check max positions
        if len(current_positions) >= self.config.MAX_POSITIONS:
            validation['valid'] = False
            validation['reason'] = f"Max positions ({self.config.MAX_POSITIONS}) reached"
            validation['max_positions_reached'] = True
            return validation
        
        # Check if position already exists for this instrument
        existing = [p for p in current_positions if p['instrument'] == signal['instrument']]
        if existing:
            validation['valid'] = False
            validation['reason'] = f"Position already exists for {signal['instrument']}"
            return validation
        
        # Check signal strength
        if abs(signal['strength']) < 0.3:
            validation['valid'] = False
            validation['reason'] = "Signal strength too weak"
            return validation
        
        return validation
    
    def calculate_stop_loss_take_profit(self, entry_price, signal_type, atr=None):
        """Calculate stop loss and take profit levels
        
        Args:
            entry_price (float): Entry price
            signal_type (str): 'BUY' or 'SELL'
            atr (float): Average True Range for dynamic sizing
            
        Returns:
            dict: Stop loss and take profit levels
        """
        if atr is None:
            # Use fixed pips
            pips_value = entry_price * (self.config.STOP_LOSS_PIPS / 10000)
        else:
            pips_value = atr
        
        if signal_type == 'BUY':
            stop_loss = entry_price - pips_value
            take_profit = entry_price + (pips_value * self.config.TAKE_PROFIT_RATIO)
        else:  # SELL
            stop_loss = entry_price + pips_value
            take_profit = entry_price - (pips_value * self.config.TAKE_PROFIT_RATIO)
        
        return {
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'risk': pips_value,
            'reward': pips_value * self.config.TAKE_PROFIT_RATIO
        }
    
    def add_position(self, position):
        """Add new position
        
        Args:
            position (dict): Position details
        """
        self.positions.append(position)
        logger.info(f"Position added: {position['instrument']} {position['type']}")
    
    def close_position(self, instrument):
        """Close position for instrument
        
        Args:
            instrument (str): Currency pair
            
        Returns:
            dict: Closed position
        """
        self.positions = [p for p in self.positions if p['instrument'] != instrument]
        logger.info(f"Position closed: {instrument}")
    
    def get_account_metrics(self):
        """Get account metrics
        
        Returns:
            dict: Account statistics
        """
        if not self.positions:
            return {
                'balance': self.account_balance,
                'equity': self.account_balance,
                'open_positions': 0,
                'margin_used': 0,
                'margin_available': self.account_balance
            }
        
        total_margin = sum(p.get('margin', 0) for p in self.positions)
        
        return {
            'balance': self.account_balance,
            'equity': self.account_balance,
            'open_positions': len(self.positions),
            'margin_used': total_margin,
            'margin_available': self.account_balance - total_margin
        }
