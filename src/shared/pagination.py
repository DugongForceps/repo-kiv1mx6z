def paginate_results(items, page=1, page_size=20):
    """Paginate a list of items.

    Returns:
        dict: Paginated results with items and pagination metadata.
    """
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
