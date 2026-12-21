from math import ceil
from typing import Generic, List, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated list envelope."""

    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


def build_pagination(items: list, total: int, page: int, page_size: int) -> dict:
    """Construct pagination metadata dictionary."""
    total_pages = ceil(total / page_size) if page_size > 0 and total > 0 else 1
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }
