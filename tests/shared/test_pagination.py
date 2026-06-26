import pytest

from src.shared.pagination import paginate_results


class TestPaginateResults:
    def test_basic_pagination(self):
        items = [1, 2, 3, 4, 5]
        result = paginate_results(items, page=1, page_size=2)
        assert result["items"] == [1, 2]
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["page_size"] == 2
        assert result["pagination"]["total_items"] == 5
        assert result["pagination"]["total_pages"] == 3

    def test_second_page(self):
        items = [1, 2, 3, 4, 5]
        result = paginate_results(items, page=2, page_size=2)
        assert result["items"] == [3, 4]

    def test_last_page_partial(self):
        items = [1, 2, 3, 4, 5]
        result = paginate_results(items, page=3, page_size=2)
        assert result["items"] == [5]

    def test_page_beyond_total(self):
        items = [1, 2, 3]
        result = paginate_results(items, page=5, page_size=2)
        assert result["items"] == []
        assert result["pagination"]["total_pages"] == 2

    def test_empty_list(self):
        result = paginate_results([], page=1, page_size=10)
        assert result["items"] == []
        assert result["pagination"]["total_items"] == 0
        assert result["pagination"]["total_pages"] == 0

    def test_default_page_size(self):
        items = list(range(25))
        result = paginate_results(items)
        assert len(result["items"]) == 20
        assert result["pagination"]["page_size"] == 20

    def test_single_item(self):
        result = paginate_results(["a"], page=1, page_size=10)
        assert result["items"] == ["a"]
        assert result["pagination"]["total_pages"] == 1

    def test_non_list_raises(self):
        with pytest.raises(TypeError, match="Expected a list"):
            paginate_results("not a list")

    def test_dict_raises(self):
        with pytest.raises(TypeError, match="Expected a list"):
            paginate_results({"a": 1})

    def test_zero_page_raises(self):
        with pytest.raises(ValueError, match="Page must be a positive integer"):
            paginate_results([], page=0)

    def test_negative_page_raises(self):
        with pytest.raises(ValueError, match="Page must be a positive integer"):
            paginate_results([], page=-1)

    def test_zero_page_size_raises(self):
        with pytest.raises(ValueError, match="Page size must be a positive integer"):
            paginate_results([], page=1, page_size=0)

    def test_float_page_raises(self):
        with pytest.raises(ValueError, match="Page must be a positive integer"):
            paginate_results([], page=1.5)

    def test_float_page_size_raises(self):
        with pytest.raises(ValueError, match="Page size must be a positive integer"):
            paginate_results([], page=1, page_size=2.5)
