"""
Alerts Module
Generates trading alerts based on technical indicators and price movements
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict
from .technical import calculate_rsi, calculate_bollinger_bands, calculate_atr


class Alert:
    """Represents a trading alert."""
    
    def __init__(self, alert_type: str, ticker: str, message: str, 
                 severity: str = 'info', value: float = None):
        self.type = alert_type
        self.ticker = ticker
        self.message = message
        self.severity = severity  # 'info', 'warning', 'critical'
        self.value = value
        self.timestamp = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            'type': self.type,
            'ticker': self.ticker,
            'message': self.message,
            'severity': self.severity,
            'value': self.value,
            'timestamp': self.timestamp.isoformat(),
            'time_ago': self._time_ago()
        }
    
    def _time_ago(self) -> str:
        delta = datetime.now() - self.timestamp
        if delta.seconds < 60:
            return "Just now"
        elif delta.seconds < 3600:
            return f"{delta.seconds // 60} min ago"
        elif delta.seconds < 86400:
            return f"{delta.seconds // 3600} hr ago"
        else:
            return f"{delta.days} day(s) ago"


class AlertManager:
    """Manages and generates trading alerts."""
    
    def __init__(self):
        self.alerts: List[Alert] = []
        self.max_alerts = 50
    
    def add_alert(self, alert: Alert):
        """Add a new alert."""
        self.alerts.insert(0, alert)
        if len(self.alerts) > self.max_alerts:
            self.alerts = self.alerts[:self.max_alerts]
    
    def get_alerts(self, limit: int = 10) -> List[dict]:
        """Get recent alerts as dictionaries."""
        return [alert.to_dict() for alert in self.alerts[:limit]]
    
    def clear_alerts(self):
        """Clear all alerts."""
        self.alerts = []
    
    def check_rsi_alerts(self, df: pd.DataFrame, ticker: str, 
                         overbought: float = 70, oversold: float = 30):
        """Check for RSI overbought/oversold conditions."""
        rsi = calculate_rsi(df)
        if rsi.empty:
            return
        
        current_rsi = rsi.iloc[-1]
        
        if current_rsi >= overbought:
            self.add_alert(Alert(
                alert_type='RSI Overbought',
                ticker=ticker,
                message=f'RSI at {current_rsi:.1f} - Consider taking profits',
                severity='warning',
                value=current_rsi
            ))
        elif current_rsi <= oversold:
            self.add_alert(Alert(
                alert_type='RSI Oversold',
                ticker=ticker,
                message=f'RSI at {current_rsi:.1f} - Potential buying opportunity',
                severity='info',
                value=current_rsi
            ))
    
    def check_volatility_alerts(self, df: pd.DataFrame, ticker: str, 
                                 threshold: float = 3.0):
        """Check for high volatility conditions."""
        atr = calculate_atr(df)
        if atr.empty:
            return
        
        current_atr = atr.iloc[-1]
        avg_atr = atr.mean()
        
        if current_atr > avg_atr * threshold:
            self.add_alert(Alert(
                alert_type='High Volatility',
                ticker=ticker,
                message=f'Volatility is {(current_atr/avg_atr):.1f}x above average',
                severity='warning',
                value=current_atr
            ))
    
    def check_bollinger_alerts(self, df: pd.DataFrame, ticker: str):
        """Check for Bollinger Band breakouts."""
        bb = calculate_bollinger_bands(df)
        if bb.empty:
            return
        
        current_price = df['close'].iloc[-1]
        upper = bb['bb_upper'].iloc[-1]
        lower = bb['bb_lower'].iloc[-1]
        
        if current_price > upper:
            self.add_alert(Alert(
                alert_type='BB Upper Breakout',
                ticker=ticker,
                message=f'Price broke above upper Bollinger Band',
                severity='warning',
                value=current_price
            ))
        elif current_price < lower:
            self.add_alert(Alert(
                alert_type='BB Lower Breakout',
                ticker=ticker,
                message=f'Price broke below lower Bollinger Band',
                severity='warning',
                value=current_price
            ))
    
    def check_price_change_alerts(self, df: pd.DataFrame, ticker: str, 
                                   threshold: float = 5.0):
        """Check for significant price changes."""
        if len(df) < 2:
            return
        
        current_price = df['close'].iloc[-1]
        previous_price = df['close'].iloc[-2]
        change_pct = ((current_price - previous_price) / previous_price) * 100
        
        if abs(change_pct) >= threshold:
            direction = "up" if change_pct > 0 else "down"
            severity = 'critical' if abs(change_pct) >= threshold * 2 else 'warning'
            
            self.add_alert(Alert(
                alert_type='Price Movement',
                ticker=ticker,
                message=f'Price moved {direction} {abs(change_pct):.1f}%',
                severity=severity,
                value=change_pct
            ))
    
    def check_fear_greed_alerts(self, fear_greed_data: dict):
        """Check for extreme Fear & Greed conditions."""
        value = fear_greed_data.get('value', 50)
        classification = fear_greed_data.get('classification', 'Neutral')
        
        if value <= 25:
            self.add_alert(Alert(
                alert_type='Extreme Fear',
                ticker='MARKET',
                message=f'Fear & Greed Index at {value} ({classification})',
                severity='critical',
                value=value
            ))
        elif value >= 75:
            self.add_alert(Alert(
                alert_type='Extreme Greed',
                ticker='MARKET',
                message=f'Fear & Greed Index at {value} ({classification})',
                severity='warning',
                value=value
            ))
    
    def run_all_checks(self, df: pd.DataFrame, ticker: str, fear_greed_data: dict = None):
        """Run all alert checks for a ticker."""
        self.check_rsi_alerts(df, ticker)
        self.check_volatility_alerts(df, ticker)
        self.check_bollinger_alerts(df, ticker)
        self.check_price_change_alerts(df, ticker)
        
        if fear_greed_data:
            self.check_fear_greed_alerts(fear_greed_data)


# Global alert manager instance
alert_manager = AlertManager()
