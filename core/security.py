from datetime import datetime, timedelta
from passlib.context import CryptContext
from uuid import UUID
from core.settings import settings
from models.models import UserRole
from jose import jwt, JWTError
from fastapi import HTTPException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(user_id: UUID, role: UserRole):
    payload = {"sub": str(user_id), "role": role, "exp": datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)}
    return jwt.encode(payload, settings.JWT_SECRET,algorithm=settings.JWT_ALGORITHM)

def decode_token(token: str):
    try:
        decoded_token = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return UUID(decoded_token["sub"]), UserRole(decoded_token["role"])
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")