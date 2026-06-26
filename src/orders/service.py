import logging
from datetime import datetime, timezone

from src.shared.formatting import format_currency
from src.shared.pagination import paginate_results
from src.shared.response import format_error_response, format_response
from src.shared.validation import validate_email

logger = logging.getLogger(__name__)


def calculate_order_total(items):
    if not isinstance(items, list):
        raise TypeError(f"Expected a list of items, got {type(items).__name__}")
    if not items:
        raise ValueError("Items list must not be empty")
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise TypeError(f"Item at index {i} must be a dict, got {type(item).__name__}")
        if "price" not in item:
            raise KeyError(f"Item at index {i} is missing required key 'price'")
        if "quantity" not in item:
            raise KeyError(f"Item at index {i} is missing required key 'quantity'")

    subtotal = sum(item["price"] * item["quantity"] for item in items)
    tax = subtotal * 0.08
    return {
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "total": round(subtotal + tax, 2),
    }


def get_order(order_id):
    logger.info(f"Fetching order with id: {order_id}")
    try:
        order = {
            "id": order_id,
            "user_id": "user-1",
            "items": [{"product_id": "p1", "price": 29.99, "quantity": 2}],
            "status": "pending",
        }
        if not order:
            return format_error_response("Order not found", "NOT_FOUND")
        return format_response(order)
    except Exception as e:
        logger.error(f"Error fetching order {order_id}: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def create_order(data):
    logger.info("Creating new order")
    try:
        if not isinstance(data, dict):
            return format_error_response("Request data must be a JSON object", "VALIDATION_ERROR")

        valid, error = validate_email(data.get("customer_email"))
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        items = data.get("items", [])
        if not items:
            return format_error_response("Order must have at least one item", "VALIDATION_ERROR")

        for item in items:
            if item.get("quantity", 0) <= 0:
                return format_error_response("Item quantity must be positive", "VALIDATION_ERROR")
            if item.get("price", 0) <= 0:
                return format_error_response("Item price must be positive", "VALIDATION_ERROR")

        totals = calculate_order_total(items)

        order = {
            "id": "new-order-id",
            "customer_email": data["customer_email"].lower().strip(),
            "items": items,
            "totals": totals,
            "status": "pending",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return format_response(order, message="Order created successfully")
    except Exception as e:
        logger.error(f"Error creating order: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def list_orders(page=1, page_size=20, status=None):
    logger.info(f"Listing orders, page={page}, status={status}")
    try:
        orders = [
            {"id": "1", "user_id": "user-1", "status": "pending", "total": 64.79},
            {"id": "2", "user_id": "user-2", "status": "completed", "total": 129.99},
        ]

        if status:
            orders = [o for o in orders if o["status"] == status]

        result = paginate_results(orders, page, page_size)
        return format_response(result)
    except Exception as e:
        logger.error(f"Error listing orders: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def get_order_total_formatted(order_id, currency="USD"):
    try:
        order_response = get_order(order_id)
        if order_response["status"] == "error":
            return order_response
        order = order_response["data"]
        totals = calculate_order_total(order["items"])
        return format_response({
            "order_id": order_id,
            "formatted_total": format_currency(totals["total"], currency),
        })
    except (TypeError, ValueError, KeyError) as e:
        logger.error(f"Error formatting order total for {order_id}: {e}")
        return format_error_response(str(e), "VALIDATION_ERROR")
    except Exception as e:
        logger.error(f"Error formatting order total for {order_id}: {e}")
        return format_error_response(f"Internal error: {e}", "INTERNAL_ERROR")
