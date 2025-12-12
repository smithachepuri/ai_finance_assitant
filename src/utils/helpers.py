def format_portfolio_table(holdings):
    table = []
    for ticker, qty in holdings:
        table.append({"Ticker": ticker, "Quantity": qty})
    return table
