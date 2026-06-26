from src.products.service import (
    VALID_CATEGORIES,
    create_product,
    get_product,
    get_product_price_formatted,
    list_products,
)


class TestGetProduct:
    def test_returns_product(self):
        result = get_product("prod-1")
        assert result["status"] == "success"
        assert result["data"]["id"] == "prod-1"
        assert result["data"]["name"] == "Widget"

    def test_response_has_timestamp(self):
        result = get_product("prod-1")
        assert "timestamp" in result


class TestCreateProduct:
    def test_create_valid_product(self):
        data = {"name": "New Widget", "price": 19.99, "category": "electronics"}
        result = create_product(data)
        assert result["status"] == "success"
        assert result["data"]["name"] == "New Widget"
        assert result["data"]["price"] == 19.99
        assert result["data"]["category"] == "electronics"
        assert result["message"] == "Product created successfully"
        assert "created_at" in result["data"]

    def test_name_too_short(self):
        data = {"name": "A", "price": 10.00, "category": "electronics"}
        result = create_product(data)
        assert result["status"] == "error"
        assert "Name must be between 2 and 100 characters" in result["error"]["message"]

    def test_empty_name(self):
        data = {"name": "", "price": 10.00, "category": "electronics"}
        result = create_product(data)
        assert result["status"] == "error"

    def test_zero_price(self):
        data = {"name": "Widget", "price": 0, "category": "electronics"}
        result = create_product(data)
        assert result["status"] == "error"
        assert "Price must be positive" in result["error"]["message"]

    def test_negative_price(self):
        data = {"name": "Widget", "price": -5.00, "category": "electronics"}
        result = create_product(data)
        assert result["status"] == "error"

    def test_invalid_category(self):
        data = {"name": "Widget", "price": 10.00, "category": "invalid"}
        result = create_product(data)
        assert result["status"] == "error"
        assert "Category must be one of" in result["error"]["message"]

    def test_category_case_insensitive(self):
        data = {"name": "Widget", "price": 10.00, "category": "ELECTRONICS"}
        result = create_product(data)
        assert result["status"] == "success"
        assert result["data"]["category"] == "electronics"

    def test_non_dict_data(self):
        result = create_product("not a dict")
        assert result["status"] == "error"
        assert result["error"]["code"] == "VALIDATION_ERROR"

    def test_all_valid_categories(self):
        for category in VALID_CATEGORIES:
            data = {"name": "Widget", "price": 10.00, "category": category}
            result = create_product(data)
            assert result["status"] == "success", f"Category {category} should be valid"


class TestListProducts:
    def test_list_all_products(self):
        result = list_products()
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 3

    def test_filter_by_category(self):
        result = list_products(category="electronics")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 2

    def test_filter_by_min_price(self):
        result = list_products(min_price=25.00)
        assert result["status"] == "success"
        assert all(p["price"] >= 25.00 for p in result["data"]["items"])

    def test_filter_by_max_price(self):
        result = list_products(max_price=25.00)
        assert result["status"] == "success"
        assert all(p["price"] <= 25.00 for p in result["data"]["items"])

    def test_filter_by_price_range(self):
        result = list_products(min_price=20.00, max_price=40.00)
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 1
        assert result["data"]["items"][0]["name"] == "Widget"

    def test_filter_no_match(self):
        result = list_products(category="food")
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 0

    def test_pagination(self):
        result = list_products(page=1, page_size=2)
        assert result["status"] == "success"
        assert len(result["data"]["items"]) == 2
        assert result["data"]["pagination"]["total_pages"] == 2


class TestGetProductPriceFormatted:
    def test_default_currency(self):
        result = get_product_price_formatted("prod-1")
        assert result["status"] == "success"
        assert result["data"]["formatted_price"] == "$29.99"

    def test_eur_currency(self):
        result = get_product_price_formatted("prod-1", currency="EUR")
        assert result["status"] == "success"
        assert result["data"]["formatted_price"] == "\u20ac29.99"

    def test_gbp_currency(self):
        result = get_product_price_formatted("prod-1", currency="GBP")
        assert result["status"] == "success"
        assert result["data"]["formatted_price"] == "\u00a329.99"
