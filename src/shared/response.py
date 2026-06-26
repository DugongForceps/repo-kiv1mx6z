from datetime import datetime, timezone


def format_response(data, status="success", message=None):
    """Format a successful API response.

    Returns:
        dict: Standardized response with status, timestamp, and data.
    """
    response = {
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }
    if message:
        response["message"] = message
    return response


def format_error_response(error_message, error_code=None):
    """Format an error API response.

    Returns:
        dict: Standardized error response with status, timestamp, and error details.
    """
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
