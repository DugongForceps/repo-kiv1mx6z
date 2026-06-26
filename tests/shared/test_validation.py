from src.shared.validation import sanitize_string, validate_email, validate_phone


class TestValidateEmail:
    def test_valid_email(self):
        valid, error = validate_email("user@example.com")
        assert valid is True
        assert error is None

    def test_valid_email_with_plus(self):
        valid, error = validate_email("user+tag@example.com")
        assert valid is True
        assert error is None

    def test_valid_email_with_dots(self):
        valid, error = validate_email("first.last@example.co.uk")
        assert valid is True
        assert error is None

    def test_empty_email(self):
        valid, error = validate_email("")
        assert valid is False
        assert error == "Email is required"

    def test_none_email(self):
        valid, error = validate_email(None)
        assert valid is False
        assert error == "Email is required"

    def test_missing_at_sign(self):
        valid, error = validate_email("userexample.com")
        assert valid is False
        assert error == "Invalid email format"

    def test_missing_domain(self):
        valid, error = validate_email("user@")
        assert valid is False
        assert error == "Invalid email format"

    def test_missing_tld(self):
        valid, error = validate_email("user@example")
        assert valid is False
        assert error == "Invalid email format"

    def test_single_char_tld(self):
        valid, error = validate_email("user@example.c")
        assert valid is False
        assert error == "Invalid email format"


class TestValidatePhone:
    def test_valid_phone_with_country_code(self):
        valid, error = validate_phone("+1234567890")
        assert valid is True
        assert error is None

    def test_valid_phone_without_plus(self):
        valid, error = validate_phone("1234567890")
        assert valid is True
        assert error is None

    def test_valid_phone_with_dashes(self):
        valid, error = validate_phone("123-456-7890")
        assert valid is True
        assert error is None

    def test_valid_phone_with_spaces(self):
        valid, error = validate_phone("+1 234 567 8901")
        assert valid is True
        assert error is None

    def test_valid_phone_with_parens(self):
        valid, error = validate_phone("(123) 456-7890")
        assert valid is True
        assert error is None

    def test_empty_phone(self):
        valid, error = validate_phone("")
        assert valid is False
        assert error == "Phone number is required"

    def test_none_phone(self):
        valid, error = validate_phone(None)
        assert valid is False
        assert error == "Phone number is required"

    def test_too_short_phone(self):
        valid, error = validate_phone("12345")
        assert valid is False
        assert error == "Invalid phone number format"

    def test_phone_with_letters(self):
        valid, error = validate_phone("+1234abc890")
        assert valid is False
        assert error == "Invalid phone number format"


class TestSanitizeString:
    def test_valid_string(self):
        cleaned, error = sanitize_string("hello")
        assert cleaned == "hello"
        assert error is None

    def test_strips_whitespace(self):
        cleaned, error = sanitize_string("  hello  ")
        assert cleaned == "hello"
        assert error is None

    def test_empty_string(self):
        cleaned, error = sanitize_string("")
        assert cleaned is None
        assert error == "Value is required"

    def test_none_value(self):
        cleaned, error = sanitize_string(None)
        assert cleaned is None
        assert error == "Value is required"

    def test_too_short(self):
        cleaned, error = sanitize_string("a", min_length=2)
        assert cleaned is None
        assert error == "Value must be at least 2 characters"

    def test_too_long(self):
        cleaned, error = sanitize_string("abcde", max_length=3)
        assert cleaned is None
        assert error == "Value must be at most 3 characters"

    def test_exact_min_length(self):
        cleaned, error = sanitize_string("ab", min_length=2)
        assert cleaned == "ab"
        assert error is None

    def test_exact_max_length(self):
        cleaned, error = sanitize_string("abc", max_length=3)
        assert cleaned == "abc"
        assert error is None

    def test_whitespace_only_below_min(self):
        cleaned, error = sanitize_string("   ", min_length=1)
        assert cleaned is None
        assert error == "Value must be at least 1 characters"
