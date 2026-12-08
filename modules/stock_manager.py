
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
FILE_PATH = os.path.join(BASE_DIR, "data", "stocks.json")


def get_all_stocks():

    if not os.path.exists(FILE_PATH):
        return []

    try:
        with open(FILE_PATH, "r") as file:
            stocks = json.load(file)

        if not isinstance(stocks, list):
            raise ValueError("Invalid stock data format")

        return stocks

    except json.JSONDecodeError:
        raise ValueError("Stocks JSON file is corrupted")


def save_stocks(stocks):

    os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)

    with open(FILE_PATH, "w") as file:
        json.dump(stocks, file, indent=4)


# CREATE
def add_stock(symbol, company_name, quantity, purchase_price):

    symbol = symbol.strip().upper()
    company_name = company_name.strip()

    if not symbol:
        raise ValueError("Stock symbol is required")

    if not company_name:
        raise ValueError("Company name is required")

    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer")

    if isinstance(purchase_price, bool) or not isinstance(purchase_price, (int, float)) or purchase_price <= 0:
        raise ValueError("Purchase price must be greater than zero")

    stocks = get_all_stocks()

    for stock in stocks:
        if stock["symbol"] == symbol:
            raise ValueError("Stock already exists")

    stock = {
        "symbol": symbol,
        "company_name": company_name,
        "quantity": quantity,
        "purchase_price": purchase_price
    }

    stocks.append(stock)
    save_stocks(stocks)

    return stock


# READ
def get_stock(symbol):

    symbol = symbol.strip().upper()

    stocks = get_all_stocks()

    for stock in stocks:
        if stock["symbol"] == symbol:
            return stock

    return None


# UPDATE
def update_stock(symbol, new_quantity, new_purchase_price):

    symbol = symbol.strip().upper()

    if isinstance(new_quantity, bool) or not isinstance(new_quantity, int) or new_quantity <= 0:
        raise ValueError("Quantity must be a positive integer")

    if isinstance(new_purchase_price, bool) or not isinstance(new_purchase_price, (int, float)) or new_purchase_price <= 0:
        raise ValueError("Purchase price must be greater than zero")

    stocks = get_all_stocks()

    for stock in stocks:

        if stock["symbol"] == symbol:

            stock["quantity"] = new_quantity
            stock["purchase_price"] = new_purchase_price

            save_stocks(stocks)

            return True

    return False


# DELETE
def delete_stock(symbol):

    symbol = symbol.strip().upper()

    stocks = get_all_stocks()

    updated_stocks = [
        stock for stock in stocks
        if stock["symbol"] != symbol
    ]

    if len(stocks) == len(updated_stocks):
        return False

    save_stocks(updated_stocks)

    return True
