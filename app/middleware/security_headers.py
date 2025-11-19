"""Security headers middleware."""

import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        """Add security headers to response."""
        response = await call_next(request)

        # Security headers
        security_headers = {
            # Prevent clickjacking
            "X-Frame-Options": "DENY",
            # Prevent MIME type sniffing
            "X-Content-Type-Options": "nosniff",
            # Enable XSS protection
            "X-XSS-Protection": "1; mode=block",
            # Referrer policy
            "Referrer-Policy": "strict-origin-when-cross-origin",
            # Content Security Policy
            # "Content-Security-Policy": (
            #     "default-src 'self'; "
            #     "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            #     "style-src 'self' 'unsafe-inline'; "
            #     "img-src 'self' data: https:; "
            #     "font-src 'self' data:; "
            #     "connect-src 'self'"
            # ),
            
            # NEW (allows Swagger UI CDN)
            "Content-Security-Policy": (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "img-src 'self' data: https:; "
                "font-src 'self' data: https://cdn.jsdelivr.net; "
                "connect-src 'self'"
            ),
            # Permissions policy (formerly Feature-Policy)
            "Permissions-Policy": (
                "geolocation=(), "
                "microphone=(), "
                "camera=(), "
                "payment=()"
            ),
            # Strict Transport Security (HTTPS only)
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        }

        # Add headers to response
        for header, value in security_headers.items():
            response.headers[header] = value

        # Remove server header (don't reveal server info)
        
        if "server" in response.headers:
            del response.headers["server"]
        # response.headers.pop("server", None)

        return response


class CORSSecurityMiddleware(BaseHTTPMiddleware):
    """Enhanced CORS handling with security checks."""

    def __init__(self, app: ASGIApp, allowed_origins: list):
        super().__init__(app)
        self.allowed_origins = allowed_origins

    async def dispatch(self, request: Request, call_next):
        """Handle CORS with security validation."""
        origin = request.headers.get("origin")

        # Check if origin is allowed
        if origin and origin not in self.allowed_origins and "*" not in self.allowed_origins:
            logger.warning(f"Blocked request from unauthorized origin: {origin}")
            # Continue but don't add CORS headers

        response = await call_next(request)
        return response


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """Validate and sanitize requests."""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        """Validate request before processing."""
        # Check for common attack patterns in headers
        suspicious_patterns = [
            "../",  # Path traversal
            "<script",  # XSS attempts
            "javascript:",  # XSS attempts
            "onerror=",  # XSS attempts
        ]

        # Check user agent
        user_agent = request.headers.get("user-agent", "").lower()

        for pattern in suspicious_patterns:
            if pattern in user_agent:
                logger.warning(
                    f"Suspicious pattern in user-agent: {user_agent[:100]}"
                )

        # Check for excessively large headers
        total_header_size = sum(
            len(key) + len(value)
            for key, value in request.headers.items()
        )

        if total_header_size > 8192:  # 8KB limit
            logger.warning(f"Excessively large headers: {total_header_size} bytes")

        response = await call_next(request)
        return response
