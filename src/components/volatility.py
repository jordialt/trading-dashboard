"""
Volatility Component
Creates volatility visualization bars
"""
import plotly.graph_objects as go
import pandas as pd


def create_volatility_bars(volatility_data: dict) -> go.Figure:
    """
    Create horizontal volatility bars for different metrics.
    
    Args:
        volatility_data: Dictionary with volatility metrics
            e.g., {'current': 25, 'avg': 20, 'max': 50}
    
    Returns:
        Plotly Figure
    """
    current = volatility_data.get('current', 0)
    avg = volatility_data.get('avg', 0)
    max_vol = volatility_data.get('max', 100)
    
    # Normalize to percentage of max
    if max_vol > 0:
        current_pct = min(100, (current / max_vol) * 100)
        avg_pct = min(100, (avg / max_vol) * 100)
    else:
        current_pct = 0
        avg_pct = 0
    
    # Determine color based on volatility level
    if current_pct > 70:
        color = '#FF1744'
        status = 'HIGH'
    elif current_pct > 40:
        color = '#FF9100'
        status = 'MODERATE'
    else:
        color = '#00E676'
        status = 'LOW'
    
    fig = go.Figure()
    
    # Background bar (max range)
    fig.add_trace(go.Bar(
        y=['Volatility'],
        x=[100],
        orientation='h',
        marker=dict(color='rgba(128,128,128,0.2)'),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # Current volatility bar
    fig.add_trace(go.Bar(
        y=['Volatility'],
        x=[current_pct],
        orientation='h',
        marker=dict(
            color=color,
            line=dict(color=color, width=1)
        ),
        name=f'Current: {current:.1f}%',
        text=f'{current_pct:.0f}%',
        textposition='inside',
        textfont=dict(color='white', size=14)
    ))
    
    # Average line marker
    fig.add_vline(
        x=avg_pct,
        line=dict(color='#FFFFFF', width=2, dash='dash'),
        annotation_text=f'Avg: {avg:.1f}%',
        annotation_position='top'
    )
    
    fig.update_layout(
        title=dict(
            text=f'Volatility: <b style="color:{color}">{status}</b>',
            font=dict(size=14, color='#E0E0E0')
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=120,
        margin=dict(l=10, r=10, t=50, b=20),
        xaxis=dict(
            range=[0, 100],
            showgrid=False,
            showticklabels=False
        ),
        yaxis=dict(
            showgrid=False,
            showticklabels=False
        ),
        barmode='overlay',
        showlegend=False
    )
    
    return fig


def create_volatility_history(df: pd.DataFrame, volatility_series: pd.Series) -> go.Figure:
    """
    Create a volatility history chart.
    
    Args:
        df: Price DataFrame
        volatility_series: Series with volatility values over time
    
    Returns:
        Plotly Figure
    """
    fig = go.Figure()
    
    # Volatility line
    fig.add_trace(go.Scatter(
        x=volatility_series.index,
        y=volatility_series.values,
        name='Volatility',
        line=dict(color='#FF9100', width=2),
        fill='tozeroy',
        fillcolor='rgba(255,145,0,0.2)'
    ))
    
    # Average line
    avg_vol = volatility_series.mean()
    fig.add_hline(
        y=avg_vol,
        line=dict(color='#FFFFFF', width=1, dash='dash'),
        annotation_text=f'Avg: {avg_vol:.1f}%'
    )
    
    # High volatility threshold
    high_threshold = volatility_series.quantile(0.9)
    fig.add_hline(
        y=high_threshold,
        line=dict(color='#FF1744', width=1, dash='dot'),
        annotation_text='High'
    )
    
    fig.update_layout(
        title='Volatility History',
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(20,20,30,0.8)',
        font=dict(color='#E0E0E0'),
        height=200,
        margin=dict(l=50, r=50, t=40, b=30),
        showlegend=False,
        hovermode='x unified'
    )
    
    fig.update_xaxes(gridcolor='rgba(128,128,128,0.2)')
    fig.update_yaxes(gridcolor='rgba(128,128,128,0.2)', title='Volatility %')
    
    return fig


def calculate_volatility_metrics(df: pd.DataFrame) -> dict:
    """
    Calculate volatility metrics from price data.
    
    Args:
        df: DataFrame with price data
    
    Returns:
        Dictionary with volatility metrics
    """
    if df.empty or 'close' not in df.columns:
        return {'current': 0, 'avg': 0, 'max': 100}
    
    # Calculate daily returns volatility (annualized)
    returns = df['close'].pct_change().dropna()
    
    if len(returns) < 5:
        return {'current': 0, 'avg': 0, 'max': 100}
    
    # Rolling volatility (20-day window)
    rolling_vol = returns.rolling(window=20).std() * (252 ** 0.5) * 100
    
    current = rolling_vol.iloc[-1] if not pd.isna(rolling_vol.iloc[-1]) else 0
    avg = rolling_vol.mean() if not rolling_vol.empty else 0
    max_vol = rolling_vol.max() if not rolling_vol.empty else 100
    
    return {
        'current': round(current, 2),
        'avg': round(avg, 2),
        'max': round(max_vol, 2),
        'history': rolling_vol
    }
