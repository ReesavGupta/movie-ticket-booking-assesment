from fastapi import Depends, HTTPException, status
from core.security import decode_token
from jose import JWTError
from models.models import UserRole, Users

async def is_user_authenticated(token):
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id, role = decode_token(token)
    except JWTError:
        raise credentials_exc
    
    user = await Users.find_one(Users.id == user_id)
    if not user:
        raise credentials_exc
    else:
        return user, role

async def require_roles(*roles: UserRole):
    async def checker(current_user: Users = Depends(is_user_authenticated)):
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return current_user
    return checker