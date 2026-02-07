"""
Charts Component
Creates interactive Plotly charts for the dashboard
"""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def create_candlestick_chart(df: pd.DataFrame, ticker: str = '', 
                              show_volume: bool = True,
                              indicators: dict = None) -> go.Figure:
    """
    Create an interactive candlestick chart with optional volume and indicators.
    
    Args:
        df: DataFrame with OHLCV data
        ticker: Ticker symbol for title
        show_volume: Whether to show volume subplot
        indicators: Dictionary of indicator DataFrames to overlay
    
    Returns:
        Plotly Figure
    """
    rows = 2 if show_volume else 1
    row_heights = [0.7, 0.3] if show_volume else [1]
    
    fig = make_subplots(
        rows=rows, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=row_heights
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='Price',
            increasing_line_color='#00C853',
            decreasing_line_color='#FF1744'
        ),
        row=1, col=1
    )
    
    # Add indicators if provided
    if indicators:
        colors = ['#2196F3', '#FF9800', '#9C27B0', '#00BCD4']
        for i, (name, data) in enumerate(indicators.items()):
            if isinstance(data, pd.Series):
                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=data.values,
                        name=name,
                        line=dict(color=colors[i % len(colors)], width=1.5)
                    ),
                    row=1, col=1
                )
    
    # Volume bars
    if show_volume and 'volume' in df.columns:
        colors = ['#00C853' if close >= open_ else '#FF1744' 
                  for close, open_ in zip(df['close'], df['open'])]
        
        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df['volume'],
                name='Volume',
                marker_color=colors,
                opacity=0.7
            ),
            row=2, col=1
        )
    
    # Layout
    fig.update_layout(
        title=f'{ticker} Price Chart' if ticker else 'Price Chart',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(20,20,30,0.8)',
        font=dict(color='#E0E0E0'),
        xaxis_rangeslider_visible=False,
        height=500,
        margin=dict(l=50, r=50, t=50, b=30),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        hovermode='x unified'
    )
    
    fig.update_xaxes(
        gridcolor='rgba(128,128,128,0.2)',
        showgrid=True
    )
    fig.update_yaxes(
        gridcolor='rgba(128,128,128,0.2)',
        showgrid=True
    )
    
    return fig


def create_indicator_chart(df: pd.DataFrame, indicator_data: pd.DataFrame,
                           indicator_name: str = 'Indicator') -> go.Figure:
    """
    Create a chart for technical indicators (RSI, MACD, etc.).
    
    Args:
        df: Original DataFrame with price data
        indicator_data: DataFrame or Series with indicator values
        indicator_name: Name of the indicator
    
    Returns:
        Plotly Figure
    """
    fig = go.Figure()
    
    if isinstance(indicator_data, pd.Series):
        fig.add_trace(
            go.Scatter(
                x=indicator_data.index,
                y=indicator_data.values,
                name=indicator_name,
                line=dict(color='#2196F3', width=2),
                fill='tozeroy',
                fillcolor='rgba(33,150,243,0.1)'
            )
        )
        
        # Add reference lines for RSI
        if indicator_name == 'RSI':
            fig.add_hline(y=70, line_dash='dash', line_color='#FF5252', 
                         annotation_text='Overbought')
            fig.add_hline(y=30, line_dash='dash', line_color='#69F0AE',
                         annotation_text='Oversold')
            fig.add_hline(y=50, line_dash='dot', line_color='#757575')
    
    elif isinstance(indicator_data, pd.DataFrame):
        colors = ['#2196F3', '#FF9800', '#4CAF50']
        for i, col in enumerate(indicator_data.columns):
            fig.add_trace(
                go.Scatter(
                    x=indicator_data.index,
                    y=indicator_data[col],
                    name=col,
                    line=dict(color=colors[i % len(colors)], width=1.5)
                )
            )
    
    fig.update_layout(
        title=indicator_name,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(20,20,30,0.8)',
        font=dict(color='#E0E0E0'),
        height=200,
        margin=dict(l=50, r=50, t=40, b=30),
        showlegend=True,
        legend=dict(orientation='h', yanchor='bottom', y=1.02)
    )
    
    return fig


def create_prediction_chart(df: pd.DataFrame, forecast: pd.DataFrame,
                            ticker: str = '') -> go.Figure:
    """
    Create a chart showing historical prices and ML predictions.
    
    Args:
        df: Historical price DataFrame
        forecast: Forecast DataFrame with predicted, lower_bound, upper_bound
        ticker: Ticker symbol
    
    Returns:
        Plotly Figure
    """
    fig = go.Figure()
    
    # Historical prices
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df['close'],
            name='Historical',
            line=dict(color='#2196F3', width=2)
        )
    )
    
    if not forecast.empty:
        # Prediction
        fig.add_trace(
            go.Scatter(
                x=forecast.index,
                y=forecast['predicted'],
                name='Prediction',
                line=dict(color='#FF9800', width=2, dash='dash')
            )
        )
        
        # Confidence interval
        fig.add_trace(
            go.Scatter(
                x=list(forecast.index) + list(forecast.index[::-1]),
                y=list(forecast['upper_bound']) + list(forecast['lower_bound'][::-1]),
                fill='toself',
                fillcolor='rgba(255,152,0,0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                name='Confidence Interval'
            )
        )
    
    fig.update_layout(
        title=f'{ticker} Price Prediction' if ticker else 'Price Prediction',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(20,20,30,0.8)',
        font=dict(color='#E0E0E0'),
        height=300,
        margin=dict(l=50, r=50, t=50, b=30),
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
        hovermode='x unified'
    )
    
    return fig
