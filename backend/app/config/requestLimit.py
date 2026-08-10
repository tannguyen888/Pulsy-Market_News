from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException

class RequestSizeLimit(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.headers.get("content-length"):
            if int(request.headers["content-length"]) > 10 * 1024 * 1024:
                raise HTTPException(413, "Too large")
        return await call_next(request)