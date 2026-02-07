"""
Gauges Component
Creates Fear & Greed gauge visualization
"""
import plotly.graph_objects as go


def create_fear_greed_gauge(value: int, classification: str = '') -> go.Figure:
    """
    Create a semicircular gauge for Fear & Greed Index.
    
    Args:
        value: Fear/Greed value (0-100)
        classification: Text classification (e.g., 'Extreme Fear', 'Greed')
    
    Returns:
        Plotly Figure
    """
    # Color ranges
    colors = [
        '#FF1744',  # Extreme Fear (0-25)
        '#FF9100',  # Fear (25-45)
        '#FFEA00',  # Neutral (45-55)
        '#76FF03',  # Greed (55-75)
        '#00E676'   # Extreme Greed (75-100)
    ]
    
    # Get color for current value
    value_color = _get_value_color(value)
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        domain={'x': [0.1, 0.9], 'y': [0.15, 0.85]},
        number={
            'font': {'size': 56, 'color': value_color, 'family': 'Arial Black'},
            'suffix': '',
        },
        gauge={
            'axis': {
                'range': [0, 100],
                'tickwidth': 0,
                'tickcolor': 'rgba(0,0,0,0)',
                'tickvals': [],  # Hide tick labels
                'showticklabels': False
            },
            'bar': {'color': value_color, 'thickness': 0.3},
            'bgcolor': 'rgba(40,40,50,0.5)',
            'borderwidth': 0,
            'steps': [
                {'range': [0, 25], 'color': 'rgba(255,23,68,0.3)'},
                {'range': [25, 45], 'color': 'rgba(255,145,0,0.3)'},
                {'range': [45, 55], 'color': 'rgba(255,234,0,0.3)'},
                {'range': [55, 75], 'color': 'rgba(118,255,3,0.3)'},
                {'range': [75, 100], 'color': 'rgba(0,230,118,0.3)'}
            ],
            'threshold': {
                'line': {'color': '#FFFFFF', 'width': 3},
                'thickness': 0.8,
                'value': value
            }
        }
    ))
    
    # Title at top
    fig.add_annotation(
        x=0.5,
        y=0.95,
        text="<b>Fear & Greed Index</b>",
        showarrow=False,
        font=dict(size=14, color='#B0B0B0'),
        xanchor='center'
    )
    
    # Classification text below the number
    fig.add_annotation(
        x=0.5,
        y=0.08,
        text=f"<b>{classification}</b>",
        showarrow=False,
        font=dict(size=18, color=value_color, family='Arial'),
        xanchor='center'
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#E0E0E0'),
        height=220,
        margin=dict(l=20, r=20, t=10, b=10)
    )
    
    return fig


def _get_value_color(value: int) -> str:
    """Get color based on Fear/Greed value."""
    if value <= 25:
        return '#FF1744'
    elif value <= 45:
        return '#FF9100'
    elif value <= 55:
        return '#FFEA00'
    elif value <= 75:
        return '#76FF03'
    else:
        return '#00E676'


def create_trend_indicator(trend: str, strength: float = 0) -> go.Figure:
    """
    Create a simple trend indicator display.
    
    Args:
        trend: 'bullish', 'bearish', or 'neutral'
        strength: Trend strength (0-5)
    
    Returns:
        Plotly Figure
    """
    colors = {
        'bullish': '#00E676',
        'bearish': '#FF1744',
        'neutral': '#FFC107'
    }
    
    symbols = {
        'bullish': '↑',
        'bearish': '↓',
        'neutral': '→'
    }
    
    color = colors.get(trend, colors['neutral'])
    symbol = symbols.get(trend, symbols['neutral'])
    
    fig = go.Figure()
    
    # Symbol/Arrow
    fig.add_annotation(
        x=0.5,
        y=0.75,
        text=symbol,
        showarrow=False,
        font=dict(size=60, color=color, family='Arial')
    )
    
    # Trend text
    fig.add_annotation(
        x=0.5,
        y=0.38,
        text=f"<b>{trend.upper()}</b>",
        showarrow=False,
        font=dict(size=22, color=color, family='Arial Black')
    )
    
    # Strength bar background
    bar_width = 0.6
    bar_x_start = 0.5 - bar_width / 2
    
    # Strength text
    fig.add_annotation(
        x=0.5,
        y=0.12,
        text=f"Strength: {strength:.1f} / 5.0",
        showarrow=False,
        font=dict(size=13, color='#9E9E9E')
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=200,
        margin=dict(l=10, r=10, t=15, b=10),
        xaxis=dict(visible=False, range=[0, 1]),
        yaxis=dict(visible=False, range=[0, 1])
    )
    
    return fig
