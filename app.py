
import streamlit as st
import pandas as pd

from modules.stock_manager import (
    add_stock,
    get_all_stocks,
    get_stock,
    update_stock,
    delete_stock
)
from analytics.calculations import (
    calculate_stock_investment,
    calculate_total_investment,
    calculate_total_stocks,
    calculate_total_quantity,
    calculate_stock_allocation,
    calculate_average_purchase_price,
    calculate_current_value,
    calculate_profit_loss,
    calculate_profit_loss_percentage,
    calculate_daily_returns,
    calculate_stock_volatility,
    calculate_annualized_volatility,
    calculate_maximum_drawdown,
    calculate_moving_averages,
    calculate_exponential_moving_averages,
    calculate_rsi,
    calculate_macd,
    calculate_bollinger_bands,
    calculate_atr,
    get_trend_interpretation,
    calculate_stock_performance_comparison
)


from data_services.market_data import (
    get_latest_stock_price,
    get_historical_stock_data
)


st.set_page_config(
    page_title="StockWise AI",
    page_icon="📈",
    layout="wide"
)



st.title("📈 StockWise AI")
st.subheader("Stock Portfolio Manager")

menu = st.sidebar.selectbox(
    "Select Operation",
    ["Add Stock", "View Stocks", "Update Stock", "Delete Stock"]
)


# ADD STOCK
if menu == "Add Stock":

    st.header("Add New Stock")

    with st.form("add_stock_form"):

        symbol = st.text_input("Stock Symbol")
        company = st.text_input("Company Name")
        quantity = st.number_input("Quantity", min_value=1, step=1)
        price = st.number_input("Purchase Price", min_value=0.01)

        submitted = st.form_submit_button("Add Stock")

        if submitted:
            try:
                add_stock(symbol, company, quantity, price)
                st.success("Stock added successfully!")

            except (ValueError, OSError) as error:
                st.error(str(error))


# VIEW STOCKS
elif menu == "View Stocks":

    st.header("My Stock Portfolio")

    try:
        stocks = get_all_stocks()

        if stocks:
            st.dataframe(stocks, use_container_width=True)
        else:
            st.info("No stocks available.")

    except (ValueError, OSError) as error:
        st.error(str(error))


# UPDATE STOCK
elif menu == "Update Stock":

    st.header("Update Stock")

    symbol = st.text_input("Enter Stock Symbol")

    if symbol:
        try:
            stock = get_stock(symbol)

            if stock:
                st.write("Company:", stock["company_name"])

                with st.form("update_stock_form"):

                    quantity = st.number_input(
                        "New Quantity",
                        min_value=1,
                        value=stock["quantity"]
                    )

                    price = st.number_input(
                        "New Purchase Price",
                        min_value=0.01,
                        value=float(stock["purchase_price"])
                    )

                    submitted = st.form_submit_button("Update Stock")

                    if submitted:
                        update_stock(symbol, quantity, price)
                        st.success("Stock updated successfully!")
                        st.rerun()

            else:
                st.warning("Stock not found.")

        except (ValueError, OSError) as error:
            st.error(str(error))


# DELETE STOCK
elif menu == "Delete Stock":

    st.header("Delete Stock")

    symbol = st.text_input("Enter Stock Symbol")

    if st.button("Delete Stock"):

        try:
            result = delete_stock(symbol)

            if result:
                st.success("Stock deleted successfully!")
                st.rerun()
            else:
                st.warning("Stock not found.")

        except (ValueError, OSError) as error:
            st.error(str(error))


# Portfolio Dashboard

st.header("📊 Portfolio Overview")

try:
    stocks = get_all_stocks()

    total_investment = calculate_total_investment(stocks)
    total_stocks = calculate_total_stocks(stocks)
    total_quantity = calculate_total_quantity(stocks)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Investment",
            f"₹{total_investment:,.2f}"
        )

    with col2:
        st.metric(
            "Total Companies",
            total_stocks
        )

    with col3:
        st.metric(
            "Total Shares",
            total_quantity
        )

except (ValueError, OSError, KeyError, TypeError) as error:
    st.error(str(error))



st.subheader("📋 Stock-wise Investment")

if stocks:

        investment_data = []

        for stock in stocks:

            investment = calculate_stock_investment(stock)

            
            investment_data.append({
                "Symbol": stock["symbol"],
                "Company": stock["company_name"],
                "Quantity": stock["quantity"],
                "Purchase Price": stock["purchase_price"],
                "Investment": investment,
                "Average Purchase Price": calculate_average_purchase_price(stock),
                "Allocation (%)": calculate_stock_allocation(
                    stock,
                    total_investment
                )
            })
        
        if total_investment > 0 and investment_data:

            df = pd.DataFrame(investment_data)

            st.subheader("Portfolio Allocation Chart")

            st.plotly_chart(
                {
                    "data": [{
                        "type": "pie",
                        "labels": df["Symbol"],
                        "values": df["Allocation (%)"]
                    }],
                    "layout": {
                        "showlegend": True
                    }
                },
                use_container_width=True
            )    

        

        st.dataframe(
            investment_data,
            use_container_width=True,
            hide_index=True
        )

else:
        st.info("No stocks available in your portfolio.")


try:

    result = get_latest_stock_price("RELIANCE")

    print("Stock Symbol:", result["symbol"])
    print("Latest Close:", result["price"])
    print("Price Date:", result["date"])

except Exception as error:

    print("Error:", error)



st.subheader("📈 Current Market Analysis")

if st.button("🔄 Refresh Market Data"):

    get_latest_stock_price.clear()

    st.rerun()


market_data = []
market_errors = []

for stock in stocks:

    try:
        market = get_latest_stock_price(stock["symbol"])

        investment = calculate_stock_investment(stock)

        current_value = calculate_current_value(
            stock["quantity"],
            market["price"]
        )

        profit_loss = calculate_profit_loss(
            current_value,
            investment
        )

        profit_loss_percentage = calculate_profit_loss_percentage(
            profit_loss,
            investment
        )

        market_data.append({
            "Symbol": stock["symbol"],
            "Latest Close": market["price"],
            "Price Date": market["date"],
            "Investment": investment,
            "Current Value": current_value,
            "Profit/Loss": profit_loss,
            "P/L (%)": profit_loss_percentage
        })

    except (ValueError, KeyError, OSError, TypeError) as error:
        market_errors.append(
            f"{stock['symbol']}: {error}"
        )


if market_data:

    st.dataframe(
        market_data,
        use_container_width=True,
        hide_index=True
    )

    # Calculate totals only for stocks with available market prices
    total_investment = sum(
        item["Investment"] for item in market_data
    )

    total_current_value = sum(
        item["Current Value"] for item in market_data
    )

    total_profit_loss = total_current_value - total_investment

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Current Value",
        f"₹{total_current_value:,.2f}"
    )

    col2.metric(
        "Profit / Loss",
        f"₹{total_profit_loss:,.2f}",
        f"{total_profit_loss / total_investment * 100:.2f}%"
        if total_investment > 0 else "0%"
    )

    col3.metric(
        "Priced Stocks",
        f"{len(market_data)} / {len(stocks)}"
    )

else:
    st.warning("Market prices are currently unavailable.")

if market_errors:

    with st.expander("Market Data Errors"):
        for error in market_errors:
            st.warning(error)




st.subheader("📊 Historical Stock Data")

stocks = get_all_stocks()

if stocks:
    selected_symbol = st.selectbox(
        "Select Stock",
        [stock["symbol"] for stock in stocks]
    )

    selected_period = st.selectbox(
        "Select Period",
        ["1mo", "3mo", "6mo", "1y", "5y"]
    )

    if st.button("Get Historical Data"):

        try:
            historical_data = get_historical_stock_data(
                selected_symbol,
                selected_period
            )

            # Calculate Daily Returns
            historical_data = calculate_daily_returns(
                historical_data
            )

            # Calculate Moving Averages
            historical_data = calculate_moving_averages(
                historical_data
            )

            # Calculate Exponential Moving Averages  
            historical_data = calculate_exponential_moving_averages(
                historical_data
            )

            # Calculate MACD
            historical_data = calculate_macd(historical_data)

            historical_data = calculate_rsi(historical_data)

            # Calculate Bollinger Bands
            historical_data = calculate_bollinger_bands(
                historical_data
            )

            # Calculate ATR
            historical_data = calculate_atr(historical_data)

            # Calculate Stock Volatility
            volatility = calculate_stock_volatility(historical_data)

            st.metric(
                "Daily Volatility",
                f"{volatility}%"
            )

            # Calculate Annualized Volatility
            annualized_volatility = calculate_annualized_volatility(
                historical_data
            )

            st.metric(
                label="Annualized Volatility",
                value=f"{annualized_volatility}%"
            )

            # Calculate Maximum Drawdown
            maximum_drawdown = calculate_maximum_drawdown(
                historical_data
            )

            historical_data = calculate_daily_returns(historical_data)

            historical_data = calculate_moving_averages(historical_data)

            historical_data = calculate_exponential_moving_averages(
                historical_data
            )

            historical_data = calculate_rsi(historical_data)

            historical_data = calculate_macd(historical_data)

            historical_data = calculate_bollinger_bands(historical_data)

            historical_data = calculate_atr(historical_data)

        

            # Technical Trend Interpretation

            st.subheader("📈 Technical Trend Interpretation")

            try:
                trend_result = get_trend_interpretation(historical_data)

                trend = trend_result["trend"]

                if trend == "Bullish":
                    st.success(f"Overall Trend: {trend}")

                elif trend == "Bearish":
                    st.error(f"Overall Trend: {trend}")

                else:
                    st.info(f"Overall Trend: {trend}")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Bullish Conditions",
                    trend_result["bullish_points"]
                )

                col2.metric(
                    "Bearish Conditions",
                    trend_result["bearish_points"]
                )

                st.write("**Individual Indicator Conditions**")

                st.write(
                    "Price Trend:",
                    trend_result["price_trend"]
                )

                st.write(
                    "MACD Trend:",
                    trend_result["macd_trend"]
                )

                st.write(
                    "RSI Trend:",
                    trend_result["rsi_trend"]
                )

            except ValueError as error:
                st.warning(str(error))

            st.subheader("📊 Technical Indicators Summary")


                # Get latest available value safely
            def get_latest_value(column):
                    values = historical_data[column].dropna()

                    if values.empty:
                        return None

                    return float(values.iloc[-1])


                # Get indicator values
            latest_close = get_latest_value("Close")

            latest_rsi = get_latest_value("RSI")

            latest_macd = get_latest_value("MACD")

            latest_signal = get_latest_value("Signal Line")

            latest_sma20 = get_latest_value("SMA 20")

            latest_sma50 = get_latest_value("SMA 50")

            latest_ema12 = get_latest_value("EMA 12")

            latest_ema26 = get_latest_value("EMA 26")

            latest_atr = get_latest_value("ATR")

            latest_bb_upper = get_latest_value("BB Upper")

            latest_bb_lower = get_latest_value("BB Lower")


            # Row 1
            col1, col2, col3 = st.columns(3)

            col1.metric(
                    "Latest Close",
                    f"₹{latest_close:.2f}" if latest_close is not None else "N/A"
                )

            col2.metric(
                    "RSI (14)",
                    f"{latest_rsi:.2f}" if latest_rsi is not None else "N/A"
                )

            col3.metric(
                    "ATR (14)",
                    f"₹{latest_atr:.2f}" if latest_atr is not None else "N/A"
                )


            # Row 2
            col1, col2, col3 = st.columns(3)

            col1.metric(
                    "MACD",
                    f"{latest_macd:.2f}" if latest_macd is not None else "N/A"
                )

            col2.metric(
                    "Signal Line",
                    f"{latest_signal:.2f}" if latest_signal is not None else "N/A"
                )

            col3.metric(
                    "SMA 20",
                    f"₹{latest_sma20:.2f}" if latest_sma20 is not None else "N/A"
                )


                # Row 3
            col1, col2, col3 = st.columns(3)

            col1.metric(
                    "SMA 50",
                    f"₹{latest_sma50:.2f}" if latest_sma50 is not None else "N/A"
                )

            col2.metric(
                    "EMA 12",
                    f"₹{latest_ema12:.2f}" if latest_ema12 is not None else "N/A"
                )

            col3.metric(
                    "EMA 26",
                    f"₹{latest_ema26:.2f}" if latest_ema26 is not None else "N/A"
                )


                # Row 4
            col1, col2 = st.columns(2)

            col1.metric(
                    "Bollinger Upper",
                    f"₹{latest_bb_upper:.2f}" if latest_bb_upper is not None else "N/A"
                )

            col2.metric(
                    "Bollinger Lower",
                    f"₹{latest_bb_lower:.2f}" if latest_bb_lower is not None else "N/A"
                )

            maximum_drawdown = calculate_maximum_drawdown(
                historical_data
            )

            st.metric(
                "Maximum Drawdown",
                f"{maximum_drawdown}%"
            )

            st.metric(
                label="Maximum Drawdown",
                value=f"{maximum_drawdown}%"
            )

            # Display Historical Data
            st.subheader("Historical Stock Prices")

            st.dataframe(
                historical_data,
                use_container_width=True,
                hide_index=True
            )

            # Closing Price Chart
            st.subheader("Closing Price Chart")

            st.line_chart(
                historical_data.set_index("Date")["Close"]
            )

            st.subheader("Moving Average Analysis")

            moving_average_chart = historical_data.set_index("Date")[
                ["Close", "SMA 20", "SMA 50"]
            ]

            st.line_chart(
                moving_average_chart
            )

            st.subheader("Exponential Moving Average (EMA)")

            ema_chart = historical_data.set_index("Date")[
                ["Close", "EMA 12", "EMA 26"]
            ]

            st.line_chart(ema_chart)

            st.subheader("Relative Strength Index (RSI)")

            st.line_chart(
                historical_data.set_index("Date")["RSI"]
            )

            latest_rsi = historical_data["RSI"].dropna().iloc[-1]

            st.metric(
                label="Latest RSI (14)",
                value=f"{latest_rsi:.2f}"
            )

            if latest_rsi >= 70:
                st.warning("RSI indicates the Overbought zone.")

            elif latest_rsi <= 30:
                st.info("RSI indicates the Oversold zone.")

            else:
                st.success("RSI is in the neutral zone.")

            st.subheader("MACD Analysis")

            macd_chart = historical_data.set_index("Date")[
                ["MACD", "Signal Line"]
            ]

            st.line_chart(macd_chart)

            st.subheader("MACD Histogram")

            st.bar_chart(
                historical_data.set_index("Date")["MACD Histogram"]
            )

            latest_macd = historical_data["MACD"].iloc[-1]

            latest_signal = historical_data["Signal Line"].iloc[-1]

            col1, col2 = st.columns(2)

            col1.metric(
                "Latest MACD",
                f"{latest_macd:.2f}"
            )

            col2.metric(
                "Latest Signal Line",
                f"{latest_signal:.2f}"
            )

            st.subheader("Bollinger Bands Analysis")

            bollinger_chart = historical_data.set_index("Date")[
                ["Close", "BB Upper", "BB Middle", "BB Lower"]
            ]

            st.line_chart(bollinger_chart)

            st.subheader("Average True Range (ATR)")

            latest_atr = historical_data["ATR"].dropna().iloc[-1]

            st.metric(
                label="Latest ATR (14)",
                value=f"₹{latest_atr:.2f}"
            )

            st.line_chart(
                historical_data.set_index("Date")["ATR"]
            )

            # Daily Returns Chart
            st.subheader("Daily Returns (%)")

            st.line_chart(
                historical_data.set_index("Date")["Daily Return (%)"]
            )

        except (ValueError, OSError) as error:
            st.error(str(error))

else:
    st.info("Please add stocks to view historical data.")

st.divider()

st.subheader("📊 Stock Performance Comparison")

stocks = get_all_stocks()

if len(stocks) >= 2:

    stock_symbols = [
        stock["symbol"] for stock in stocks
    ]

    selected_symbols = st.multiselect(
        "Select Stocks to Compare",
        stock_symbols,
        default=stock_symbols[:2]
    )

    selected_period = st.selectbox(
        "Select Comparison Period",
        ["1mo", "3mo", "6mo", "1y", "5y"],
        key="comparison_period"
    )

    if st.button("Compare Stock Performance"):

        if len(selected_symbols) < 2:
            st.warning("Please select at least 2 stocks.")

        else:
            import pandas as pd

            all_stock_data = []

            for symbol in selected_symbols:
                try:
                    historical_data = get_historical_stock_data(
                        symbol,
                        selected_period
                    )

                    historical_data["Symbol"] = symbol

                    all_stock_data.append(historical_data)

                except (ValueError, OSError) as error:
                    st.warning(f"{symbol}: {error}")

            if len(all_stock_data) >= 2:

                combined_data = pd.concat(
                    all_stock_data,
                    ignore_index=True
                )

                try:
                    comparison_data = (
                        calculate_stock_performance_comparison(
                            combined_data
                        )
                    )

                    st.write("### Performance Comparison (%)")

                    st.line_chart(comparison_data)

                    st.write("### Performance Summary")

                    latest_performance = (
                        comparison_data.ffill().iloc[-1]
                    )

                    st.dataframe(
                        latest_performance.rename(
                            "Total Return (%)"
                        ).to_frame(),
                        use_container_width=True
                    )

                except (ValueError, IndexError) as error:
                    st.error(str(error))

            else:
                st.warning(
                    "Not enough stock data available for comparison."
                )

else:
    st.info("Please add at least 2 stocks to compare performance.")    