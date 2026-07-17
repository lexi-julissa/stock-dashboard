# Stock Visualizer

A small web dashboard for pulling stock price history and comparing tickers side by side, built with Python and Dash.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Dash](https://img.shields.io/badge/Dash-2.17-informational)

## Features

- Look up any ticker (or several, comma-separated) and see closing price history on one chart
- Custom date range picker instead of a fixed lookback window
- At-a-glance stats: current price, % change over the selected period, period high/low
- Friendly error handling for invalid tickers instead of a raw stack trace
- Clean, minimal UI styled with custom CSS (no default Dash look)

## Tech stack

- [Dash](https://dash.plotly.com/) (Plotly) for the web app and charting
- [yfinance](https://github.com/ranaroussi/yfinance) for pulling historical price data from Yahoo Finance
- Pandas for data handling

## Demo

![Stock Visualizer Demo](DEMO.gif)


## Screenshot

![Screenshot](SS.png)

## Getting started

### Prerequisites

- Python 3.10 or later
- pip

### Setup

```bash
# clone the repo
git clone https://github.com/<your-username>/stock-dashboard.git
cd stock-dashboard

# create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt

# run the app
python app.py
```

Then open `http://127.0.0.1:8050` in your browser.

## Usage

1. Enter one or more ticker symbols (e.g. `AAPL` or `AAPL, MSFT, GOOGL`)
2. Pick a date range
3. The chart and stat cards update automatically

## Project structure

```
stock-dashboard/
├── app.py              # Dash app: layout + callback logic
├── assets/
│   └── style.css        # Custom styling (auto-loaded by Dash)
├── requirements.txt
└── README.md
```

## Possible next steps

- Moving average overlay (e.g. 20/50-day)
- Volume chart beneath the price chart
- Cache API responses to avoid re-fetching on every keystroke
- Deploy a live demo (Render, Railway, or Fly.io)

## License

MIT
