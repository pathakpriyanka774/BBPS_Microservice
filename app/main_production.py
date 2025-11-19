"""
BBPS Payment Gateway Microservice - Production Ready
Main application with full security, monitoring, and caching
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import time

from app.core.settings import settings
from app.core.database import engine, Base
from app.core.cache import cache
from app.core.logging import setup_logging

# Middleware
from app.middleware.error_handler import error_handling_middleware
from app.middleware.logging_middleware import logging_middleware
from app.middleware.security_headers import (
    SecurityHeadersMiddleware,
    RequestValidationMiddleware,
)
from app.middleware.rate_limiter import limiter

# Import routers
from app.routers import billers, banks, admin, monitoring

# Setup logging first
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - startup and shutdown events."""
    # Startup
    logger.info("=" * 60)
    logger.info("Starting BBPS Payment Gateway Microservice")
    logger.info(f"Environment: {'DEBUG' if settings.DEBUG else 'PRODUCTION'}")
    logger.info(f"Version: 1.0.0")
    logger.info("=" * 60)

    # Initialize Redis cache
    logger.info("Connecting to Redis cache...")
    await cache.connect()

    # Create database tables (use Alembic in production)
    if settings.DEBUG:
        logger.warning("Creating database tables (DEBUG mode)...")
        Base.metadata.create_all(bind=engine)

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Shutting down BBPS Payment Gateway Microservice...")

    # Close Redis connection
    await cache.disconnect()

    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    BBPS (Bharat Bill Payment System) Payment Gateway API

    Secure microservice for bill payment processing with:
    - Multi-factor authentication
    - Rate limiting
    - Redis caching
    - PostgreSQL database
    - Comprehensive monitoring
    """,
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan,
)

# Add state for rate limiter
app.state.limiter = limiter

# Trust proxy headers (for nginx/load balancer)
if settings.TRUST_PROXY_HEADERS:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS.split(",") if settings.ALLOWED_HOSTS else ["*"],
    )

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS.split(","),
    allow_headers=settings.CORS_ALLOW_HEADERS.split(","),
    max_age=3600,  # Cache preflight requests for 1 hour
)

# Security middleware
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestValidationMiddleware)

# Custom middleware (order matters - first added is last executed)
app.middleware("http")(logging_middleware)
app.middleware("http")(error_handling_middleware)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time, 3))
    return response


# Include routers
app.include_router(monitoring.router, prefix="/api/v1")
app.include_router(billers.router, prefix="/api/v1")
app.include_router(banks.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "service": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running",
        "environment": "development" if settings.DEBUG else "production",
        "docs": "/docs" if settings.DEBUG else "disabled",
        "health": "/api/v1/monitoring/health",
        "metrics": "/api/v1/monitoring/metrics",
    }


@app.get("/health")
def health():
    """Quick health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
    }


# Exception handlers
@app.exception_handler(429)
async def rate_limit_handler(request: Request, exc):
    """Handle rate limit exceeded."""
    return JSONResponse(
        status_code=429,
        content={
            "success": False,
            "error": "Rate limit exceeded",
            "message": "Too many requests. Please try again later.",
        },
    )


if __name__ == "__main__":
    import uvicorn

    # Production configuration
    uvicorn.run(
        "app.main_production:app",
        host=settings.HOST,
        port=settings.PORT,
        workers=4 if not settings.DEBUG else 1,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True,
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
