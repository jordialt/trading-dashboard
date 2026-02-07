"""
ML Forecasting Module
Uses Prophet for time-series price predictions
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Prophet import with fallback
try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False
    print("Prophet not installed. ML forecasting will use fallback method.")


def prepare_data_for_prophet(df: pd.DataFrame, column: str = 'close') -> pd.DataFrame:
    """
    Prepare data in Prophet format (ds, y columns).
    
    Args:
        df: DataFrame with datetime index and price data
        column: Column to use for prediction
    
    Returns:
        DataFrame with 'ds' and 'y' columns
    """
    prophet_df = pd.DataFrame()
    prophet_df['ds'] = df.index.tz_localize(None) if df.index.tz else df.index
    prophet_df['y'] = df[column].values
    return prophet_df.dropna()


def forecast_with_prophet(df: pd.DataFrame, periods: int = 30, 
                          column: str = 'close') -> dict:
    """
    Generate price forecast using Prophet.
    
    Args:
        df: DataFrame with price data
        periods: Number of days to forecast
        column: Column to forecast
    
    Returns:
        Dictionary with forecast data and metrics
    """
    if not PROPHET_AVAILABLE:
        return forecast_fallback(df, periods, column)
    
    if df.empty or len(df) < 30:
        return {
            'forecast': pd.DataFrame(),
            'trend': 'neutral',
            'confidence': 0,
            'predicted_change': 0
        }
    
    try:
        # Prepare data
        prophet_df = prepare_data_for_prophet(df, column)
        
        # Initialize and fit model
        model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=True,
            changepoint_prior_scale=0.05
        )
        model.fit(prophet_df)
        
        # Create future dataframe
        future = model.make_future_dataframe(periods=periods)
        
        # Generate forecast
        forecast = model.predict(future)
        
        # Extract relevant columns
        result_df = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(periods)
        result_df.columns = ['date', 'predicted', 'lower_bound', 'upper_bound']
        result_df = result_df.set_index('date')
        
        # Calculate trend and confidence
        current_price = df[column].iloc[-1]
        predicted_price = result_df['predicted'].iloc[-1]
        predicted_change = ((predicted_price - current_price) / current_price) * 100
        
        # Determine trend
        if predicted_change > 5:
            trend = 'bullish'
        elif predicted_change < -5:
            trend = 'bearish'
        else:
            trend = 'neutral'
        
        # Calculate confidence based on prediction interval width
        interval_width = (result_df['upper_bound'] - result_df['lower_bound']).mean()
        confidence = max(0, min(100, 100 - (interval_width / current_price * 100)))
        
        return {
            'forecast': result_df,
            'trend': trend,
            'confidence': round(confidence, 1),
            'predicted_change': round(predicted_change, 2),
            'current_price': current_price,
            'predicted_price': round(predicted_price, 2)
        }
        
    except Exception as e:
        print(f"Prophet forecast error: {e}")
        return forecast_fallback(df, periods, column)


def forecast_fallback(df: pd.DataFrame, periods: int = 30, 
                      column: str = 'close') -> dict:
    """
    Fallback forecast using simple linear regression when Prophet is unavailable.
    
    Args:
        df: DataFrame with price data
        periods: Number of days to forecast
        column: Column to forecast
    
    Returns:
        Dictionary with forecast data
    """
    if df.empty or len(df) < 10:
        return {
            'forecast': pd.DataFrame(),
            'trend': 'neutral',
            'confidence': 0,
            'predicted_change': 0
        }
    
    # Simple linear regression
    prices = df[column].values
    x = np.arange(len(prices))
    
    # Calculate slope and intercept
    slope, intercept = np.polyfit(x, prices, 1)
    
    # Generate forecast
    future_x = np.arange(len(prices), len(prices) + periods)
    predicted = slope * future_x + intercept
    
    # Calculate volatility for bounds
    volatility = prices.std()
    
    # Create forecast dataframe
    last_date = df.index[-1]
    future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=periods)
    
    result_df = pd.DataFrame({
        'predicted': predicted,
        'lower_bound': predicted - 2 * volatility,
        'upper_bound': predicted + 2 * volatility
    }, index=future_dates)
    result_df.index.name = 'date'
    
    # Calculate metrics
    current_price = prices[-1]
    predicted_price = predicted[-1]
    predicted_change = ((predicted_price - current_price) / current_price) * 100
    
    if predicted_change > 2:
        trend = 'bullish'
    elif predicted_change < -2:
        trend = 'bearish'
    else:
        trend = 'neutral'
    
    return {
        'forecast': result_df,
        'trend': trend,
        'confidence': 50.0,  # Lower confidence for fallback
        'predicted_change': round(predicted_change, 2),
        'current_price': current_price,
        'predicted_price': round(predicted_price, 2)
    }


def get_prediction_summary(forecast_result: dict) -> str:
    """
    Generate a human-readable prediction summary.
    
    Args:
        forecast_result: Result from forecast functions
    
    Returns:
        String summary of the prediction
    """
    if not forecast_result or forecast_result.get('confidence', 0) == 0:
        return "Insufficient data for prediction"
    
    trend = forecast_result['trend']
    change = forecast_result['predicted_change']
    confidence = forecast_result['confidence']
    
    trend_emoji = {'bullish': '📈', 'bearish': '📉', 'neutral': '➡️'}
    
    return f"{trend_emoji.get(trend, '')} {trend.capitalize()} ({change:+.1f}%) - Confidence: {confidence:.0f}%"
