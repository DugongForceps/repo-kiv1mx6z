def format_currency(amount, currency="USD"):
    """Format a monetary amount with the appropriate currency symbol.

    Returns:
        str: Formatted currency string (e.g., "$29.99").
    """
    symbols = {"USD": "$", "EUR": "\u20ac", "GBP": "\u00a3"}
    symbol = symbols.get(currency, currency)
    return f"{symbol}{amount:.2f}"
