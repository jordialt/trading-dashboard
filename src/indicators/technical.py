"""
Technical Indicators Module
Calculates trend, volatility, and pattern indicators
"""
import pandas as pd
import numpy as np


def calculate_sma(df: pd.DataFrame, column: str = 'close', periods: list = [20, 50, 200]) -> pd.DataFrame:
    """
    Calculate Simple Moving Averages.
    
    Args:
        df: DataFrame with price data
        column: Column to calculate SMA on
        periods: List of periods for SMA
    
    Returns:
        DataFrame with SMA columns added
    """
    result = df.copy()
    for period in periods:
        result[f'sma_{period}'] = result[column].rolling(window=period).mean()
    return result


def calculate_ema(df: pd.DataFrame, column: str = 'close', periods: list = [12, 26]) -> pd.DataFrame:
    """
    Calculate Exponential Moving Averages.
    
    Args:
        df: DataFrame with price data
        column: Column to calculate EMA on
        periods: List of periods for EMA
    
    Returns:
        DataFrame with EMA columns added
    """
    result = df.copy()
    for period in periods:
        result[f'ema_{period}'] = result[column].ewm(span=period, adjust=False).mean()
    return result


def calculate_rsi(df: pd.DataFrame, column: str = 'close', period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI).
    
    Args:
        df: DataFrame with price data
        column: Column to calculate RSI on
        period: RSI period (default 14)
    
    Returns:
        Series with RSI values (0-100)
    """
    if df.empty or column not in df.columns:
        return pd.Series()
    
    delta = df[column].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def calculate_macd(df: pd.DataFrame, column: str = 'close', 
                   fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """
    Calculate MACD (Moving Average Convergence Divergence).
    
    Args:
        df: DataFrame with price data
        column: Column to calculate MACD on
        fast: Fast EMA period
        slow: Slow EMA period
        signal: Signal line period
    
    Returns:
        DataFrame with MACD, signal, and histogram
    """
    result = pd.DataFrame(index=df.index)
    
    ema_fast = df[column].ewm(span=fast, adjust=False).mean()
    ema_slow = df[column].ewm(span=slow, adjust=False).mean()
    
    result['macd'] = ema_fast - ema_slow
    result['macd_signal'] = result['macd'].ewm(span=signal, adjust=False).mean()
    result['macd_histogram'] = result['macd'] - result['macd_signal']
    
    return result


def calculate_bollinger_bands(df: pd.DataFrame, column: str = 'close', 
                               period: int = 20, std_dev: float = 2.0) -> pd.DataFrame:
    """
    Calculate Bollinger Bands.
    
    Args:
        df: DataFrame with price data
        column: Column to calculate bands on
        period: Moving average period
        std_dev: Standard deviation multiplier
    
    Returns:
        DataFrame with upper, middle, lower bands and bandwidth
    """
    result = pd.DataFrame(index=df.index)
    
    result['bb_middle'] = df[column].rolling(window=period).mean()
    rolling_std = df[column].rolling(window=period).std()
    
    result['bb_upper'] = result['bb_middle'] + (rolling_std * std_dev)
    result['bb_lower'] = result['bb_middle'] - (rolling_std * std_dev)
    result['bb_bandwidth'] = (result['bb_upper'] - result['bb_lower']) / result['bb_middle'] * 100
    
    return result


def calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """
    Calculate Average True Range (ATR) - volatility indicator.
    
    Args:
        df: DataFrame with OHLC data
        period: ATR period
    
    Returns:
        Series with ATR values
    """
    if df.empty:
        return pd.Series()
    
    high = df['high']
    low = df['low']
    close = df['close']
    
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = true_range.rolling(window=period).mean()
    
    return atr


def calculate_volatility_percentage(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Calculate rolling volatility as percentage.
    
    Args:
        df: DataFrame with price data
        period: Rolling period
    
    Returns:
        Series with volatility percentage
    """
    if df.empty or 'close' not in df.columns:
        return pd.Series()
    
    returns = df['close'].pct_change()
    volatility = returns.rolling(window=period).std() * np.sqrt(252) * 100
    
    return volatility


def detect_support_resistance(df: pd.DataFrame, window: int = 20, threshold: float = 0.02) -> dict:
    """
    Detect support and resistance levels.
    
    Args:
        df: DataFrame with price data
        window: Lookback window
        threshold: Price threshold for level detection
    
    Returns:
        Dictionary with support and resistance levels
    """
    if df.empty or 'close' not in df.columns:
        return {'support': [], 'resistance': []}
    
    prices = df['close'].values
    levels = {'support': [], 'resistance': []}
    
    # Find local minima (support) and maxima (resistance)
    for i in range(window, len(prices) - window):
        # Check for local minimum (support)
        if prices[i] == min(prices[i-window:i+window+1]):
            levels['support'].append(prices[i])
        # Check for local maximum (resistance)
        if prices[i] == max(prices[i-window:i+window+1]):
            levels['resistance'].append(prices[i])
    
    # Cluster nearby levels
    def cluster_levels(levels_list, threshold):
        if not levels_list:
            return []
        sorted_levels = sorted(levels_list)
        clustered = [sorted_levels[0]]
        for level in sorted_levels[1:]:
            if (level - clustered[-1]) / clustered[-1] > threshold:
                clustered.append(level)
        return clustered
    
    levels['support'] = cluster_levels(levels['support'], threshold)[-3:]  # Top 3
    levels['resistance'] = cluster_levels(levels['resistance'], threshold)[-3:]
    
    return levels


def get_trend_signal(df: pd.DataFrame) -> dict:
    """
    Analyze trend based on multiple indicators.
    
    Args:
        df: DataFrame with price data
    
    Returns:
        Dictionary with trend analysis
    """
    if df.empty or len(df) < 50:
        return {'signal': 'neutral', 'strength': 0, 'details': []}
    
    details = []
    score = 0
    
    # SMA crossover
    df = calculate_sma(df, periods=[20, 50])
    if df['sma_20'].iloc[-1] > df['sma_50'].iloc[-1]:
        score += 1
        details.append("SMA 20 above SMA 50 (Bullish)")
    else:
        score -= 1
        details.append("SMA 20 below SMA 50 (Bearish)")
    
    # Price vs SMA
    if df['close'].iloc[-1] > df['sma_20'].iloc[-1]:
        score += 1
        details.append("Price above SMA 20")
    else:
        score -= 1
        details.append("Price below SMA 20")
    
    # RSI
    rsi = calculate_rsi(df)
    if not rsi.empty:
        current_rsi = rsi.iloc[-1]
        if current_rsi > 70:
            details.append(f"RSI overbought ({current_rsi:.1f})")
        elif current_rsi < 30:
            details.append(f"RSI oversold ({current_rsi:.1f})")
        elif current_rsi > 50:
            score += 0.5
            details.append(f"RSI bullish ({current_rsi:.1f})")
        else:
            score -= 0.5
            details.append(f"RSI bearish ({current_rsi:.1f})")
    
    # Determine signal
    if score >= 2:
        signal = 'bullish'
    elif score <= -2:
        signal = 'bearish'
    else:
        signal = 'neutral'
    
    return {
        'signal': signal,
        'strength': abs(score),
        'details': details
    }
