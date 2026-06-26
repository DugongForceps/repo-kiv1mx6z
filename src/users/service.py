import logging
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.response import format_error_response, format_response
from src.shared.validation import sanitize_string, validate_email, validate_phone

logger = logging.getLogger(__name__)


def get_user(user_id):
    logger.info(f"Fetching user with id: {user_id}")
    try:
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
        if not isinstance(data, dict):
            return format_error_response("Request data must be a JSON object", "VALIDATION_ERROR")

        valid, error = validate_email(data.get("email"))
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        if data.get("phone"):
            valid, error = validate_phone(data.get("phone"))
            if not valid:
                return format_error_response(error, "VALIDATION_ERROR")

        name, error = sanitize_string(data.get("name", ""), min_length=2, max_length=100)
        if error:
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
