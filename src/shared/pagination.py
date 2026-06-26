def paginate_results(items, page=1, page_size=20):
    """Paginate a list of items.

    Returns:
        dict: Paginated results with items and pagination metadata.

    Raises:
        ValueError: If page or page_size is not a positive integer.
        TypeError: If items is not a list.
    """
    if not isinstance(items, list):
        raise TypeError(f"Expected a list of items, got {type(items).__name__}")
    if not isinstance(page, int) or page < 1:
        raise ValueError(f"Page must be a positive integer, got {page!r}")
    if not isinstance(page_size, int) or page_size < 1:
        raise ValueError(f"Page size must be a positive integer, got {page_size!r}")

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
