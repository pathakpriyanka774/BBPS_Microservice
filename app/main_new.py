"""
BBPS Payment Gateway Microservice
Main application entry point
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.settings import settings
from app.core.database import engine, Base
from app.core.logging import setup_logging
from app.middleware.error_handler import error_handling_middleware
from app.middleware.logging_middleware import logging_middleware

# Import routers
from app.routers import billers, banks, admin

# Setup logging first
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting BBPS Payment Gateway Microservice")
    logger.info(f"Environment: {'DEBUG' if settings.DEBUG else 'PRODUCTION'}")

    # Create database tables (optional - better to use Alembic migrations)
    # Base.metadata.create_all(bind=engine)

    yield

    # Shutdown
    logger.info("Shutting down BBPS Payment Gateway Microservice")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="BBPS (Bharat Bill Payment System) Payment Gateway API",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,  # Disable docs in production
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS.split(","),
    allow_headers=settings.CORS_ALLOW_HEADERS.split(","),
)

# Add middleware (order matters - first added is last executed)
app.middleware("http")(logging_middleware)
app.middleware("http")(error_handling_middleware)


# Include routers
app.include_router(billers.router, prefix="/api/v1")
app.include_router(banks.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "service": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs" if settings.DEBUG else "disabled",
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
