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


def send_email_notification(to_email, subject, body):
    logger.info(f"Sending email notification to: {to_email}")
    try:
        # Validate recipient email
        valid, error = validate_email(to_email)
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        # Sanitize subject
        subject = subject.strip()
        if len(subject) < 2 or len(subject) > 200:
            return format_error_response(
                "Subject must be between 2 and 200 characters", "VALIDATION_ERROR"
            )

        notification = {
            "id": "notif-1",
            "type": "email",
            "to": to_email.lower().strip(),
            "subject": subject,
            "body": body,
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
        return format_response(notification, message="Email sent successfully")
    except Exception as e:
        logger.error(f"Error sending email notification: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def send_sms_notification(to_phone, message):
    logger.info(f"Sending SMS notification to: {to_phone}")
    try:
        # Validate recipient phone
        valid, error = validate_phone(to_phone)
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        # Validate message length
        if not message or len(message.strip()) < 1:
            return format_error_response("Message is required", "VALIDATION_ERROR")
        if len(message) > 160:
            return format_error_response(
                "SMS message must be at most 160 characters", "VALIDATION_ERROR"
            )

        notification = {
            "id": "notif-2",
            "type": "sms",
            "to": to_phone,
            "message": message.strip(),
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
        return format_response(notification, message="SMS sent successfully")
    except Exception as e:
        logger.error(f"Error sending SMS notification: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def list_notifications(page=1, page_size=20, notification_type=None):
    logger.info(f"Listing notifications, page={page}, type={notification_type}")
    try:
        # Simulated database call
        notifications = [
            {"id": "1", "type": "email", "to": "user@example.com", "status": "sent"},
            {"id": "2", "type": "sms", "to": "+1234567890", "status": "sent"},
            {"id": "3", "type": "email", "to": "admin@example.com", "status": "failed"},
        ]

        if notification_type:
            notifications = [
                n for n in notifications if n["type"] == notification_type
            ]

        result = paginate_results(notifications, page, page_size)
        return format_response(result)
    except Exception as e:
        logger.error(f"Error listing notifications: {str(e)}")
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
