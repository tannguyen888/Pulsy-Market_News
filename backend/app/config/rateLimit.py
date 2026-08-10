from slowapi import limiter
from slowapi.util import get_remote_address

limiter = limiter.Limiter(key_func=get_remote_address, default_limits=["100 per hour"])

def setup_rate_limit(app):
    app.state.limiter = limiter
    app.add_exception_handler(limiter.RateLimitExceeded, lambda request, exc: {"detail": "Rate limit exceeded."})