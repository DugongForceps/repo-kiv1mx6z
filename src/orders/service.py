import re
import logging
from datetime import datetime, timezone


logger = logging.getLogger(__name__)


def validate_email(email):
    if not email:
        return False, "Email is required"
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format"
    return True, None


def validate_phone(phone):
    if not phone:
        return False, "Phone number is required"
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    if not re.match(r'^\+?[0-9]{10,15}$', cleaned):
        return False, "Invalid phone number format"
    return True, None


def format_response(data, status="success", message=None):
    response = {
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }
    if message:
        response["message"] = message
    return response


def format_error_response(error_message, error_code=None):
    response = {
        "status": "error",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error": {
            "message": error_message,
        },
    }
    if error_code:
        response["error"]["code"] = error_code
    return response


def paginate_results(items, page=1, page_size=20):
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    paginated_items = items[start:end]
    return {
        "items": paginated_items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total,
            "total_pages": (total + page_size - 1) // page_size,
        },
    }


def calculate_order_total(items):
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
        # Simulated database call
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
        # Validate customer email
        valid, error = validate_email(data.get("customer_email"))
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        # Validate items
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
        # Simulated database call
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


def sanitize_string(value, min_length=1, max_length=255):
    if not value:
        return None, "Value is required"
    cleaned = value.strip()
    if len(cleaned) < min_length:
        return None, f"Value must be at least {min_length} characters"
    if len(cleaned) > max_length:
        return None, f"Value must be at most {max_length} characters"
    return cleaned, None


def format_currency(amount, currency="USD"):
    symbols = {"USD": "$", "EUR": "€", "GBP": "£"}
    symbol = symbols.get(currency, currency)
    return f"{symbol}{amount:.2f}"
