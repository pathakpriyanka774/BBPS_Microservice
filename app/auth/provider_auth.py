from passlib.context import CryptContext
from datetime import datetime, timedelta
import jwt

# CHANGE THIS SECRET IN PRODUCTION
JWT_SECRET = "edhfgjklkjlhiyufhhghgvjhgvmhkjgkhghjgmmv"
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 720

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)

def create_access_token(data: dict, expires_minutes: int = JWT_EXPIRE_MINUTES):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
