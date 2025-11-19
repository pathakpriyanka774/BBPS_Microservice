"""Error handling middleware for BBPS microservice."""

import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.exceptions import BBPSException

logger = logging.getLogger(__name__)


async def error_handling_middleware(request: Request, call_next):
    """
    Global error handling middleware.
    Catches and formats errors consistently across the application.
    """
    try:
        response = await call_next(request)
        return response

    except BBPSException as exc:
        # Custom BBPS exceptions
        logger.error(
            f"BBPS Exception: {exc.message}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "details": exc.details,
            },
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": exc.message,
                "details": exc.details,
            },
        )

    except RequestValidationError as exc:
        # Pydantic validation errors
        logger.warning(
            f"Validation error: {exc}",
            extra={"path": request.url.path, "method": request.method},
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "error": "Validation error",
                "details": exc.errors(),
            },
        )

    except SQLAlchemyError as exc:
        # Database errors
        logger.error(
            f"Database error: {exc}",
            extra={"path": request.url.path, "method": request.method},
            exc_info=True,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Database error occurred",
                "message": "Please try again later",
            },
        )

    except Exception as exc:
        # Catch-all for unexpected errors
        logger.error(
            f"Unexpected error: {exc}",
            extra={"path": request.url.path, "method": request.method},
            exc_info=True,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Internal server error",
                "message": "Something went wrong. Please try again later.",
            },
        )
