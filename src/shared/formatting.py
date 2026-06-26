def format_currency(amount, currency="USD"):
    """Format a monetary amount with the appropriate currency symbol.

    Returns:
        str: Formatted currency string (e.g., "$29.99").

    Raises:
        TypeError: If amount is not a number.
        ValueError: If amount is negative.
    """
    if not isinstance(amount, (int, float)):
        raise TypeError(f"Amount must be a number, got {type(amount).__name__}")
    if amount < 0:
        raise ValueError(f"Amount must be non-negative, got {amount}")
    symbols = {"USD": "$", "EUR": "\u20ac", "GBP": "\u00a3"}
    symbol = symbols.get(currency, currency)
    return f"{symbol}{amount:.2f}"
