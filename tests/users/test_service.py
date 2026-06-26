from src.users.service import create_user, get_user, list_users


class TestGetUser:
    def test_returns_user(self):
        result = get_user("user-1")
        assert result["status"] == "success"
        assert result["data"]["id"] == "user-1"
        assert result["data"]["name"] == "John Doe"

    def test_response_has_timestamp(self):
        result = get_user("user-1")
        assert "timestamp" in result


class TestCreateUser:
    def test_create_valid_user(self):
        data = {"name": "Alice", "email": "alice@example.com"}
        result = create_user(data)
        assert result["status"] == "success"
        assert result["data"]["name"] == "Alice"
        assert result["data"]["email"] == "alice@example.com"
        assert result["message"] == "User created successfully"
        assert "created_at" in result["data"]

    def test_create_user_with_phone(self):
        data = {"name": "Bob", "email": "bob@example.com", "phone": "+1234567890"}
        result = create_user(data)
        assert result["status"] == "success"

    def test_invalid_email(self):
        data = {"name": "Alice", "email": "not-an-email"}
        result = create_user(data)
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_missing_email(self):
        data = {"name": "Alice"}
        result = create_user(data)
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_invalid_phone(self):
        data = {"name": "Alice", "email": "alice@example.com", "phone": "bad"}
        result = create_user(data)
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_name_too_short(self):
        data = {"name": "A", "email": "alice@example.com"}
        result = create_user(data)
        assert result["status"] == "error"
        assert "Name must be between 2 and 100 characters" in result["error"]["message"]

    def test_empty_name(self):
        data = {"name": "", "email": "alice@example.com"}
        result = create_user(data)
        assert result["status"] == "error"

    def test_non_dict_data(self):
        result = create_user("not a dict")
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_email_normalized(self):
        data = {"name": "Alice", "email": "ALICE@Example.COM"}
        result = create_user(data)
        assert result["status"] == "success"
        assert result["data"]["email"] == "alice@example.com"

    def test_email_with_spaces_rejected(self):
        data = {"name": "Alice", "email": "  alice@example.com  "}
        result = create_user(data)
        assert result["status"] == "error"


class TestListUsers:
    def test_list_all_users(self):
        result = list_users()
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 2

    def test_list_with_search(self):
        result = list_users(search="john")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
        assert result["data"]["items"][0]["name"] == "John Doe"

    def test_search_by_email(self):
        result = list_users(search="jane@example.com")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1

    def test_search_no_match(self):
        result = list_users(search="nonexistent")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 0

    def test_pagination(self):
        result = list_users(page=1, page_size=1)
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
        assert result["data"]["pagination"]["total_items"] == 2
        assert result["data"]["pagination"]["total_pages"] == 2

    def test_search_case_insensitive(self):
        result = list_users(search="JOHN")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
