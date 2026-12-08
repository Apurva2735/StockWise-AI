
import streamlit as st

from modules.stock_manager import (
    add_stock,
    get_all_stocks,
    get_stock,
    update_stock,
    delete_stock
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
