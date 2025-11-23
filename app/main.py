# """
# BBPS Payment Gateway - Fully Async Optimized with PostgreSQL
# Ultra-fast microservice with async operations and query optimization
# """

# import logging
# from contextlib import asynccontextmanager
# from fastapi import FastAPI, Request
# from fastapi.middleware.cors import CORSMiddleware
# import time

# from app.core.settings import settings
# from app.core.database import engine, Base, init_db, close_db
# from app.core.cache import cache
# from app.core.logging import setup_logging

# # Middleware
# from app.middleware.error_handler import error_handling_middleware
# from app.middleware.logging_middleware import logging_middleware
# from app.middleware.security_headers import SecurityHeadersMiddleware

# # Optimized async routers
# from app.routers import billers_optimized, banks_optimized, monitoring,admin

# # Setup logging
# setup_logging()
# logger = logging.getLogger(__name__)


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """Application lifespan - startup and shutdown with async operations."""
#     # Startup
#     logger.info("="  * 60)
#     logger.info("🚀 Starting BBPS Payment Gateway (Async PostgreSQL)")
#     logger.info(f"Environment: {'DEBUG' if settings.DEBUG else 'PRODUCTION'}")
#     logger.info(f"Database: PostgreSQL (async with asyncpg)")
#     logger.info("=" * 60)

#     # Initialize database
#     logger.info("Initializing PostgreSQL database...")
#     if settings.DEBUG:
#         await init_db()  # Create tables in development

#     # Connect to Redis cache
#     logger.info("Connecting to Redis cache...")
#     await cache.connect()

#     logger.info("✅ Application startup complete - Ready for requests!")

#     yield

#     # Shutdown
#     logger.info("Shutting down BBPS Payment Gateway...")

#     # Close Redis
#     await cache.disconnect()

#     # Close database connections
#     await close_db()

#     logger.info("👋 Application shutdown complete")


# # Create FastAPI application
# app = FastAPI(
#     title=settings.APP_NAME,
#     description="""
#     **BBPS Payment Gateway API - Async Optimized**

#     Ultra-fast microservice with:
#     - ⚡ Full async/await with PostgreSQL + asyncpg
#     - 🚀 Optimized queries with proper indexing
#     - 💾 Redis caching for fast responses
#     - 🔐 JWT authentication & rate limiting
#     - 📊 Comprehensive monitoring

#     **Performance Features:**
#     - Composite indexes for complex queries
#     - Query result caching
#     - Connection pooling (20 base, 40 overflow)
#     - Async operations throughout
#     - Optimized SQL queries
#     """,
#     version="2.0.0 - Async Optimized",
#     docs_url="/docs" ,
#     redoc_url="/redoc",
#     lifespan=lifespan,
# )

# # CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=settings.cors_origins_list,
#     allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
#     allow_methods=settings.CORS_ALLOW_METHODS.split(","),
#     allow_headers=settings.CORS_ALLOW_HEADERS.split(","),
#     max_age=3600,
# )

# # Security middleware
# app.add_middleware(SecurityHeadersMiddleware)

# # Custom middleware
# app.middleware("http")(logging_middleware)
# app.middleware("http")(error_handling_middleware)


# # Performance monitoring middleware
# @app.middleware("http")
# async def add_process_time_header(request: Request, call_next):
#     """Add processing time to response headers."""
#     start_time = time.time()
#     response = await call_next(request)
#     process_time = time.time() - start_time
#     response.headers["X-Process-Time"] = f"{process_time:.4f}"
#     response.headers["X-Database"] = "PostgreSQL-Async"
#     return response


# # Include optimized async routers
# app.include_router(monitoring.router, prefix="/api/v1")
# app.include_router(billers_optimized.router, prefix="/api/v1")
# app.include_router(banks_optimized.router, prefix="/api/v1")
# app.include_router(admin.router, prefix="/api/v1")


# @app.get("/")
# async def root():
#     """Root endpoint with API information."""
#     return {
#         "service": settings.APP_NAME,
#         "version": "2.0.0 - Async Optimized",
#         "database": "PostgreSQL (async with asyncpg)",
#         "cache": "Redis",
#         "status": "running",
#         "performance": {
#             "async": "Full async/await",
#             "connection_pool": "20 base + 40 overflow",
#             "caching": "Redis with TTL",
#             "indexing": "Composite indexes",
#         },
#         "endpoints": {
#             "health": "/health",
#             "docs": "/docs" if settings.DEBUG else "disabled",
#             "metrics": "/api/v1/monitoring/metrics",
#             "billers": "/api/v1/billers/",
#             "banks": "/api/v1/banks/",
#         },
#     }


# @app.get("/health")
# async def health():
#     """Quick health check endpoint."""
#     return {
#         "status": "healthy",
#         "database": "PostgreSQL (async)",
#         "cache": "Redis" if cache.enabled else "disabled",
#     }


# if __name__ == "__main__":
#     import uvicorn

#     uvicorn.run(
#         "app.main_async_optimized:app",
#         host=settings.HOST,
#         port=settings.PORT,
#         workers=4 if not settings.DEBUG else 1,
#         reload=settings.DEBUG,
#         log_level=settings.LOG_LEVEL.lower(),
#         access_log=True,
#         loop="uvloop",  # Use uvloop for better async performance
#     )



# ==============




"""
BBPS Payment Gateway - Fully Async Optimized with PostgreSQL
Ultra-fast microservice with async operations and query optimization
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import time

from app.core.settings import settings
from app.core.database import engine, Base, init_db, close_db
from app.core.cache import cache
from app.core.logging import setup_logging

# Middleware
from app.middleware.error_handler import error_handling_middleware
from app.middleware.logging_middleware import logging_middleware
from app.middleware.security_headers import SecurityHeadersMiddleware

# Optimized async routers
from app.routers import billers_optimized, banks_optimized, monitoring,billFetch,bbps_optimized, mdm_optimized,billPayment

# Async service cleanup
from app.services.bbps_api_service_async import close_http_client

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown with async operations."""
    # Startup
    logger.info("="  * 60)
    logger.info("🚀 Starting BBPS Payment Gateway (Async PostgreSQL)")
    logger.info(f"Environment: {'DEBUG' if settings.DEBUG else 'PRODUCTION'}")
    logger.info(f"Database: PostgreSQL (async with asyncpg)")
    logger.info("=" * 60)

    # Initialize database
    logger.info("Initializing PostgreSQL database...")
    if settings.DEBUG:
        await init_db()  # Create tables in development

    # Connect to Redis cache
    logger.info("Connecting to Redis cache...")
    await cache.connect()

    logger.info("✅ Application startup complete - Ready for requests!")

    yield

    # Shutdown
    logger.info("Shutting down BBPS Payment Gateway...")

    # Close HTTP client for BBPS API
    await close_http_client()

    # Close Redis
    await cache.disconnect()

    # Close database connections
    await close_db()

    logger.info("👋 Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    **BBPS Payment Gateway API - Async Optimized**

    Ultra-fast microservice with:
    - ⚡ Full async/await with PostgreSQL + asyncpg
    - 🚀 Optimized queries with proper indexing
    - 💾 Redis caching for fast responses
    - 🔐 JWT authentication & rate limiting
    - 📊 Comprehensive monitoring

    **Performance Features:**
    - Composite indexes for complex queries
    - Query result caching
    - Connection pooling (20 base, 40 overflow)
    - Async operations throughout
    - Optimized SQL queries
    """,
    version="2.0.0 - Async Optimized",
    docs_url="/docs" ,
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS.split(","),
    allow_headers=settings.CORS_ALLOW_HEADERS.split(","),
    max_age=3600,
)

# Security middleware
app.add_middleware(SecurityHeadersMiddleware)

# Custom middleware
app.middleware("http")(logging_middleware)
app.middleware("http")(error_handling_middleware)


# Performance monitoring middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f}"
    response.headers["X-Database"] = "PostgreSQL-Async"
    return response


# Include optimized async routers
app.include_router(monitoring.router, prefix="/api/v1")
app.include_router(billers_optimized.router, prefix="/api/v1")
app.include_router(banks_optimized.router, prefix="/api/v1")
app.include_router(bbps_optimized.router, prefix="/api/v1")
app.include_router(mdm_optimized.router, prefix="/api/v1")
app.include_router(billFetch.router, prefix="/api/v1")
app.include_router(billPayment.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": settings.APP_NAME,
        "version": "2.0.0 - Async Optimized",
        "database": "PostgreSQL (async with asyncpg)",
        "cache": "Redis",
        "status": "running",
        "performance": {
            "async": "Full async/await",
            "connection_pool": "20 base + 40 overflow",
            "caching": "Redis with TTL",
            "indexing": "Composite indexes",
        },
        "endpoints": {
            "health": "/health",
            "docs": "/docs" if settings.DEBUG else "disabled",
            "metrics": "/api/v1/monitoring/metrics",
            "billers": "/api/v1/billers/",
            "banks": "/api/v1/banks/",
            "bbps": "/api/v1/bbps/",
            "mdm": "/api/v1/mdm/",
            "bill_fetch": "/api/v1/billfetch/",
            "bill_payment": "/api/v1/billpayment/",
        },
    }


@app.get("/health")
async def health():
    """Quick health check endpoint."""
    return {
        "status": "healthy",
        "database": "PostgreSQL (async)",
        "cache": "Redis" if cache.enabled else "disabled",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main_async_optimized:app",
        host=settings.HOST,
        port=settings.PORT,
        workers=4 if not settings.DEBUG else 1,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True,
        loop="uvloop",  # Use uvloop for better async performance
    )
