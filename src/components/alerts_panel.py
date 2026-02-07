"""
Alerts Panel Component
Displays trading alerts in the dashboard
"""
from dash import html, dcc
import dash_bootstrap_components as dbc


def create_alerts_panel(alerts: list) -> html.Div:
    """
    Create an alerts panel component.
    
    Args:
        alerts: List of alert dictionaries
    
    Returns:
        Dash HTML Div component
    """
    if not alerts:
        return html.Div(
            className='alerts-panel',
            children=[
                html.H4('🔔 Alerts', className='panel-title'),
                html.P('No active alerts', className='no-alerts')
            ]
        )
    
    alert_items = []
    for alert in alerts:
        severity_colors = {
            'critical': '#FF1744',
            'warning': '#FF9100',
            'info': '#2196F3'
        }
        
        severity_icons = {
            'critical': '🚨',
            'warning': '⚠️',
            'info': 'ℹ️'
        }
        
        color = severity_colors.get(alert.get('severity', 'info'), '#2196F3')
        icon = severity_icons.get(alert.get('severity', 'info'), 'ℹ️')
        
        alert_items.append(
            html.Div(
                className='alert-item',
                style={'borderLeft': f'4px solid {color}'},
                children=[
                    html.Div(
                        className='alert-header',
                        children=[
                            html.Span(f"{icon} {alert.get('type', 'Alert')}", 
                                     className='alert-type'),
                            html.Span(alert.get('ticker', ''), 
                                     className='alert-ticker'),
                            html.Span(alert.get('time_ago', ''), 
                                     className='alert-time')
                        ]
                    ),
                    html.P(alert.get('message', ''), className='alert-message')
                ]
            )
        )
    
    return html.Div(
        className='alerts-panel',
        children=[
            html.H4('🔔 Alerts', className='panel-title'),
            html.Div(className='alerts-list', children=alert_items)
        ]
    )


def create_trends_panel(trend_data: dict, prediction_summary: str = '') -> html.Div:
    """
    Create a trends and predictions panel.
    
    Args:
        trend_data: Dictionary with trend analysis data
        prediction_summary: ML prediction summary string
    
    Returns:
        Dash HTML Div component
    """
    signal = trend_data.get('signal', 'neutral')
    strength = trend_data.get('strength', 0)
    details = trend_data.get('details', [])
    
    signal_colors = {
        'bullish': '#00E676',
        'bearish': '#FF1744',
        'neutral': '#FFC107'
    }
    
    signal_icons = {
        'bullish': '📈',
        'bearish': '📉',
        'neutral': '➡️'
    }
    
    color = signal_colors.get(signal, '#FFC107')
    icon = signal_icons.get(signal, '➡️')
    
    detail_items = [html.Li(detail) for detail in details[:5]]  # Limit to 5
    
    return html.Div(
        className='trends-panel',
        children=[
            html.H4('📊 Trends & Predictions', className='panel-title'),
            html.Div(
                className='trend-summary',
                children=[
                    html.Span(
                        f"{icon} {signal.upper()}",
                        style={'color': color, 'fontWeight': 'bold', 'fontSize': '1.2em'}
                    ),
                    html.Span(
                        f" (Strength: {strength:.1f})",
                        style={'color': '#9E9E9E', 'marginLeft': '10px'}
                    )
                ]
            ),
            html.Div(
                className='prediction-summary',
                style={'marginTop': '10px', 'padding': '10px', 
                       'backgroundColor': 'rgba(33,150,243,0.1)', 
                       'borderRadius': '8px'},
                children=[
                    html.Strong('ML Prediction: '),
                    html.Span(prediction_summary if prediction_summary else 'Loading...')
                ]
            ) if prediction_summary else None,
            html.Ul(className='trend-details', children=detail_items)
        ]
    )


def get_alert_styles() -> str:
    """
    Return CSS styles for the alerts panel.
    
    Returns:
        CSS string
    """
    return """
    .alerts-panel {
        background: linear-gradient(135deg, rgba(30,30,40,0.9) 0%, rgba(20,20,30,0.95) 100%);
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
    }
    
    .panel-title {
        color: #E0E0E0;
        margin-bottom: 15px;
        font-size: 1.1em;
    }
    
    .no-alerts {
        color: #757575;
        font-style: italic;
    }
    
    .alerts-list {
        max-height: 300px;
        overflow-y: auto;
    }
    
    .alert-item {
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
    }
    
    .alert-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 5px;
    }
    
    .alert-type {
        font-weight: bold;
        color: #E0E0E0;
    }
    
    .alert-ticker {
        background: rgba(33,150,243,0.3);
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.85em;
        color: #2196F3;
    }
    
    .alert-time {
        color: #757575;
        font-size: 0.8em;
    }
    
    .alert-message {
        color: #BDBDBD;
        margin: 0;
        font-size: 0.9em;
    }
    
    .trends-panel {
        background: linear-gradient(135deg, rgba(30,30,40,0.9) 0%, rgba(20,20,30,0.95) 100%);
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
    }
    
    .trend-summary {
        margin-bottom: 10px;
    }
    
    .trend-details {
        color: #BDBDBD;
        font-size: 0.9em;
        padding-left: 20px;
    }
    
    .trend-details li {
        margin-bottom: 5px;
    }
    """
