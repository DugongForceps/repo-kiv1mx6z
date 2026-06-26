import logging
from datetime import datetime, timezone

from src.shared.pagination import paginate_results
from src.shared.response import format_error_response, format_response
from src.shared.validation import validate_email, validate_phone

logger = logging.getLogger(__name__)


def send_email_notification(to_email, subject, body):
    logger.info(f"Sending email notification to: {to_email}")
    try:
        valid, error = validate_email(to_email)
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

        subject = subject.strip()
        if len(subject) < 2 or len(subject) > 200:
            return format_error_response(
                "Subject must be between 2 and 200 characters", "VALIDATION_ERROR"
            )

        if not body or not body.strip():
            return format_error_response("Email body is required", "VALIDATION_ERROR")

        notification = {
            "id": "notif-1",
            "type": "email",
            "to": to_email.lower().strip(),
            "subject": subject,
            "body": body.strip(),
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
        return format_response(notification, message="Email sent successfully")
    except Exception as e:
        logger.error(f"Error sending email notification: {str(e)}")
        return format_error_response(f"Internal error: {str(e)}", "INTERNAL_ERROR")


def send_sms_notification(to_phone, message):
    logger.info(f"Sending SMS notification to: {to_phone}")
    try:
        valid, error = validate_phone(to_phone)
        if not valid:
            return format_error_response(error, "VALIDATION_ERROR")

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
