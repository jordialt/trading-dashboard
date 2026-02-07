"""
Trading/Investment Dashboard
Main Dash Application
"""
import dash
from dash import html, dcc, Input, Output, State, callback
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime

# Import custom modules
from src.data.fetcher import (
    fetch_stock_data, fetch_fear_greed_index, 
    DEFAULT_TICKERS, get_ticker_info, clear_cache
)
from src.data.processor import clean_ohlcv_data
from src.indicators.technical import (
    calculate_sma, calculate_rsi, calculate_bollinger_bands,
    calculate_volatility_percentage, get_trend_signal
)
from src.indicators.alerts import alert_manager
from src.indicators.ml_forecast import forecast_with_prophet, get_prediction_summary
from src.components.charts import (
    create_candlestick_chart, create_indicator_chart, create_prediction_chart
)
from src.components.gauges import create_fear_greed_gauge, create_trend_indicator
from src.components.volatility import (
    create_volatility_bars, create_volatility_history, calculate_volatility_metrics
)
from src.components.alerts_panel import (
    create_alerts_panel, create_trends_panel
)

# Initialize Dash app with dark theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.CYBORG],
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ]
)

app.title = "Trading Dashboard"

# Layout
app.layout = html.Div(
    className='dashboard-container',
    children=[
        
        # Header
        html.Div(
            className='header',
            children=[
                html.H1('📈 Trading Dashboard', className='header-title'),
                html.Div(
                    className='controls',
                    children=[
                        html.Span('Ticker:', className='control-label'),
                        dcc.Dropdown(
                            id='ticker-dropdown',
                            options=[{'label': t, 'value': t} for t in DEFAULT_TICKERS],
                            value='AAPL',
                            clearable=False,
                            style={'width': '150px'}
                        ),
                        html.Span('Period:', className='control-label'),
                        dcc.Dropdown(
                            id='period-dropdown',
                            options=[
                                {'label': '1 Month', 'value': '1mo'},
                                {'label': '3 Months', 'value': '3mo'},
                                {'label': '6 Months', 'value': '6mo'},
                                {'label': '1 Year', 'value': '1y'},
                                {'label': '2 Years', 'value': '2y'},
                            ],
                            value='3mo',
                            clearable=False,
                            style={'width': '130px'}
                        ),
                        html.Button('🔄 Refresh', id='refresh-btn', className='refresh-btn')
                    ]
                )
            ]
        ),
        
        # Ticker Info Banner
        html.Div(id='ticker-info-banner'),
        
        # Main Content Grid
        html.Div(
            className='grid-container',
            children=[
                # Main Chart Column
                html.Div([
                    html.Div(
                        className='main-chart-container',
                        children=[
                            dcc.Loading(
                                dcc.Graph(id='candlestick-chart'),
                                type='circle'
                            )
                        ]
                    ),
                    html.Div(
                        className='main-chart-container',
                        children=[
                            dcc.Loading(
                                dcc.Graph(id='rsi-chart'),
                                type='circle'
                            )
                        ]
                    )
                ]),
                
                # Side Panel
                html.Div(
                    className='side-panel',
                    children=[
                        # Fear & Greed Gauge
                        html.Div(
                            className='widget',
                            children=[
                                dcc.Loading(
                                    dcc.Graph(id='fear-greed-gauge'),
                                    type='circle'
                                )
                            ]
                        ),
                        
                        # Volatility
                        html.Div(
                            className='widget',
                            children=[
                                html.H4('⚡ Volatility', className='widget-title'),
                                dcc.Loading(
                                    dcc.Graph(id='volatility-bars'),
                                    type='circle'
                                )
                            ]
                        ),
                        
                        # Trend Indicator
                        html.Div(
                            className='widget',
                            children=[
                                html.H4('🎯 Trend', className='widget-title'),
                                dcc.Loading(
                                    dcc.Graph(id='trend-indicator'),
                                    type='circle'
                                )
                            ]
                        )
                    ]
                )
            ]
        ),
        
        # Bottom Section
        html.Div(
            className='bottom-section',
            children=[
                # Prediction Chart
                html.Div(
                    className='main-chart-container',
                    children=[
                        html.H4('🔮 ML Price Prediction', className='widget-title'),
                        dcc.Loading(
                            dcc.Graph(id='prediction-chart'),
                            type='circle'
                        )
                    ]
                ),
                
                # Alerts & Trends
                html.Div(
                    children=[
                        html.Div(id='alerts-panel'),
                        html.Div(id='trends-panel')
                    ]
                )
            ]
        ),
        
        # Hidden stores for data
        dcc.Store(id='stock-data-store'),
        dcc.Store(id='fear-greed-store'),
        
        # Auto-refresh interval (every 5 minutes)
        dcc.Interval(id='auto-refresh', interval=300000, n_intervals=0)
    ]
)


# Callbacks
@callback(
    [Output('stock-data-store', 'data'),
     Output('fear-greed-store', 'data')],
    [Input('ticker-dropdown', 'value'),
     Input('period-dropdown', 'value'),
     Input('refresh-btn', 'n_clicks'),
     Input('auto-refresh', 'n_intervals')]
)
def update_data(ticker, period, n_clicks, n_intervals):
    """Fetch and store data."""
    # Clear cache on refresh
    if n_clicks:
        clear_cache()
    
    # Fetch stock data
    df = fetch_stock_data(ticker, period)
    df = clean_ohlcv_data(df)
    
    # Fetch Fear & Greed
    fg_data = fetch_fear_greed_index()
    
    # Run alert checks
    alert_manager.run_all_checks(df, ticker, fg_data)
    
    # Convert to JSON-serializable format
    stock_data = {
        'dates': df.index.strftime('%Y-%m-%d').tolist() if not df.empty else [],
        'open': df['open'].tolist() if not df.empty else [],
        'high': df['high'].tolist() if not df.empty else [],
        'low': df['low'].tolist() if not df.empty else [],
        'close': df['close'].tolist() if not df.empty else [],
        'volume': df['volume'].tolist() if 'volume' in df.columns else []
    }
    
    fg_store = {
        'value': fg_data['value'],
        'classification': fg_data['classification']
    }
    
    return stock_data, fg_store


@callback(
    Output('ticker-info-banner', 'children'),
    [Input('ticker-dropdown', 'value'),
     Input('stock-data-store', 'data')]
)
def update_ticker_info(ticker, stock_data):
    """Update ticker info banner."""
    info = get_ticker_info(ticker)
    
    if stock_data and stock_data.get('close'):
        current_price = stock_data['close'][-1]
        if len(stock_data['close']) > 1:
            prev_price = stock_data['close'][-2]
            change = ((current_price - prev_price) / prev_price) * 100
        else:
            change = 0
    else:
        current_price = info.get('price', 0)
        change = info.get('change', 0)
    
    change_class = 'positive' if change >= 0 else 'negative'
    change_symbol = '+' if change >= 0 else ''
    
    return html.Div(
        className='ticker-info',
        children=[
            html.Span(info.get('name', ticker), className='ticker-name'),
            html.Span(f"${current_price:,.2f}", className='ticker-price', 
                     style={'color': '#00d4ff'}),
            html.Span(f"{change_symbol}{change:.2f}%", 
                     className=f'ticker-change {change_class}')
        ]
    )


@callback(
    Output('candlestick-chart', 'figure'),
    [Input('stock-data-store', 'data'),
     Input('ticker-dropdown', 'value')]
)
def update_candlestick(stock_data, ticker):
    """Update main candlestick chart."""
    if not stock_data or not stock_data.get('dates'):
        return create_candlestick_chart(pd.DataFrame(), ticker)
    
    df = pd.DataFrame({
        'open': stock_data['open'],
        'high': stock_data['high'],
        'low': stock_data['low'],
        'close': stock_data['close'],
        'volume': stock_data['volume']
    }, index=pd.to_datetime(stock_data['dates']))
    
    # Add indicators
    df_with_sma = calculate_sma(df, periods=[20, 50])
    indicators = {
        'SMA 20': df_with_sma['sma_20'],
        'SMA 50': df_with_sma['sma_50']
    }
    
    return create_candlestick_chart(df, ticker, indicators=indicators)


@callback(
    Output('rsi-chart', 'figure'),
    [Input('stock-data-store', 'data')]
)
def update_rsi(stock_data):
    """Update RSI chart."""
    if not stock_data or not stock_data.get('dates'):
        return create_indicator_chart(pd.DataFrame(), pd.Series(), 'RSI')
    
    df = pd.DataFrame({
        'close': stock_data['close']
    }, index=pd.to_datetime(stock_data['dates']))
    
    rsi = calculate_rsi(df)
    return create_indicator_chart(df, rsi, 'RSI')


@callback(
    Output('fear-greed-gauge', 'figure'),
    [Input('fear-greed-store', 'data')]
)
def update_fear_greed_gauge(fg_data):
    """Update Fear & Greed gauge."""
    if not fg_data:
        return create_fear_greed_gauge(50, 'Neutral')
    
    return create_fear_greed_gauge(
        fg_data.get('value', 50),
        fg_data.get('classification', 'Neutral')
    )


@callback(
    Output('volatility-bars', 'figure'),
    [Input('stock-data-store', 'data')]
)
def update_volatility(stock_data):
    """Update volatility bars."""
    if not stock_data or not stock_data.get('dates'):
        return create_volatility_bars({'current': 0, 'avg': 0, 'max': 100})
    
    df = pd.DataFrame({
        'close': stock_data['close']
    }, index=pd.to_datetime(stock_data['dates']))
    
    metrics = calculate_volatility_metrics(df)
    return create_volatility_bars(metrics)


@callback(
    Output('trend-indicator', 'figure'),
    [Input('stock-data-store', 'data')]
)
def update_trend(stock_data):
    """Update trend indicator."""
    if not stock_data or not stock_data.get('dates'):
        return create_trend_indicator('neutral', 0)
    
    df = pd.DataFrame({
        'open': stock_data['open'],
        'high': stock_data['high'],
        'low': stock_data['low'],
        'close': stock_data['close']
    }, index=pd.to_datetime(stock_data['dates']))
    
    trend = get_trend_signal(df)
    return create_trend_indicator(trend['signal'], trend['strength'])


@callback(
    Output('prediction-chart', 'figure'),
    [Input('stock-data-store', 'data'),
     Input('ticker-dropdown', 'value')]
)
def update_prediction(stock_data, ticker):
    """Update ML prediction chart."""
    if not stock_data or not stock_data.get('dates'):
        return create_prediction_chart(pd.DataFrame(), pd.DataFrame(), ticker)
    
    df = pd.DataFrame({
        'close': stock_data['close']
    }, index=pd.to_datetime(stock_data['dates']))
    
    # Generate forecast
    forecast_result = forecast_with_prophet(df, periods=30)
    forecast_df = forecast_result.get('forecast', pd.DataFrame())
    
    return create_prediction_chart(df, forecast_df, ticker)


@callback(
    Output('alerts-panel', 'children'),
    [Input('stock-data-store', 'data')]
)
def update_alerts(stock_data):
    """Update alerts panel."""
    alerts = alert_manager.get_alerts(limit=5)
    return create_alerts_panel(alerts)


@callback(
    Output('trends-panel', 'children'),
    [Input('stock-data-store', 'data'),
     Input('ticker-dropdown', 'value')]
)
def update_trends(stock_data, ticker):
    """Update trends panel."""
    if not stock_data or not stock_data.get('dates'):
        return create_trends_panel({'signal': 'neutral', 'strength': 0, 'details': []})
    
    df = pd.DataFrame({
        'open': stock_data['open'],
        'high': stock_data['high'],
        'low': stock_data['low'],
        'close': stock_data['close']
    }, index=pd.to_datetime(stock_data['dates']))
    
    trend = get_trend_signal(df)
    
    # Get prediction summary
    forecast_result = forecast_with_prophet(df, periods=30)
    prediction_summary = get_prediction_summary(forecast_result)
    
    return create_trends_panel(trend, prediction_summary)


# Run server
if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Trading Dashboard Starting...")
    print("="*60)
    print(f"📊 Default Tickers: {', '.join(DEFAULT_TICKERS)}")
    print("🌐 Open http://127.0.0.1:8050 in your browser")
    print("="*60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=8050)
