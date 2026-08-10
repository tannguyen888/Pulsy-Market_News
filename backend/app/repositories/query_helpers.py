"""Shared query helper utilities for entity repositories."""

from collections.abc import Mapping

from sqlalchemy.orm import Query


def apply_filters(query: Query, model: type, filters: Mapping | None) -> Query:
    if not filters:
        return query

    for key, value in filters.items():
        if not hasattr(model, key):
            continue
        query = query.filter(getattr(model, key) == value)
    return query


def apply_sort(query: Query, model: type, sort_by: str | None) -> Query:
    if not sort_by:
        return query

    is_desc = sort_by.startswith("-")
    field_name = sort_by[1:] if is_desc else sort_by
    if not hasattr(model, field_name):
        return query

    column = getattr(model, field_name)
    return query.order_by(column.desc() if is_desc else column.asc())
