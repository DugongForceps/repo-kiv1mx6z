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


def get_product(product_id):
    logger.info(f"Fetching product with id: {product_id}")
    try:
        # Simulated database call
        product = {
            "id": product_id,
            "name": "Widget",
            "price": 29.99,
            "category": "electronics",
        }
        if not product:
            return format_error_response("Product not found", "NOT_FOUND")
        return format_response(product)
    except Exception as e:
        logger.error(f"Error fetching product {product_id}: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def create_product(data):
    logger.info("Creating new product")
    try:
        # Validate name
        name = data.get("name", "").strip()
        if len(name) < 2 or len(name) > 100:
            return format_error_response(
                "Name must be between 2 and 100 characters", "VALIDATION_ERROR"
            )

        # Validate price
        price = data.get("price", 0)
        if price <= 0:
            return format_error_response("Price must be positive", "VALIDATION_ERROR")

        # Validate category
        valid_categories = ["electronics", "clothing", "food", "books", "other"]
        category = data.get("category", "").lower().strip()
        if category not in valid_categories:
            return format_error_response(
                f"Category must be one of: {', '.join(valid_categories)}",
                "VALIDATION_ERROR",
            )

        product = {
            "id": "new-product-id",
            "name": name,
            "price": price,
            "category": category,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return format_response(product, message="Product created successfully")
    except Exception as e:
        logger.error(f"Error creating product: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def list_products(page=1, page_size=20, category=None, min_price=None, max_price=None):
    logger.info(f"Listing products, page={page}, category={category}")
    try:
        # Simulated database call
        products = [
            {"id": "1", "name": "Widget", "price": 29.99, "category": "electronics"},
            {"id": "2", "name": "Gadget", "price": 49.99, "category": "electronics"},
            {"id": "3", "name": "T-Shirt", "price": 19.99, "category": "clothing"},
        ]

        if category:
            products = [p for p in products if p["category"] == category]
        if min_price is not None:
            products = [p for p in products if p["price"] >= min_price]
        if max_price is not None:
            products = [p for p in products if p["price"] <= max_price]

        result = paginate_results(products, page, page_size)
        return format_response(result)
    except Exception as e:
        logger.error(f"Error listing products: {str(e)}")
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
