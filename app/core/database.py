"""Optimized async PostgreSQL database configuration."""

import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    AsyncEngine,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import NullPool, QueuePool
from app.core.settings import settings
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)


safe_password = quote_plus(settings.DB_PASSWORD)
# Construct PostgreSQL async URL
SQLALCHEMY_DATABASE_URL = (
    f"postgresql+asyncpg://{settings.DB_USERNAME}:{safe_password}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
)




# Create async engine with optimizations
engine: AsyncEngine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=settings.DEBUG,  # Log SQL in debug mode
    future=True,  # Use SQLAlchemy 2.0 style
    pool_pre_ping=True,  # Verify connections before using
    pool_size=20,  # Increased pool size for better concurrency
    max_overflow=40,  # Allow burst traffic
    pool_recycle=3600,  # Recycle connections after 1 hour
    pool_timeout=30,  # Wait up to 30s for a connection
    connect_args={
        "statement_cache_size": 0,  # Disable prepared statements for better performance
        "server_settings": {
            "application_name": "bbps_microservice",
            "jit": "off",  # Disable JIT for faster simple queries
        },
    },
    # Use QueuePool for production
    # poolclass=QueuePool if not settings.DEBUG else NullPool,
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Don't expire objects after commit
    autocommit=False,
    autoflush=False,
)

# Base class for models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Async database session dependency.

    Yields:
        AsyncSession: Database session

    Example:
        @router.get("/items/")
        async def get_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database - create all tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created successfully")


async def close_db():
    """Close database connections."""
    await engine.dispose()
    logger.info("Database connections closed")
