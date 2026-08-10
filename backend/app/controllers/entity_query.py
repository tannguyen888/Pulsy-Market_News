"""Controller helpers for Base44-like query params."""

import json

from fastapi import HTTPException, status


def parse_q(q: str | None) -> dict | None:
    if not q:
        return None
    try:
        parsed = json.loads(q)
        if parsed is None:
            return None
        if not isinstance(parsed, dict):
            raise ValueError("q must be a JSON object")
        return parsed
    except (json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid q query parameter: {exc}",
        ) from exc
