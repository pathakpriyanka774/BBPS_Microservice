from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from app.core.security import decode_access_token

# Use OAuth2 password flow for Swagger / OpenAPI integration
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


async def get_current_client(token: str = Depends(oauth2_scheme)):
    """Resolve the current client using OAuth2 token provided by the `Authorization: Bearer` header.

    Using `OAuth2PasswordBearer` enables the OpenAPI/Swagger UI `Authorize` button
    and associates a security scheme automatically.
    """
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return payload  # contains client_id, client_name
