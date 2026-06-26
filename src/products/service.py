import logging
from datetime import datetime, timezone

from src.shared.formatting import format_currency
from src.shared.pagination import paginate_results
from src.shared.response import format_error_response, format_response
from src.shared.validation import sanitize_string

logger = logging.getLogger(__name__)

VALID_CATEGORIES = ["electronics", "clothing", "food", "books", "other"]


def get_product(product_id):
    logger.info(f"Fetching product with id: {product_id}")
    try:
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
        if not isinstance(data, dict):
            return format_error_response("Request data must be a JSON object", "VALIDATION_ERROR")

        name, error = sanitize_string(data.get("name", ""), min_length=2, max_length=100)
        if error:
            return format_error_response(
                "Name must be between 2 and 100 characters", "VALIDATION_ERROR"
            )

        price = data.get("price", 0)
        if price <= 0:
            return format_error_response("Price must be positive", "VALIDATION_ERROR")

        category = data.get("category", "").lower().strip()
        if category not in VALID_CATEGORIES:
            return format_error_response(
                f"Category must be one of: {', '.join(VALID_CATEGORIES)}",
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


def get_product_price_formatted(product_id, currency="USD"):
    try:
        product_response = get_product(product_id)
        if product_response["status"] == "error":
            return product_response
        product = product_response["data"]
        return format_response({
            "product_id": product_id,
            "formatted_price": format_currency(product["price"], currency),
        })
    except (TypeError, ValueError) as e:
        logger.error(f"Error formatting product price for {product_id}: {e}")
        return format_error_response(str(e), "VALIDATION_ERROR")
    except Exception as e:
        logger.error(f"Error formatting product price for {product_id}: {e}")
        return format_error_response(f"Internal error: {e}", "INTERNAL_ERROR")
