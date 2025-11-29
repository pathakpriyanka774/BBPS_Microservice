from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from app.auth.provider_auth import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


async def verify_client(token: str = Depends(oauth2_scheme)):
    """Verify a provider/client token using the project's JWT provider.

    This function is compatible with Swagger/OAuth2 password flow and will be
    automatically wired into the OpenAPI scheme if used as a dependency.
    """
    try:
        decoded = decode_access_token(token)
        return decoded  # contains client_id and client_name
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
