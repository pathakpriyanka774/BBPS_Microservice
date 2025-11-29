# """Security utilities for authentication and authorization."""

# import logging
# from datetime import datetime, timedelta
# from typing import Optional
# from jose import JWTError, jwt
# from passlib.context import CryptContext
# from fastapi import Depends, HTTPException, status
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from app.core.settings import settings

# logger = logging.getLogger(__name__)

# # Password hashing
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# # JWT Bearer token
# security = HTTPBearer()


# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     """Verify a password against its hash."""
#     return pwd_context.verify(plain_password, hashed_password)


# def get_password_hash(password: str) -> str:
#     """Hash a password."""
#     return pwd_context.hash(password)


# def create_access_token(
#     data: dict,
#     expires_delta: Optional[timedelta] = None,
# ) -> str:
#     """
#     Create JWT access token.

#     Args:
#         data: Payload data to encode
#         expires_delta: Token expiration time

#     Returns:
#         Encoded JWT token
#     """
#     to_encode = data.copy()

#     if expires_delta:
#         expire = datetime.utcnow() + expires_delta
#     else:
#         expire = datetime.utcnow() + timedelta(
#             minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
#         )

#     to_encode.update({"exp": expire, "iat": datetime.utcnow()})

#     encoded_jwt = jwt.encode(
#         to_encode,
#         settings.SECRET_KEY,
#         algorithm=settings.ALGORITHM,
#     )

#     return encoded_jwt


# def decode_access_token(token: str) -> dict:
#     """
#     Decode and validate JWT token.

#     Args:
#         token: JWT token to decode

#     Returns:
#         Decoded token payload

#     Raises:
#         HTTPException: If token is invalid or expired
#     """
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )

#     try:
#         payload = jwt.decode(
#             token,
#             settings.SECRET_KEY,
#             algorithms=[settings.ALGORITHM],
#         )
#         return payload
#     except JWTError as e:
#         logger.warning(f"JWT decode error: {e}")
#         raise credentials_exception


# async def get_current_user(
#     credentials: HTTPAuthorizationCredentials = Depends(security),
# ) -> dict:
#     """
#     Get current authenticated user from JWT token.

#     Args:
#         credentials: HTTP Bearer credentials

#     Returns:
#         User data from token payload

#     Raises:
#         HTTPException: If authentication fails
#     """
#     token = credentials.credentials
#     payload = decode_access_token(token)

#     user_id = payload.get("sub")
#     if user_id is None:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid authentication credentials",
#         )

#     return payload


# async def get_current_active_user(
#     current_user: dict = Depends(get_current_user),
# ) -> dict:
#     """
#     Get current active user (additional checks can be added here).

#     Args:
#         current_user: Current user from token

#     Returns:
#         Current user data

#     Raises:
#         HTTPException: If user is inactive
#     """
#     # Add additional checks here (e.g., user active status from database)
#     if current_user.get("disabled"):
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Inactive user",
#         )

#     return current_user


# def require_role(required_role: str):
#     """
#     Dependency to require specific role.

#     Args:
#         required_role: Required role name

#     Returns:
#         Dependency function

#     Example:
#         @router.get("/admin", dependencies=[Depends(require_role("admin"))])
#     """

#     async def role_checker(current_user: dict = Depends(get_current_user)):
#         user_role = current_user.get("role")
#         if user_role != required_role:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail=f"Role '{required_role}' required",
#             )
#         return current_user

#     return role_checker


# class APIKeyAuth:
#     """API Key authentication for service-to-service communication."""

#     def __init__(self, api_key_header: str = "X-API-Key"):
#         self.api_key_header = api_key_header

#     async def __call__(self, api_key: str = Depends(lambda: None)) -> bool:
#         """Validate API key from header."""
#         # Implement API key validation logic
#         # This is a placeholder - implement based on your requirements
#         if not api_key:
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail="API key required",
#             )

#         # Validate against stored API keys (database, environment, etc.)
#         # For now, simple check against env var
#         valid_api_keys = settings.BBPS_API_KEY.split(",") if settings.BBPS_API_KEY else []

#         if api_key not in valid_api_keys:
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail="Invalid API key",
#             )

#         return True




from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_SECRET = "edhfgjklk;jlhiyufhhghgvjhgvmhkjgkhghjgmmv"  # change later
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str):
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
