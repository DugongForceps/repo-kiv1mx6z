import pytest

from src.shared.formatting import format_currency


class TestFormatCurrency:
    def test_usd_format(self):
        assert format_currency(29.99, "USD") == "$29.99"

    def test_eur_format(self):
        assert format_currency(29.99, "EUR") == "\u20ac29.99"

    def test_gbp_format(self):
        assert format_currency(29.99, "GBP") == "\u00a329.99"

    def test_default_currency_is_usd(self):
        assert format_currency(10.00) == "$10.00"

    def test_unknown_currency_uses_code(self):
        assert format_currency(100.00, "JPY") == "JPY100.00"

    def test_zero_amount(self):
        assert format_currency(0) == "$0.00"

    def test_integer_amount(self):
        assert format_currency(100) == "$100.00"

    def test_negative_amount_raises(self):
        with pytest.raises(ValueError, match="non-negative"):
            format_currency(-5.00)

    def test_string_amount_raises(self):
        with pytest.raises(TypeError, match="must be a number"):
            format_currency("29.99")

    def test_none_amount_raises(self):
        with pytest.raises(TypeError, match="must be a number"):
            format_currency(None)

    def test_rounding(self):
        assert format_currency(29.999) == "$30.00"
