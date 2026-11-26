# FastAPI app class
from fastapi import FastAPI

# CORS middleware controls which websites may call the API
from fastapi.middleware.cors import CORSMiddleware

# slowapi tools for rate limit errors
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

# routers
from app.api.v1.endpoints import health
from app.api.v1.router import api_router

# settings and limiter
from app.core.config import settings
from app.core.rate_limit import limiter

# create the application object; uvicorn looks for this variable named "app"
app = FastAPI(title=settings.app_name)

# attach the limiter so the decorators work
app.state.limiter = limiter
# return a clean 429 error when someone sends too many requests
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# allow only our frontend to call the API with cookies
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

# health routes at the root
app.include_router(health.router)
# all versioned API routes under /api/v1
app.include_router(api_router, prefix="/api/v1")