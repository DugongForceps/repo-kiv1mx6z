from src.notifications.service import (
    list_notifications,
    send_email_notification,
    send_sms_notification,
)


class TestSendEmailNotification:
    def test_valid_email(self):
        result = send_email_notification("user@example.com", "Hello", "Body text")
        assert result["status"] == "success"
        assert result["data"]["type"] == "email"
        assert result["data"]["to"] == "user@example.com"
        assert result["data"]["subject"] == "Hello"
        assert result["data"]["body"] == "Body text"
        assert result["message"] == "Email sent successfully"
        assert "sent_at" in result["data"]

    def test_invalid_email(self):
        result = send_email_notification("bad-email", "Hello", "Body text")
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_empty_email(self):
        result = send_email_notification("", "Hello", "Body text")
        assert result["status"] == "error"

    def test_subject_too_short(self):
        result = send_email_notification("user@example.com", "H", "Body text")
        assert result["status"] == "error"
        assert "Subject must be between 2 and 200 characters" in result["error"]["message"]

    def test_subject_too_long(self):
        long_subject = "A" * 201
        result = send_email_notification("user@example.com", long_subject, "Body text")
        assert result["status"] == "error"
        assert "Subject must be between 2 and 200 characters" in result["error"]["message"]

    def test_subject_exact_min(self):
        result = send_email_notification("user@example.com", "Hi", "Body text")
        assert result["status"] == "success"

    def test_subject_exact_max(self):
        subject = "A" * 200
        result = send_email_notification("user@example.com", subject, "Body text")
        assert result["status"] == "success"

    def test_empty_body(self):
        result = send_email_notification("user@example.com", "Hello", "")
        assert result["status"] == "error"
        assert "Email body is required" in result["error"]["message"]

    def test_whitespace_only_body(self):
        result = send_email_notification("user@example.com", "Hello", "   ")
        assert result["status"] == "error"
        assert "Email body is required" in result["error"]["message"]

    def test_none_body(self):
        result = send_email_notification("user@example.com", "Hello", None)
        assert result["status"] == "error"

    def test_email_normalized(self):
        result = send_email_notification("USER@EXAMPLE.COM", "Hello", "Body")
        assert result["status"] == "success"
        assert result["data"]["to"] == "user@example.com"

    def test_email_with_spaces_rejected(self):
        result = send_email_notification("  user@example.com  ", "Hello", "Body")
        assert result["status"] == "error"

    def test_body_stripped(self):
        result = send_email_notification("user@example.com", "Hello", "  body  ")
        assert result["status"] == "success"
        assert result["data"]["body"] == "body"

    def test_subject_stripped(self):
        result = send_email_notification("user@example.com", "  Hello  ", "Body")
        assert result["status"] == "success"
        assert result["data"]["subject"] == "Hello"


class TestSendSmsNotification:
    def test_valid_sms(self):
        result = send_sms_notification("+1234567890", "Hello there!")
        assert result["status"] == "success"
        assert result["data"]["type"] == "sms"
        assert result["data"]["to"] == "+1234567890"
        assert result["data"]["message"] == "Hello there!"
        assert result["message"] == "SMS sent successfully"

    def test_invalid_phone(self):
        result = send_sms_notification("bad-phone", "Hello")
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_empty_phone(self):
        result = send_sms_notification("", "Hello")
        assert result["status"] == "error"

    def test_empty_message(self):
        result = send_sms_notification("+1234567890", "")
        assert result["status"] == "error"
        assert "Message is required" in result["error"]["message"]

    def test_none_message(self):
        result = send_sms_notification("+1234567890", None)
        assert result["status"] == "error"

    def test_message_too_long(self):
        long_msg = "A" * 161
        result = send_sms_notification("+1234567890", long_msg)
        assert result["status"] == "error"
        assert "at most 160 characters" in result["error"]["message"]

    def test_message_exact_max(self):
        msg = "A" * 160
        result = send_sms_notification("+1234567890", msg)
        assert result["status"] == "success"

    def test_message_stripped(self):
        result = send_sms_notification("+1234567890", "  Hello  ")
        assert result["status"] == "success"
        assert result["data"]["message"] == "Hello"


class TestListNotifications:
    def test_list_all(self):
        result = list_notifications()
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 3

    def test_filter_email(self):
        result = list_notifications(notification_type="email")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 2
        assert all(n["type"] == "email" for n in result["data"]["items"])

    def test_filter_sms(self):
        result = list_notifications(notification_type="sms")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
        assert result["data"]["items"][0]["type"] == "sms"

    def test_filter_no_match(self):
        result = list_notifications(notification_type="push")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 0

    def test_pagination(self):
        result = list_notifications(page=1, page_size=2)
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 2
        assert result["data"]["pagination"]["total_items"] == 3
        assert result["data"]["pagination"]["total_pages"] == 2
