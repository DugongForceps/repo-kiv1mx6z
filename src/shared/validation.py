import re


def validate_email(email):
    """Validate an email address format.

    Returns:
        tuple: (is_valid: bool, error_message: str | None)
    """
    if not email:
        return False, "Email is required"
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format"
    return True, None


def validate_phone(phone):
    """Validate a phone number format.

    Returns:
        tuple: (is_valid: bool, error_message: str | None)
    """
    if not phone:
        return False, "Phone number is required"
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    if not re.match(r'^\+?[0-9]{10,15}$', cleaned):
        return False, "Invalid phone number format"
    return True, None


def sanitize_string(value, min_length=1, max_length=255):
    """Sanitize and validate a string value.

    Returns:
        tuple: (cleaned_value: str | None, error_message: str | None)
    """
    if not value:
        return None, "Value is required"
    cleaned = value.strip()
    if len(cleaned) < min_length:
        return None, f"Value must be at least {min_length} characters"
    if len(cleaned) > max_length:
        return None, f"Value must be at most {max_length} characters"
    return cleaned, None
