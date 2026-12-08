import math
import pandas as pd

def calculate_stock_investment(stock):

    investment = (
        stock["quantity"] * stock["purchase_price"]
    )

    return investment


def calculate_total_investment(stocks):

    total = 0

    for stock in stocks:
        investment = calculate_stock_investment(stock)
        total += investment

    return total


def calculate_total_stocks(stocks):

    return len(stocks)


def calculate_total_quantity(stocks):

    total_quantity = 0

    for stock in stocks:
        total_quantity += stock["quantity"]

    return total_quantity



def calculate_stock_allocation(stock, total_investment):

    if total_investment <= 0:
        return 0

    stock_investment = calculate_stock_investment(stock)

    allocation = (stock_investment / total_investment) * 100

    return round(allocation, 2)


def calculate_average_purchase_price(stock):

    quantity = stock["quantity"]
    purchase_price = stock["purchase_price"]

    if quantity <= 0:
        return 0

    total_investment = quantity * purchase_price

    average_price = total_investment / quantity

    return round(average_price, 2)

def calculate_current_value(quantity, current_price):

    return round(quantity * current_price, 2)

def calculate_profit_loss(current_value, investment):

    return round(current_value - investment, 2)

def calculate_profit_loss_percentage(profit_loss, investment):

    if investment <= 0:
        return 0

    return round((profit_loss / investment) * 100, 2)

def calculate_daily_returns(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    historical_data = historical_data.copy()

    historical_data["Daily Return (%)"] = (
        historical_data["Close"].pct_change() * 100
    )

    historical_data["Daily Return (%)"] = (
        historical_data["Daily Return (%)"].round(2)
    )

    return historical_data

def calculate_stock_volatility(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    daily_returns = historical_data["Close"].pct_change().dropna()

    if len(daily_returns) < 2:
        raise ValueError("Not enough data to calculate volatility")

    volatility = daily_returns.std() * 100

    return round(float(volatility), 2)

def calculate_annualized_volatility(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    daily_returns = (
        historical_data["Close"].pct_change().dropna()
    )

    if len(daily_returns) < 2:
        raise ValueError("Not enough data to calculate volatility")

    daily_volatility = daily_returns.std()

    annualized_volatility = (
        daily_volatility * math.sqrt(252) * 100
    )

    return round(float(annualized_volatility), 2)

def calculate_maximum_drawdown(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    closing_prices = historical_data["Close"].dropna()

    if closing_prices.empty:
        raise ValueError("Closing prices are unavailable")

    if (closing_prices <= 0).any():
        raise ValueError("Closing prices must be positive")

    # Calculate running highest price
    running_peak = closing_prices.cummax()

    # Calculate drawdown percentage
    drawdowns = (
        (closing_prices - running_peak) / running_peak
    ) * 100

    # Find maximum drawdown
    maximum_drawdown = drawdowns.min()

    return round(float(maximum_drawdown), 2)

def calculate_moving_averages(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    historical_data = historical_data.copy()

    historical_data["SMA 20"] = (
        historical_data["Close"]
        .rolling(window=20)
        .mean()
        .round(2)
    )

    historical_data["SMA 50"] = (
        historical_data["Close"]
        .rolling(window=50)
        .mean()
        .round(2)
    )

    return historical_data

def calculate_exponential_moving_averages(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    historical_data = historical_data.copy()

    # EMA 12
    historical_data["EMA 12"] = (
        historical_data["Close"]
        .ewm(span=12, adjust=False)
        .mean()
        .round(2)
    )

    # EMA 26
    historical_data["EMA 26"] = (
        historical_data["Close"]
        .ewm(span=26, adjust=False)
        .mean()
        .round(2)
    )

    return historical_data

def calculate_rsi(historical_data, period=14):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    if period <= 0:
        raise ValueError("Period must be greater than zero")

    historical_data = historical_data.copy()

    price_changes = historical_data["Close"].diff()

    gains = price_changes.clip(lower=0)
    losses = -price_changes.clip(upper=0)

    avg_gain = gains.rolling(window=period).mean()
    avg_loss = losses.rolling(window=period).mean()

    rsi_values = [float("nan")] * len(historical_data)

    for i in range(period, len(historical_data)):

        if i == period:
            current_gain = avg_gain.iloc[i]
            current_loss = avg_loss.iloc[i]

        else:
            current_gain = (
                previous_gain * (period - 1) + gains.iloc[i]
            ) / period

            current_loss = (
                previous_loss * (period - 1) + losses.iloc[i]
            ) / period

        previous_gain = current_gain
        previous_loss = current_loss

        if current_loss == 0:
            rsi = 100.0 if current_gain > 0 else 50.0

        else:
            rs = current_gain / current_loss
            rsi = 100 - (100 / (1 + rs))

        rsi_values[i] = round(rsi, 2)

    historical_data["RSI"] = rsi_values

    return historical_data

def calculate_macd(historical_data):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    historical_data = historical_data.copy()

    # Calculate EMA 12
    ema_12 = historical_data["Close"].ewm(
        span=12,
        adjust=False
    ).mean()

    # Calculate EMA 26
    ema_26 = historical_data["Close"].ewm(
        span=26,
        adjust=False
    ).mean()

    # MACD Line
    historical_data["MACD"] = ema_12 - ema_26

    # Signal Line
    historical_data["Signal Line"] = (
        historical_data["MACD"]
        .ewm(span=9, adjust=False)
        .mean()
    )

    # MACD Histogram
    historical_data["MACD Histogram"] = (
        historical_data["MACD"]
        - historical_data["Signal Line"]
    )

    return historical_data

def calculate_bollinger_bands(historical_data, period=20):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    historical_data = historical_data.copy()

    # Middle Band: 20-day SMA
    historical_data["BB Middle"] = (
        historical_data["Close"]
        .rolling(window=period)
        .mean()
    )

    # Standard Deviation
    rolling_std = (
        historical_data["Close"]
        .rolling(window=period)
        .std()
    )

    # Upper Band
    historical_data["BB Upper"] = (
        historical_data["BB Middle"] + (2 * rolling_std)
    )

    # Lower Band
    historical_data["BB Lower"] = (
        historical_data["BB Middle"] - (2 * rolling_std)
    )

    return historical_data

def calculate_atr(historical_data, period=14):
    if historical_data.empty:
        raise ValueError("Historical data is empty")

    if period <= 0:
        raise ValueError("Period must be greater than zero")

    required_columns = ["High", "Low", "Close"]

    if not all(col in historical_data.columns for col in required_columns):
        raise ValueError("Required price columns are missing")

    historical_data = historical_data.copy()

    previous_close = historical_data["Close"].shift(1)

    # Calculate True Range
    true_range = pd.concat(
        [
            historical_data["High"] - historical_data["Low"],
            (historical_data["High"] - previous_close).abs(),
            (historical_data["Low"] - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    historical_data["True Range"] = true_range

    # Calculate ATR using Wilder smoothing
    atr_values = [float("nan")] * len(historical_data)

    if len(historical_data) >= period:
        initial_atr = true_range.iloc[:period].mean()
        atr_values[period - 1] = initial_atr

        previous_atr = initial_atr

        for i in range(period, len(historical_data)):
            current_atr = (
                (previous_atr * (period - 1)) + true_range.iloc[i]
            ) / period

            atr_values[i] = current_atr
            previous_atr = current_atr

    historical_data["ATR"] = atr_values

    return historical_data

def get_trend_interpretation(historical_data):

    if historical_data.empty:
        raise ValueError("Historical data is empty")

    required_columns = [
        "Close",
        "SMA 20",
        "SMA 50",
        "RSI",
        "MACD",
        "Signal Line"
    ]

    for column in required_columns:
        if column not in historical_data.columns:
            raise ValueError(f"{column} is missing")

    latest = historical_data.dropna(
        subset=required_columns
    )

    if latest.empty:
        raise ValueError("Not enough data for trend analysis")

    latest = latest.iloc[-1]

    close = latest["Close"]
    sma20 = latest["SMA 20"]
    sma50 = latest["SMA 50"]
    rsi = latest["RSI"]
    macd = latest["MACD"]
    signal = latest["Signal Line"]

    # Individual conditions
    price_trend = close > sma20 > sma50
    macd_trend = macd > signal
    rsi_trend = rsi > 50

    bullish_points = sum([
        price_trend,
        macd_trend,
        rsi_trend
    ])

    bearish_points = sum([
        close < sma20 < sma50,
        macd < signal,
        rsi < 50
    ])

    if bullish_points >= 2 and bullish_points > bearish_points:
        overall_trend = "Bullish"

    elif bearish_points >= 2 and bearish_points > bullish_points:
        overall_trend = "Bearish"

    else:
        overall_trend = "Neutral"

    return {
        "trend": overall_trend,
        "bullish_points": bullish_points,
        "bearish_points": bearish_points,
        "price_trend": "Bullish" if price_trend else "Not Bullish",
        "macd_trend": "Bullish" if macd_trend else "Bearish",
        "rsi_trend": "Positive" if rsi_trend else "Weak"
    }

def calculate_stock_performance_comparison(stock_data):
    if stock_data.empty:
        raise ValueError("Stock data is empty")

    required_columns = ["Date", "Symbol", "Close"]

    for column in required_columns:
        if column not in stock_data.columns:
            raise ValueError(f"{column} column is missing")

    # Convert rows into columns for each stock
    close_prices = stock_data.pivot(
        index="Date",
        columns="Symbol",
        values="Close"
    )

    # Calculate percentage performance from the first available close
    performance = close_prices.apply(
        lambda prices: (
            (prices / prices.dropna().iloc[0] - 1) * 100
        )
    )

    return performance.round(2)