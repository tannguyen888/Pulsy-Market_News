"""Response utility helpers."""

def success(data, status_code: int = 200) -> dict:
    return {
        "success": True,
        "status_code": status_code,
        "data": data,
    }


def error(message: str, status_code: int = 400) -> dict:
    return {
        "success": False,
        "status_code": status_code,
        "error": {
            "message": message,
        },
    }

