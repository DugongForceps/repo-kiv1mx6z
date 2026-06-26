import pytest

from src.orders.service import (
    calculate_order_total,
    create_order,
    get_order,
    get_order_total_formatted,
    list_orders,
)


class TestCalculateOrderTotal:
    def test_single_item(self):
        items = [{"price": 10.00, "quantity": 1}]
        result = calculate_order_total(items)
        assert result["subtotal"] == 10.00
        assert result["tax"] == 0.80
        assert result["total"] == 10.80

    def test_multiple_items(self):
        items = [
            {"price": 10.00, "quantity": 2},
            {"price": 5.00, "quantity": 3},
        ]
        result = calculate_order_total(items)
        assert result["subtotal"] == 35.00
        assert result["tax"] == 2.80
        assert result["total"] == 37.80

    def test_empty_items_raises(self):
        with pytest.raises(ValueError, match="must not be empty"):
            calculate_order_total([])

    def test_non_list_raises(self):
        with pytest.raises(TypeError, match="Expected a list"):
            calculate_order_total("not a list")

    def test_item_not_dict_raises(self):
        with pytest.raises(TypeError, match="must be a dict"):
            calculate_order_total(["not a dict"])

    def test_missing_price_raises(self):
        with pytest.raises(KeyError, match="missing required key 'price'"):
            calculate_order_total([{"quantity": 1}])

    def test_missing_quantity_raises(self):
        with pytest.raises(KeyError, match="missing required key 'quantity'"):
            calculate_order_total([{"price": 10.00}])

    def test_rounding(self):
        items = [{"price": 33.33, "quantity": 3}]
        result = calculate_order_total(items)
        assert result["subtotal"] == 99.99
        assert result["tax"] == 8.00
        assert result["total"] == 107.99


class TestGetOrder:
    def test_returns_order(self):
        result = get_order("order-1")
        assert result["status"] == "success"
        assert result["data"]["id"] == "order-1"
        assert result["data"]["status"] == "pending"

    def test_response_has_timestamp(self):
        result = get_order("order-1")
        assert "timestamp" in result


class TestCreateOrder:
    def test_create_valid_order(self):
        data = {
            "customer_email": "customer@example.com",
            "items": [{"price": 10.00, "quantity": 2}],
        }
        result = create_order(data)
        assert result["status"] == "success"
        assert result["data"]["customer_email"] == "customer@example.com"
        assert result["message"] == "Order created successfully"
        assert "totals" in result["data"]
        assert "created_at" in result["data"]

    def test_invalid_email(self):
        data = {
            "customer_email": "bad-email",
            "items": [{"price": 10.00, "quantity": 1}],
        }
        result = create_order(data)
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_missing_email(self):
        data = {"items": [{"price": 10.00, "quantity": 1}]}
        result = create_order(data)
        assert result["status"] == "error"

    def test_empty_items(self):
        data = {"customer_email": "customer@example.com", "items": []}
        result = create_order(data)
        assert result["status"] == "error"
        assert "at least one item" in result["error"]["message"]

    def test_negative_quantity(self):
        data = {
            "customer_email": "customer@example.com",
            "items": [{"price": 10.00, "quantity": -1}],
        }
        result = create_order(data)
        assert result["status"] == "error"
        assert "quantity must be positive" in result["error"]["message"]

    def test_zero_price(self):
        data = {
            "customer_email": "customer@example.com",
            "items": [{"price": 0, "quantity": 1}],
        }
        result = create_order(data)
        assert result["status"] == "error"
        assert "price must be positive" in result["error"]["message"]

    def test_non_dict_data(self):
        result = create_order("not a dict")
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_email_normalized(self):
        data = {
            "customer_email": "USER@EXAMPLE.COM",
            "items": [{"price": 10.00, "quantity": 1}],
        }
        result = create_order(data)
        assert result["status"] == "success"
        assert result["data"]["customer_email"] == "user@example.com"

    def test_email_with_spaces_rejected(self):
        data = {
            "customer_email": "  user@example.com  ",
            "items": [{"price": 10.00, "quantity": 1}],
        }
        result = create_order(data)
        assert result["status"] == "error"


class TestListOrders:
    def test_list_all_orders(self):
        result = list_orders()
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 2

    def test_filter_by_status(self):
        result = list_orders(status="pending")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
        assert result["data"]["items"][0]["status"] == "pending"

    def test_filter_completed(self):
        result = list_orders(status="completed")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1

    def test_filter_no_match(self):
        result = list_orders(status="cancelled")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 0

    def test_pagination(self):
        result = list_orders(page=1, page_size=1)
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
        assert result["data"]["pagination"]["total_items"] == 2


class TestGetOrderTotalFormatted:
    def test_default_currency(self):
        result = get_order_total_formatted("order-1")
        assert result["status"] == "success"
        assert result["data"]["order_id"] == "order-1"
        assert "$" in result["data"]["formatted_total"]

    def test_eur_currency(self):
        result = get_order_total_formatted("order-1", currency="EUR")
        assert result["status"] == "success"
        assert "\u20ac" in result["data"]["formatted_total"]
