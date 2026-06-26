from src.shared.response import format_error_response, format_response


class TestFormatResponse:
    def test_basic_response(self):
        result = format_response({"key": "value"})
        assert result["status"] == "success"
        assert result["data"] == {"key": "value"}
        assert "timestamp" in result
        assert "message" not in result

    def test_response_with_message(self):
        result = format_response({"id": 1}, message="Created")
        assert result["status"] == "success"
        assert result["data"] == {"id": 1}
        assert result["message"] == "Created"

    def test_response_with_custom_status(self):
        result = format_response([], status="partial")
        assert result["status"] == "partial"
        assert result["data"] == []

    def test_response_with_none_data(self):
        result = format_response(None)
        assert result["status"] == "success"
        assert result["data"] is None


class TestFormatErrorResponse:
    def test_basic_error(self):
        result = format_error_response("Something went wrong")
        assert result["status"] == "error"
        assert result["error"]["message"] == "Something went wrong"
        assert "timestamp" in result
        assert "code" not in result["error"]

    def test_error_with_code(self):
        result = format_error_response("Not found", "NOT_FOUND")
        assert result["status"] == "error"
        assert result["error"]["message"] == "Not found"
        assert result["error"]["code"] == "NOT_FOUND"

    def test_error_with_none_code(self):
        result = format_error_response("Error", None)
        assert result["status"] == "error"
        assert "code" not in result["error"]
