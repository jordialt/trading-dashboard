"""
Data Processor Module
Handles data cleaning and transformation
"""
import pandas as pd
import numpy as np


def clean_ohlcv_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean OHLCV data by handling missing values and outliers.
    
    Args:
        df: DataFrame with OHLCV data
    
    Returns:
        Cleaned DataFrame
    """
    if df.empty:
        return df
    
    df = df.copy()
    
    # Forward fill missing values
    df = df.ffill()
    
    # Backward fill any remaining NaN at the start
    df = df.bfill()
    
    # Remove any remaining rows with NaN
    df = df.dropna()
    
    return df


def normalize_data(df: pd.DataFrame, column: str = 'close') -> pd.Series:
    """
    Normalize data to 0-100 scale.
    
    Args:
        df: DataFrame with data
        column: Column to normalize
    
    Returns:
        Normalized Series
    """
    if df.empty or column not in df.columns:
        return pd.Series()
    
    values = df[column]
    min_val = values.min()
    max_val = values.max()
    
    if max_val == min_val:
        return pd.Series([50] * len(values), index=values.index)
    
    return ((values - min_val) / (max_val - min_val)) * 100


def calculate_returns(df: pd.DataFrame, column: str = 'close') -> pd.Series:
    """
    Calculate percentage returns.
    
    Args:
        df: DataFrame with price data
        column: Column to calculate returns for
    
    Returns:
        Series of percentage returns
    """
    if df.empty or column not in df.columns:
        return pd.Series()
    
    return df[column].pct_change() * 100


def resample_data(df: pd.DataFrame, freq: str = 'W') -> pd.DataFrame:
    """
    Resample OHLCV data to a different frequency.
    
    Args:
        df: DataFrame with OHLCV data
        freq: Target frequency (D=daily, W=weekly, M=monthly)
    
    Returns:
        Resampled DataFrame
    """
    if df.empty:
        return df
    
    resampled = pd.DataFrame()
    
    if 'open' in df.columns:
        resampled['open'] = df['open'].resample(freq).first()
    if 'high' in df.columns:
        resampled['high'] = df['high'].resample(freq).max()
    if 'low' in df.columns:
        resampled['low'] = df['low'].resample(freq).min()
    if 'close' in df.columns:
        resampled['close'] = df['close'].resample(freq).last()
    if 'volume' in df.columns:
        resampled['volume'] = df['volume'].resample(freq).sum()
    
    return resampled.dropna()


def align_dataframes(dfs: list, method: str = 'inner') -> list:
    """
    Align multiple DataFrames to have the same index.
    
    Args:
        dfs: List of DataFrames
        method: Join method ('inner' or 'outer')
    
    Returns:
        List of aligned DataFrames
    """
    if not dfs:
        return []
    
    # Get common index
    if method == 'inner':
        common_index = dfs[0].index
        for df in dfs[1:]:
            common_index = common_index.intersection(df.index)
    else:
        common_index = dfs[0].index
        for df in dfs[1:]:
            common_index = common_index.union(df.index)
    
    return [df.reindex(common_index) for df in dfs]
