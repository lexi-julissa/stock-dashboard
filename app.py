"""
Stock Visualizer
A small Dash app for pulling stock price history and comparing tickers.
"""
import datetime as dt

import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import yfinance as yf

app = dash.Dash(__name__)
app.title = "Stock Visualizer"
server = app.server  # exposed for deployment (gunicorn, Render, etc.)

DEFAULT_TICKERS = "AAPL"
DEFAULT_START = (dt.date.today() - dt.timedelta(days=365)).isoformat()
DEFAULT_END = dt.date.today().isoformat()

# A small fixed palette so lines stay consistent across re-renders
LINE_COLORS = ["#0F6E56", "#185FA5", "#D85A30", "#993C1D", "#534AB7"]


def empty_state(message: str, tone: str = "info"):
    """A friendly placeholder for empty/error states instead of a blank div or stack trace."""
    return html.Div(message, className=f"state-message state-{tone}")


app.layout = html.Div(
    className="page",
    children=[
        html.Header(
            className="header",
            children=[
                html.Div(
                    [
                        html.H1("Stock visualizer"),
                        html.P(
                            "Track and compare stock performance over time",
                            className="subtitle",
                        ),
                    ]
                ),
            ],
        ),
        html.Div(
            className="controls card",
            children=[
                html.Div(
                    className="control-group",
                    children=[
                        html.Label("Ticker symbols", htmlFor="ticker-input"),
                        dcc.Input(
                            id="ticker-input",
                            value=DEFAULT_TICKERS,
                            type="text",
                            placeholder="e.g. AAPL, MSFT, GOOGL",
                            debounce=True,
                        ),
                    ],
                ),
                html.Div(
                    className="control-group",
                    children=[
                        html.Label("Date range", htmlFor="date-range"),
                        dcc.DatePickerRange(
                            id="date-range",
                            start_date=DEFAULT_START,
                            end_date=DEFAULT_END,
                            display_format="YYYY-MM-DD",
                            max_date_allowed=DEFAULT_END,
                        ),
                    ],
                ),
            ],
        ),
        html.Div(id="stat-cards", className="stat-cards"),
        dcc.Loading(
            id="loading",
            type="dot",
            children=html.Div(id="output-graph", className="card graph-card"),
        ),
        html.Footer(
            className="footer",
            children=["Data via Yahoo Finance (yfinance). For informational purposes only."],
        ),
    ],
)


def fetch_history(ticker: str, start: str, end: str):
    df = yf.download(ticker, start=start, end=end, progress=False)
    if df is None or df.empty:
        return None
    return df


def make_stat_card(label: str, value: str, tone: str = ""):
    return html.Div(
        className="stat-card",
        children=[
            html.P(label, className="stat-label"),
            html.P(value, className=f"stat-value {tone}"),
        ],
    )


@app.callback(
    [Output("output-graph", "children"), Output("stat-cards", "children")],
    [
        Input("ticker-input", "value"),
        Input("date-range", "start_date"),
        Input("date-range", "end_date"),
    ],
)
def update_dashboard(ticker_input, start_date, end_date):
    if not ticker_input:
        return empty_state("Enter at least one ticker symbol to get started."), []

    tickers = [t.strip().upper() for t in ticker_input.split(",") if t.strip()]
    if not tickers:
        return empty_state("Enter at least one ticker symbol to get started."), []

    traces = []
    stat_cards = []
    failed = []

    for i, ticker in enumerate(tickers):
        try:
            df = fetch_history(ticker, start_date, end_date)
        except Exception:
            failed.append(ticker)
            continue

        if df is None:
            failed.append(ticker)
            continue

        close = df["Close"].squeeze()
        traces.append(
            {
                "x": df.index,
                "y": close,
                "type": "line",
                "name": ticker,
                "line": {"color": LINE_COLORS[i % len(LINE_COLORS)]},
            }
        )

        # Stat cards only for the first ticker to keep the header readable
        if i == 0 and len(close) > 0:
            current = float(close.iloc[-1])
            first = float(close.iloc[0])
            pct_change = ((current - first) / first) * 100 if first else 0
            tone = "positive" if pct_change >= 0 else "negative"
            sign = "+" if pct_change >= 0 else ""

            stat_cards = [
                make_stat_card("Current price", f"${current:,.2f}"),
                make_stat_card(
                    "Change (period)", f"{sign}{pct_change:.1f}%", tone
                ),
                make_stat_card("Period high", f"${float(close.max()):,.2f}"),
                make_stat_card("Period low", f"${float(close.min()):,.2f}"),
            ]

    if not traces:
        return (
            empty_state(
                f"Couldn't find data for: {', '.join(failed)}. Check the ticker symbol and try again.",
                tone="error",
            ),
            [],
        )

    graph = dcc.Graph(
        id="price-graph",
        figure={
            "data": traces,
            "layout": {
                "margin": {"l": 50, "r": 20, "t": 20, "b": 40},
                "paper_bgcolor": "rgba(0,0,0,0)",
                "plot_bgcolor": "rgba(0,0,0,0)",
                "legend": {"orientation": "h", "y": -0.2},
                "font": {"family": "Inter, system-ui, sans-serif"},
                "yaxis": {"title": "Close price (USD)"},
            },
        },
        config={"displayModeBar": False},
    )

    if failed:
        return (
            html.Div(
                [
                    graph,
                    empty_state(
                        f"Note: couldn't load data for {', '.join(failed)}.",
                        tone="warning",
                    ),
                ]
            ),
            stat_cards,
        )

    return graph, stat_cards


if __name__ == "__main__":
    app.run(debug=True)
