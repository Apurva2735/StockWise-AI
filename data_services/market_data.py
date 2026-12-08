
import yfinance as yf
import streamlit as st


@st.cache_data(ttl=300)
def get_latest_stock_price(symbol):

    ticker_symbol = symbol.upper().strip() + ".NS"

    ticker = yf.Ticker(ticker_symbol)

    history = ticker.history(
        period="5d",
        interval="1d",
        auto_adjust=False
    )

    if history.empty:
        raise ValueError(
            f"Market data not available for {ticker_symbol}"
        )

    latest_close = history["Close"].dropna()

    if latest_close.empty:
        raise ValueError("Closing price is unavailable")

    latest_price = latest_close.iloc[-1]
    latest_date = latest_close.index[-1]

    return {
        "symbol": symbol.upper(),
        "price": round(float(latest_price), 2),
        "date": str(latest_date.date())
    }

@st.cache_data(ttl=300)
def get_historical_stock_data(symbol, period="1mo"):
    ticker_symbol = symbol.upper().strip() + ".NS"

    ticker = yf.Ticker(ticker_symbol)

    history = ticker.history(
        period=period,
        interval="1d",
        auto_adjust=False
    )

    if history.empty:
        raise ValueError(
            f"Historical data not available for {ticker_symbol}"
        )

    history = history.reset_index()

    history["Date"] = history["Date"].dt.strftime("%Y-%m-%d")

    return history[
        ["Date", "Open", "High", "Low", "Close", "Volume"]
    ]

