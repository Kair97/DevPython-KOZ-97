from typing import Annotated

from fastapi import Depends, Query

from app.config import Settings, get_settings
from app.schemas import Pagination


def get_pagination(
    settings: Annotated[Settings, Depends(get_settings)],
    limit: int = Query(default=10, ge=1),
    offset: int = Query(default=0, ge=0),
) -> Pagination:
    if limit > settings.page_size_max:
        limit = settings.page_size_max
    return Pagination(limit=limit, offset=offset)
