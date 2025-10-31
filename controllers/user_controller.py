from pydantic import BaseModel, EmailStr, SecretStr
from fastapi import APIRouter, Depends, HTTPException
from core.security import create_access_token, hash_password, verify_password
from models.models import UserRole, Users

user_router = APIRouter(prefix="/user", tags=["User"])

class Token(BaseModel):
    token: str
    token_type: str = "Bearer"
    role: UserRole

class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: SecretStr
    role: UserRole

class LoginRequest(BaseModel):
    email: EmailStr
    password: SecretStr

@user_router.post("/signup")
async def signup(user: SignupRequest):
    try:
        existing_user = await Users.find_one(Users.email == user.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")
        hashed_password = hash_password(user.password.get_secret_value())
        new_user = Users(name=user.name, email=user.email, password=hashed_password, role=user.role)
        access_token = create_access_token(new_user.id, user.role)
        await new_user.save()
        return Token(token = access_token, role = user.role)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@user_router.post("/login")
async def login(user: LoginRequest):
    try:
        existing_user = await Users.find_one(Users.email == user.email)
        if not existing_user:
            raise HTTPException(status_code=400, detail="Invalid credentials")
        if not verify_password(user.password.get_secret_value(), existing_user.password):
            raise HTTPException(status_code=400, detail="Invalid credentials")
        access_token = create_access_token(existing_user.id, existing_user.role)
        return Token(token = access_token, role = existing_user.role    )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

