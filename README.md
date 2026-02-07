# 📈 Trading Dashboard

A real-time trading and investment dashboard built with Python, featuring ML-powered price predictions, technical indicators, and market sentiment analysis.

![Dashboard Preview](docs/dashboard_preview.png)

## ✨ Features

| Feature | Description |
|---------|-------------|
| **📊 Candlestick Charts** | Interactive price charts with SMA/EMA overlays and volume |
| **🔮 ML Predictions** | 30-day price forecasts using Prophet with confidence intervals |
| **😨 Fear & Greed Index** | Real-time market sentiment gauge (crypto) |
| **📉 RSI Indicator** | Relative Strength Index with overbought/oversold levels |
| **⚡ Volatility Bars** | Color-coded volatility status (HIGH/MODERATE/LOW) |
| **🔔 Smart Alerts** | RSI, volatility, and price movement notifications |
| **🎯 Trend Analysis** | Bullish/Bearish/Neutral signals with strength rating |

## 🎬 Demo

![Dashboard Demo](docs/demo.gif)

## 📦 Installation

### Prerequisites
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/trading-dashboard.git
cd trading-dashboard

# Create virtual environment with uv
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt
```

## 🚀 Usage

```bash
# Activate the virtual environment
source .venv/bin/activate

# Run the dashboard
python app.py
```

Then open **http://127.0.0.1:8050** in your browser.

## 📋 Default Tickers

The dashboard comes pre-configured with these tickers:

**Stocks:** AAPL, GOOGL, NVDA, MSFT, X, NKE, ADDYY  
**Crypto:** BTC-USD, ETH-USD

## 🗂️ Project Structure

```
trading-dashboard/
├── app.py                  # Main Dash application
├── requirements.txt        # Python dependencies
├── assets/
│   └── styles.css         # Custom styling
└── src/
    ├── data/
    │   ├── fetcher.py     # Data fetching (yfinance, Fear/Greed API)
    │   └── processor.py   # Data cleaning utilities
    ├── indicators/
    │   ├── technical.py   # SMA, EMA, RSI, MACD, Bollinger Bands
    │   ├── alerts.py      # Alert system
    │   └── ml_forecast.py # Prophet ML predictions
    └── components/
        ├── charts.py      # Candlestick & indicator charts
        ├── gauges.py      # Fear/Greed gauge, trend indicator
        ├── volatility.py  # Volatility visualization
        └── alerts_panel.py # Alerts & trends panels
```

## 🛠️ Tech Stack

- **[Dash](https://dash.plotly.com/)** - Web application framework
- **[Plotly](https://plotly.com/python/)** - Interactive visualizations
- **[yfinance](https://github.com/ranaroussi/yfinance)** - Market data
- **[Prophet](https://facebook.github.io/prophet/)** - Time-series forecasting
- **[pandas](https://pandas.pydata.org/)** - Data manipulation

## 📡 Data Sources

- **Market Data:** Yahoo Finance (via yfinance)
- **Fear & Greed Index:** [Alternative.me API](https://alternative.me/crypto/fear-and-greed-index/)

## 🔧 Configuration

### Adding Custom Tickers

Edit `src/data/fetcher.py`:

```python
DEFAULT_TICKERS = [
    'AAPL', 'GOOGL', 'NVDA', 'MSFT',  # Add your tickers here
    'BTC-USD', 'ETH-USD'
]
```

### Adjusting Refresh Rate

Edit `app.py` - modify the interval (in milliseconds):

```python
dcc.Interval(id='auto-refresh', interval=300000)  # 5 minutes
```

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

**⭐ Star this repo if you find it useful!**
