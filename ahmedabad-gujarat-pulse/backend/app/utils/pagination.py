from math import ceil


def build_pagination(items: list, total: int, page: int, page_size: int) -> dict:
    total_pages = ceil(total / page_size) if page_size > 0 and total > 0 else 1
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }
