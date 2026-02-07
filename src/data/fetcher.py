"""
Data Fetcher Module
Handles fetching stock/crypto data and Fear & Greed Index
"""
import yfinance as yf
import requests
import pandas as pd
from datetime import datetime, timedelta
from functools import lru_cache

# Default tickers
DEFAULT_TICKERS = [
    'AAPL', 'GOOGL', 'NVDA', 'MSFT', 'X', 'NKE', 'ADDYY',
    'BTC-USD', 'ETH-USD'
]

# Cache timeout (5 minutes)
CACHE_TIMEOUT = 300


@lru_cache(maxsize=32)
def fetch_stock_data(ticker: str, period: str = '3mo', interval: str = '1d') -> pd.DataFrame:
    """
    Fetch OHLCV data for a given ticker using yfinance.
    
    Args:
        ticker: Stock/crypto symbol (e.g., 'AAPL', 'BTC-USD')
        period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
    
    Returns:
        DataFrame with OHLCV data
    """
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval=interval)
        
        if df.empty:
            return pd.DataFrame()
        
        # Clean column names
        df.columns = [col.lower().replace(' ', '_') for col in df.columns]
        df.index.name = 'date'
        
        return df
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return pd.DataFrame()


def fetch_multiple_stocks(tickers: list = None, period: str = '3mo') -> dict:
    """
    Fetch data for multiple tickers.
    
    Args:
        tickers: List of ticker symbols
        period: Data period
    
    Returns:
        Dictionary mapping ticker to DataFrame
    """
    if tickers is None:
        tickers = DEFAULT_TICKERS
    
    result = {}
    for ticker in tickers:
        result[ticker] = fetch_stock_data(ticker, period)
    
    return result


def fetch_fear_greed_index() -> dict:
    """
    Fetch Fear & Greed Index from Alternative.me API (Crypto).
    
    Returns:
        Dictionary with current fear/greed value and classification
    """
    try:
        url = "https://api.alternative.me/fng/?limit=30"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if 'data' in data and len(data['data']) > 0:
            current = data['data'][0]
            history = data['data']
            
            return {
                'value': int(current['value']),
                'classification': current['value_classification'],
                'timestamp': datetime.fromtimestamp(int(current['timestamp'])),
                'history': [
                    {
                        'value': int(item['value']),
                        'classification': item['value_classification'],
                        'date': datetime.fromtimestamp(int(item['timestamp']))
                    }
                    for item in history
                ]
            }
    except Exception as e:
        print(f"Error fetching Fear & Greed Index: {e}")
    
    # Return default values on error
    return {
        'value': 50,
        'classification': 'Neutral',
        'timestamp': datetime.now(),
        'history': []
    }


def get_ticker_info(ticker: str) -> dict:
    """
    Get basic info for a ticker.
    
    Args:
        ticker: Stock/crypto symbol
    
    Returns:
        Dictionary with ticker info
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        return {
            'name': info.get('longName', info.get('shortName', ticker)),
            'symbol': ticker,
            'price': info.get('regularMarketPrice', info.get('currentPrice', 0)),
            'change': info.get('regularMarketChangePercent', 0),
            'market_cap': info.get('marketCap', 0),
            'volume': info.get('regularMarketVolume', 0)
        }
    except Exception as e:
        print(f"Error fetching info for {ticker}: {e}")
        return {
            'name': ticker,
            'symbol': ticker,
            'price': 0,
            'change': 0,
            'market_cap': 0,
            'volume': 0
        }


def clear_cache():
    """Clear the data cache."""
    fetch_stock_data.cache_clear()
