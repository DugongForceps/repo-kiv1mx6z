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


def get_user(user_id):
    logger.info(f"Fetching user with id: {user_id}")
    try:
        # Simulated database call
        user = {"id": user_id, "name": "John Doe", "email": "john@example.com"}
        if not user:
            return format_error_response("User not found", "NOT_FOUND")
        return format_response(user)
    except Exception as e:
        logger.error(f"Error fetching user {user_id}: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def create_user(data):
    logger.info("Creating new user")
    try:
        # Validate email
        valid, error = validate_email(data.get("email"))
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        # Validate phone
        if data.get("phone"):
            valid, error = validate_phone(data.get("phone"))
            if not valid:
                return format_error_response(error, "VALIDATION_ERROR")

        # Sanitize input
        name = data.get("name", "").strip()
        if len(name) < 2 or len(name) > 100:
            return format_error_response(
                "Name must be between 2 and 100 characters", "VALIDATION_ERROR"
            )

        user = {
            "id": "new-user-id",
            "name": name,
            "email": data["email"].lower().strip(),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return format_response(user, message="User created successfully")
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def list_users(page=1, page_size=20, search=None):
    logger.info(f"Listing users, page={page}, search={search}")
    try:
        # Simulated database call
        users = [
            {"id": "1", "name": "John Doe", "email": "john@example.com"},
            {"id": "2", "name": "Jane Smith", "email": "jane@example.com"},
        ]

        if search:
            search_lower = search.lower()
            users = [
                u
                for u in users
                if search_lower in u["name"].lower()
                or search_lower in u["email"].lower()
            ]

        result = paginate_results(users, page, page_size)
        return format_response(result)
    except Exception as e:
        logger.error(f"Error listing users: {str(e)}")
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
